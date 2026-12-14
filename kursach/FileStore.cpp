#include "FileStore.h"
#include "Exc_file.h"
#include "Exc_Input.h"
#include "ErrorCode.h"

#include <cstdio>
#include <cstring>
#include <fstream>
#include <map>
#include <sstream>
#include <vector>

using namespace std;

namespace
{
    const char* const DATA_MAGIC = "TAXIPARK";
    const char* const INDEX_MAGIC = "TAXIIDX1";
    const int32_t FILE_VERSION = 2;      // 2 = records with driver information

    const char* const TRIPS_MAGIC = "TAXITRIP";
    const int32_t TRIPS_VERSION = 1;

    // table headers of the text files (the first line, for convenience)
    const char* const TEXT_HEADER =
        "typeCode|stateNumber|vin|brand|model|color|year|mileage|fuelType|fuelConsumption"
        "|insuranceEnd|status|tariff|extra|driverName|driverLicense|driverExperience";
    const char* const TRIPS_TEXT_HEADER = "date|stateNumber|driverName|distance";

    bool magic_ok(const char* magic, const char* expected)
    {
        return memcmp(magic, expected, 8) == 0;
    }

    void write_header(fstream& dat, const FileHeader& header, const string& path)
    {
        dat.seekp(0, ios::beg);
        dat.write(reinterpret_cast<const char*>(&header), sizeof(header));
        if (!dat)
            throw Exc_file(FileWrite, "Cannot write data file header.", path);
    }

    void write_record(fstream& dat, int64_t offset, const RawRecord& rec, const string& path)
    {
        dat.seekp(offset, ios::beg);
        dat.write(reinterpret_cast<const char*>(&rec), sizeof(rec));
        if (!dat)
            throw Exc_file(FileWrite, "Cannot write data file record.", path);
    }
}

bool FileStore::data_file_exists(const string& dataPath)
{
    ifstream test(dataPath, ios::binary);
    return test.good();
}

