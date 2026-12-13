#include "FileStore.h"
#include "Exc_file.h"
#include "ErrorCode.h"

#include <cstdio>
#include <cstring>
#include <fstream>
#include <map>
#include <vector>

using namespace std;

namespace
{
    const char* const DATA_MAGIC = "TAXIPARK";
    const char* const INDEX_MAGIC = "TAXIIDX1";
    const int32_t FILE_VERSION = 1;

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
    if (!magic_ok(header.magic, DATA_MAGIC) || header.version != FILE_VERSION)
        throw Exc_file(FileFormat, "Data file has an unknown format.", dataPath);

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
    if (!magic_ok(header.magic, DATA_MAGIC) || header.version != FILE_VERSION)
        throw Exc_file(FileFormat, "Data file has an unknown format.", dataPath);

    // ---------- read the index file (the defined link between the files) ----------
    vector<shared_ptr<TaxiCar>> cars;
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

            shared_ptr<TaxiCar> car = TaxiCar::from_record(rec);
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
    park.clear();
    for (shared_ptr<TaxiCar>& car : cars)
    {
        string key = car->getStateNumber();
        if (!park.add(CarItem(key, car)))
            throw Exc_file(FileFormat, "Duplicate key in the data file.", dataPath);
    }
}

void FileStore::save_text(const TaxiPark& park, const string& path)
{
    ofstream out(path, ios::trunc);
    if (!out)
        throw Exc_file(FileOpen, "Cannot create text file.", path);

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
    vector<shared_ptr<TaxiCar>> cars;
    string line;
    int lineNo = 0;
    while (getline(in, line))
    {
        ++lineNo;
        if (line.empty())
            continue;
        cars.push_back(TaxiCar::from_text(line, lineNo));
    }

    park.clear();

    int loaded = 0;
    for (shared_ptr<TaxiCar>& car : cars)
    {
        string key = car->getStateNumber();
        if (!park.add(CarItem(key, car)))
            cout << "warning: duplicate key '" << key << "' skipped\n";
        else
            ++loaded;
    }

    cout << "Loaded " << loaded << " record(s) from " << path << "\n";
}