void FileStore::save_binary(const TaxiPark& park, const string& dataPath, const string& indexPath)
{
    // records of the park in key order (via the own Iterator)
    map<string, const CarItem*> items;
    for (Iterator<CarItem> it = park.container().begin(); it != park.container().end(); ++it)
        items[it->getKey()] = &(*it);

    // ---------- open or create the data file ----------
    fstream dat(dataPath, ios::in | ios::out | ios::binary);
    if (!dat)
    {
        dat.open(dataPath, ios::out | ios::binary);
        if (!dat)
            throw Exc_file(FileOpen, "Cannot create data file.", dataPath);

        FileHeader fresh;
        memset(&fresh, 0, sizeof(fresh));
        memcpy(fresh.magic, DATA_MAGIC, 8);
        fresh.version = FILE_VERSION;
        fresh.count = 0;
        fresh.freeHead = -1;
        dat.write(reinterpret_cast<const char*>(&fresh), sizeof(fresh));
        dat.close();

        dat.open(dataPath, ios::in | ios::out | ios::binary);
        if (!dat)
            throw Exc_file(FileOpen, "Cannot open data file.", dataPath);
    }

    FileHeader header;
    dat.seekg(0, ios::beg);
    if (!dat.read(reinterpret_cast<char*>(&header), sizeof(header)))
        throw Exc_file(FileRead, "Cannot read data file header.", dataPath);
    if (!magic_ok(header.magic, DATA_MAGIC))
        throw Exc_file(FileFormat, "Data file has an unknown format.", dataPath);
    if (header.version != FILE_VERSION)
        throw Exc_file(FileFormat,
            "Data file version is not supported - delete the old files or load the text file.",
            dataPath);

    // ---------- scan the slots ----------
    dat.seekg(0, ios::end);
    int64_t fileSize = static_cast<int64_t>(dat.tellg());
    int64_t slotSize = static_cast<int64_t>(sizeof(RawRecord));
    int64_t slotCount = (fileSize - static_cast<int64_t>(sizeof(FileHeader))) / slotSize;
    if (slotCount < 0)
        slotCount = 0;

    map<string, int64_t> fileSlots;      // active: key -> offset
    vector<int64_t> freeOffsets;         // free slots found in the file

    for (int64_t i = 0; i < slotCount; ++i)
    {
        int64_t offset = static_cast<int64_t>(sizeof(FileHeader)) + i * slotSize;
        RawRecord rec;
        dat.seekg(offset, ios::beg);
        if (!dat.read(reinterpret_cast<char*>(&rec), sizeof(rec)))
            throw Exc_file(FileRead, "Cannot read data file record.", dataPath);

        if (rec.inUse == 1)
        {
            string key(rec.stateNumber, strnlen(rec.stateNumber, sizeof(rec.stateNumber)));
            fileSlots[key] = offset;
        }
        else
        {
            freeOffsets.push_back(offset);
        }
    }

    // ---------- write / update the park records ----------
    map<string, int64_t> newOffsets;     // active after save: key -> offset (for the index)
    size_t nextFree = 0;                 // queue position inside freeOffsets

    for (const auto& entry : items)
    {
        RawRecord rec;
        entry.second->get()->to_record(rec);

        auto known = fileSlots.find(entry.first);
        if (known != fileSlots.end())
        {
            write_record(dat, known->second, rec, dataPath);
            newOffsets[entry.first] = known->second;
            fileSlots.erase(known);
        }
        else if (nextFree < freeOffsets.size())
        {
            // reuse a slot from the free list
            int64_t offset = freeOffsets[nextFree++];
            write_record(dat, offset, rec, dataPath);
            newOffsets[entry.first] = offset;
        }
        else
        {
            // append at the end of the file
            int64_t offset = static_cast<int64_t>(sizeof(FileHeader)) + slotCount * slotSize;
            write_record(dat, offset, rec, dataPath);
            newOffsets[entry.first] = offset;
            ++slotCount;
        }
    }

    // ---------- rebuild the free list ----------
    // remaining fileSlots = deleted records; unused freeOffsets = old free slots
    vector<int64_t> freeList;
    for (size_t i = nextFree; i < freeOffsets.size(); ++i)
        freeList.push_back(freeOffsets[i]);
    for (const auto& gone : fileSlots)
        freeList.push_back(gone.second);

    for (size_t i = 0; i < freeList.size(); ++i)
    {
        RawRecord rec;
        memset(&rec, 0, sizeof(rec));
        rec.inUse = 0;
        rec.nextFree = (i + 1 < freeList.size()) ? freeList[i + 1] : -1;
        write_record(dat, freeList[i], rec, dataPath);
    }

    header.count = static_cast<int32_t>(newOffsets.size());
    header.freeHead = freeList.empty() ? -1 : freeList.front();
    write_header(dat, header, dataPath);
    dat.close();

    // ---------- write the index file ----------
    ofstream idx(indexPath, ios::binary | ios::trunc);
    if (!idx)
        throw Exc_file(FileOpen, "Cannot create index file.", indexPath);

    IndexHeader idxHeader;
    memset(&idxHeader, 0, sizeof(idxHeader));
    memcpy(idxHeader.magic, INDEX_MAGIC, 8);
    idxHeader.count = static_cast<int32_t>(newOffsets.size());
    idx.write(reinterpret_cast<const char*>(&idxHeader), sizeof(idxHeader));

    for (const auto& entry : newOffsets)
    {
        IndexEntry item;
        memset(&item, 0, sizeof(item));
        memcpy(item.stateNumber, entry.first.data(),
            min(sizeof(item.stateNumber) - 1, entry.first.size()));
        item.offset = entry.second;
        idx.write(reinterpret_cast<const char*>(&item), sizeof(item));
    }

    if (!idx)
        throw Exc_file(FileWrite, "Cannot write index file.", indexPath);
}

void FileStore::load_binary(TaxiPark& park, const string& dataPath, const string& indexPath)
{
    ifstream dat(dataPath, ios::binary);
    if (!dat)
        throw Exc_file(FileOpen, "Cannot open data file.", dataPath);

    FileHeader header;
    if (!dat.read(reinterpret_cast<char*>(&header), sizeof(header)))
        throw Exc_file(FileRead, "Cannot read data file header.", dataPath);
    if (!magic_ok(header.magic, DATA_MAGIC))
        throw Exc_file(FileFormat, "Data file has an unknown format.", dataPath);
    if (header.version != FILE_VERSION)
        throw Exc_file(FileFormat,
            "Data file version is not supported - delete the old files or load the text file.",
            dataPath);

    // ---------- read the index file (the defined link between the files) ----------
    vector<TaxiCar*> cars;
    try
    {
    ifstream idx(indexPath, ios::binary);
    if (idx)
    {
        IndexHeader idxHeader;
        if (!idx.read(reinterpret_cast<char*>(&idxHeader), sizeof(idxHeader)))
            throw Exc_file(FileRead, "Cannot read index file header.", indexPath);
        if (!magic_ok(idxHeader.magic, INDEX_MAGIC) || idxHeader.count < 0)
            throw Exc_file(FileFormat, "Index file has an unknown format.", indexPath);

        for (int32_t i = 0; i < idxHeader.count; ++i)
        {
            IndexEntry entry;
            if (!idx.read(reinterpret_cast<char*>(&entry), sizeof(entry)))
                throw Exc_file(FileRead, "Cannot read index file entry.", indexPath);

            string key(entry.stateNumber, strnlen(entry.stateNumber, sizeof(entry.stateNumber)));

            RawRecord rec;
            dat.seekg(entry.offset, ios::beg);
            if (!dat.read(reinterpret_cast<char*>(&rec), sizeof(rec)))
                throw Exc_file(FileRead, "Cannot read record pointed to by the index.", dataPath);
            if (rec.inUse != 1)
                throw Exc_file(FileFormat, "Index points to a free record slot.", dataPath);

            TaxiCar* car = TaxiCar::from_record(rec);
            if (car->getStateNumber() != key)
                throw Exc_file(FileFormat, "Index key does not match the record key.", dataPath);
            cars.push_back(car);
        }
    }
    else
    {
        // ---------- fallback: scan the data file without the index ----------
        dat.seekg(0, ios::end);
        int64_t fileSize = static_cast<int64_t>(dat.tellg());
        int64_t slotSize = static_cast<int64_t>(sizeof(RawRecord));
        int64_t slotCount = (fileSize - static_cast<int64_t>(sizeof(FileHeader))) / slotSize;

        for (int64_t i = 0; i < slotCount; ++i)
        {
            RawRecord rec;
            dat.seekg(static_cast<int64_t>(sizeof(FileHeader)) + i * slotSize, ios::beg);
            if (!dat.read(reinterpret_cast<char*>(&rec), sizeof(rec)))
                throw Exc_file(FileRead, "Cannot read data file record.", dataPath);

            if (rec.inUse != 1)
                continue;

            cars.push_back(TaxiCar::from_record(rec));
        }
    }

    // ---------- all records parsed: replace the park content ----------
    // CarItem takes ownership of the raw pointer: on success the tree keeps a
    // deep copy of the record, on error the temporary CarItem deletes the car.
    park.clear();
    while (!cars.empty())
    {
        TaxiCar* car = cars.back();
        cars.pop_back();
        string key = car->getStateNumber();
        if (!park.add(CarItem(key, car)))
            throw Exc_file(FileFormat, "Duplicate key in the data file.", dataPath);
    }
    }
    catch (...)
    {
        // on any error the unparsed cars are deleted, the park stays unchanged
        for (TaxiCar* car : cars)
            delete car;
        throw;
    }
}

void FileStore::save_text(const TaxiPark& park, const string& path)
{
    ofstream out(path, ios::trunc);
    if (!out)
        throw Exc_file(FileOpen, "Cannot create text file.", path);

    // the first line is the table header with the field names
    out << TEXT_HEADER << '\n';

    for (Iterator<CarItem> it = park.container().begin(); it != park.container().end(); ++it)
    {
        if (it->get())
            it->get()->to_text(out);
        out << '\n';
    }

    if (!out)
        throw Exc_file(FileWrite, "Cannot write text file.", path);
}

void FileStore::load_text(TaxiPark& park, const string& path)
{
    ifstream in(path);
    if (!in)
        throw Exc_file(FileOpen, "Cannot open text file.", path);

    // ---------- parse all records first: on error the park stays unchanged ----------
    vector<TaxiCar*> cars;
    try
    {
    string line;
    int lineNo = 0;
    while (getline(in, line))
    {
        ++lineNo;
        if (!line.empty() && line.back() == '\r')
            line.pop_back();
        // the table header / comment lines: a data line starts with the
        // type code (a digit)
        if (line.empty() || line[0] < '0' || line[0] > '9')
            continue;
        cars.push_back(TaxiCar::from_text(line, lineNo));
    }

    park.clear();

    int loaded = 0;
    while (!cars.empty())
    {
        TaxiCar* car = cars.back();
        cars.pop_back();
        string key = car->getStateNumber();
        if (!park.add(CarItem(key, car)))
            cout << "warning: duplicate key '" << key << "' skipped\n";
        else
            ++loaded;
    }

    cout << "Loaded " << loaded << " record(s) from " << path << "\n";
    }
    catch (...)
    {
        // on any error the unparsed cars are deleted, the park stays unchanged
        for (TaxiCar* car : cars)
            delete car;
        throw;
    }
}

// ---------- trips ----------

void FileStore::save_trips_binary(const TaxiPark& park, const string& path)
{
    ofstream out(path, ios::binary | ios::trunc);
    if (!out)
        throw Exc_file(FileOpen, "Cannot create trips file.", path);

    const vector<Trip>& trips = park.trip_list();

    TripHeader header;
    memset(&header, 0, sizeof(header));
    memcpy(header.magic, TRIPS_MAGIC, 8);
    header.version = TRIPS_VERSION;
    header.count = static_cast<int32_t>(trips.size());
    out.write(reinterpret_cast<const char*>(&header), sizeof(header));

    for (const Trip& trip : trips)
    {
        RawTrip rec;
        memset(&rec, 0, sizeof(rec));
        rec.day = trip.date.day;
        rec.month = trip.date.month;
        rec.year = trip.date.year;
        memcpy(rec.stateNumber, trip.stateNumber.data(),
            min(sizeof(rec.stateNumber) - 1, trip.stateNumber.size()));
        memcpy(rec.driverName, trip.driverName.data(),
            min(sizeof(rec.driverName) - 1, trip.driverName.size()));
        rec.distance = trip.distance;
        out.write(reinterpret_cast<const char*>(&rec), sizeof(rec));
    }

    if (!out)
        throw Exc_file(FileWrite, "Cannot write trips file.", path);
}

void FileStore::load_trips_binary(TaxiPark& park, const string& path)
{
    ifstream in(path, ios::binary);
    if (!in)
        throw Exc_file(FileOpen, "Cannot open trips file.", path);

    TripHeader header;
    if (!in.read(reinterpret_cast<char*>(&header), sizeof(header)))
        throw Exc_file(FileRead, "Cannot read trips file header.", path);
    if (!magic_ok(header.magic, TRIPS_MAGIC) || header.version != TRIPS_VERSION || header.count < 0)
        throw Exc_file(FileFormat, "Trips file has an unknown format.", path);

    // ---------- parse all records first: on error the trips stay unchanged ----------
    vector<Trip> trips;
    for (int32_t i = 0; i < header.count; ++i)
    {
        RawTrip rec;
        if (!in.read(reinterpret_cast<char*>(&rec), sizeof(rec)))
            throw Exc_file(FileRead, "Cannot read trips file record.", path);

        Trip trip;
        trip.date.day = rec.day;
        trip.date.month = rec.month;
        trip.date.year = rec.year;
        trip.stateNumber.assign(rec.stateNumber, strnlen(rec.stateNumber, sizeof(rec.stateNumber)));
        trip.driverName.assign(rec.driverName, strnlen(rec.driverName, sizeof(rec.driverName)));
        trip.distance = rec.distance;
        trips.push_back(trip);
    }

    park.clear_trips();
    for (const Trip& trip : trips)
        park.add_trip(trip);
}

void FileStore::save_trips_text(const TaxiPark& park, const string& path)
{
    ofstream out(path, ios::trunc);
    if (!out)
        throw Exc_file(FileOpen, "Cannot create trips text file.", path);

    // the first line is the table header with the field names
    out << TRIPS_TEXT_HEADER << '\n';

    for (const Trip& trip : park.trip_list())
        out << trip.date << '|' << trip.stateNumber << '|' << trip.driverName
            << '|' << trip.distance << '\n';

    if (!out)
        throw Exc_file(FileWrite, "Cannot write trips text file.", path);
}

void FileStore::load_trips_text(TaxiPark& park, const string& path)
{
    ifstream in(path);
    if (!in)
        throw Exc_file(FileOpen, "Cannot open trips text file.", path);

    // ---------- parse all records first: on error the trips stay unchanged ----------
    vector<Trip> trips;
    string line;
    int lineNo = 0;
    while (getline(in, line))
    {
        ++lineNo;
        if (!line.empty() && line.back() == '\r')
            line.pop_back();
        // the table header / comment lines: a trip line starts with the date
        if (line.empty() || line[0] < '0' || line[0] > '9')
            continue;

        vector<string> parts;
        stringstream stream(line);
        string part;
        while (getline(stream, part, '|'))
            parts.push_back(part);

        if (parts.size() != 4)
            throw Exc_file(FileFormat,
                "Trip record must contain 4 fields separated by '|'.",
                "line " + to_string(lineNo));

        try
        {
            Trip trip;
            trip.date = SafeInput::parse_date(parts[0]);
            trip.stateNumber = parts[1];
            trip.driverName = parts[2];
            trip.distance = SafeInput::parse_double(parts[3]);
            trips.push_back(trip);
        }
        catch (const Exc_input& error)
        {
            throw Exc_file(FileFormat,
                ("Bad field in trip record: " + error.getMsg()).c_str(),
                "line " + to_string(lineNo));
        }
    }

    park.clear_trips();
    for (const Trip& trip : trips)
        park.add_trip(trip);

    cout << "Loaded " << trips.size() << " trip(s) from " << path << "\n";
}

bool FileStore::trips_file_exists(const string& dataPath)
{
    ifstream test(dataPath, ios::binary);
    return test.good();
}
