#include "TaxiCar.h"
#include "SedanTaxi.h"
#include "MinivanTaxi.h"
#include "ElectricTaxi.h"
#include "Exc_file.h"
#include "Exc_Input.h"
#include "ErrorCode.h"

#include <cstring>
#include <sstream>
#include <vector>

using namespace std;

namespace
{
    void copy_cstr(char* dst, size_t size, const string& source)
    {
        memset(dst, 0, size);
        size_t length = min(size - 1, source.size());
        memcpy(dst, source.data(), length);
    }

    string from_cstr(const char* src, size_t size)
    {
        size_t length = 0;
        while (length < size && src[length] != '\0')
            ++length;
        return string(src, length);
    }
}

TaxiCar::TaxiCar()
    : stateNumber("0000AA-0"), vin("UNKNOWN"), status(STATUS_PARKED), tariff(0.0),
    driverName("Unknown"), driverLicense("0000000"), driverExperience(0)
{
    insuranceEnd.day = 1;
    insuranceEnd.month = 1;
    insuranceEnd.year = 2030;
    cout << "constructor TaxiCar (Default)" << endl;
}

TaxiCar::TaxiCar(const string& brand, const string& color, int year, double mileage,
    const string& model, int fuelType, double fuelConsumption,
    const string& stateNumber, const string& vin, const Date& insuranceEnd,
    int status, double tariff)
    : Car(brand, color, year, mileage, model, fuelType, fuelConsumption),
    stateNumber(stateNumber), vin(vin), insuranceEnd(insuranceEnd),
    status(status), tariff(tariff), driverName("Unknown"), driverLicense("0000000"),
    driverExperience(0)
{
    cout << "constructor TaxiCar (Custom)" << endl;
}

TaxiCar::~TaxiCar()
{
    cout << "destructor TaxiCar" << endl;
}

string TaxiCar::getStateNumber() const
{
    return stateNumber;
}

void TaxiCar::setStateNumber(const string& value)
{
    stateNumber = value;
}

string TaxiCar::getVin() const
{
    return vin;
}

void TaxiCar::setVin(const string& value)
{
    vin = value;
}

Date TaxiCar::getInsuranceEnd() const
{
    return insuranceEnd;
}

void TaxiCar::setInsuranceEnd(const Date& value)
{
    insuranceEnd = value;
}

int TaxiCar::getStatus() const
{
    return status;
}

void TaxiCar::setStatus(int value)
{
    status = value;
}

double TaxiCar::getTariff() const
{
    return tariff;
}

void TaxiCar::setTariff(double value)
{
    tariff = value;
}

string TaxiCar::getDriverName() const
{
    return driverName;
}

void TaxiCar::setDriverName(const string& value)
{
    driverName = value;
}

string TaxiCar::getDriverLicense() const
{
    return driverLicense;
}

void TaxiCar::setDriverLicense(const string& value)
{
    driverLicense = value;
}

int TaxiCar::getDriverExperience() const
{
    return driverExperience;
}

void TaxiCar::setDriverExperience(int value)
{
    driverExperience = value;
}

const char* TaxiCar::status_name(int status)
{
    static const char* names[] = { "Parked", "On trip", "In repair" };
    if (status < 0 || status > 2)
        return "Unknown";
    return names[status];
}

double TaxiCar::getExtra() const
{
    return 0.0;
}

void TaxiCar::setExtra(double)
{
}

const char* TaxiCar::extra_name() const
{
    return "none";
}

double TaxiCar::cost_per_km() const
{
    return tariff;
}

int32_t TaxiCar::type_code() const
{
    return 0;
}

void TaxiCar::input(istream& is)
{
    Car::input(is);
    stateNumber = read_code(is, "input state number: ",
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-", 15);
    vin = read_code(is, "input VIN: ",
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 23);
    insuranceEnd = SafeInput::read_date(is, "input insurance end date (dd.mm.yyyy): ");
    status = static_cast<int>(SafeInput::read_int(is,
        "input status (0 parked, 1 on trip, 2 repair): ", 0, 2));
    tariff = SafeInput::read_real(is, "input tariff (BYN per km): ", 0.01, 1000.0);
    // the assigned driver (coursework: minimal information about drivers)
    string surname = SafeInput::read_letters(is, "input driver surname: ");
    string name = SafeInput::read_letters(is, "input driver first name: ");
    driverName = surname + " " + name;
    driverLicense = read_code(is, "input driver license number: ",
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 19);
    driverExperience = static_cast<int>(SafeInput::read_int(is,
        "input driver experience (years): ", 0, 80));
}

void TaxiCar::print_full(ostream& os) const
{
    os << "type:       " << type_name() << "\n";
    Car::print_full(os);
    os << "state num:  " << stateNumber << "\n";
    os << "VIN:        " << vin << "\n";
    os << "insurance:  " << insuranceEnd << "\n";
    os << "status:     " << status_name(status) << "\n";
    os << "tariff:     " << tariff << " BYN/km\n";
    os << "driver:     " << driverName << "\n";
    os << "license:    " << driverLicense << "\n";
    os << "experience: " << driverExperience << " y\n";
}

void TaxiCar::print_row(ostream& os) const
{
    os << "|" << left << setw(10) << stateNumber
        << "|" << setw(10) << type_name()
        << "|" << setw(10) << brand
        << "|" << setw(10) << model
        << "|" << setw(5) << year
        << "|" << setw(10) << mileage
        << "|" << setw(10) << insuranceEnd
        << "|" << setw(10) << status_name(status)
        << "|" << setw(8) << tariff
        << "|" << setw(12) << extra_name()
        << "|" << setw(8) << getExtra()
        << "|" << setw(14) << driverName;
}

void TaxiCar::print_row_header(ostream& os)
{
    os << "|" << left << setw(10) << "State num"
        << "|" << setw(10) << "Type"
        << "|" << setw(10) << "Brand"
        << "|" << setw(10) << "Model"
        << "|" << setw(5) << "Year"
        << "|" << setw(10) << "Mileage"
        << "|" << setw(10) << "Insurance"
        << "|" << setw(10) << "Status"
        << "|" << setw(8) << "Tariff"
        << "|" << setw(12) << "Extra"
        << "|" << setw(8) << "Value"
        << "|" << setw(14) << "Driver";
}

void TaxiCar::to_record(RawRecord& rec) const
{
    memset(&rec, 0, sizeof(rec));
    rec.inUse = 1;
    rec.nextFree = -1;
    rec.typeCode = type_code();
    copy_cstr(rec.stateNumber, sizeof(rec.stateNumber), stateNumber);
    copy_cstr(rec.vin, sizeof(rec.vin), vin);
    copy_cstr(rec.brand, sizeof(rec.brand), brand);
    copy_cstr(rec.model, sizeof(rec.model), model);
    copy_cstr(rec.color, sizeof(rec.color), color);
    rec.year = year;
    rec.mileage = mileage;
    rec.fuelType = fuelType;
    rec.fuelConsumption = fuelConsumption;
    rec.insDay = insuranceEnd.day;
    rec.insMonth = insuranceEnd.month;
    rec.insYear = insuranceEnd.year;
    rec.status = status;
    rec.tariff = tariff;
    rec.extra1 = getExtra();
    copy_cstr(rec.driverName, sizeof(rec.driverName), driverName);
    copy_cstr(rec.driverLicense, sizeof(rec.driverLicense), driverLicense);
    rec.driverExperience = driverExperience;
}

shared_ptr<TaxiCar> TaxiCar::from_record(const RawRecord& rec)
{
    shared_ptr<TaxiCar> object = create(rec.typeCode);
    object->setStateNumber(from_cstr(rec.stateNumber, sizeof(rec.stateNumber)));
    object->setVin(from_cstr(rec.vin, sizeof(rec.vin)));
    object->setBrand(from_cstr(rec.brand, sizeof(rec.brand)));
    object->setModel(from_cstr(rec.model, sizeof(rec.model)));
    object->setColor(from_cstr(rec.color, sizeof(rec.color)));
    object->setYear(rec.year);
    object->setMileage(rec.mileage);
    if (rec.typeCode == TYPE_ELECTRIC)
        object->setFuelType(FUEL_ELECTRIC);   // always electric, no choice
    else
        object->setFuelType(rec.fuelType);
    object->setFuelConsumption(rec.fuelConsumption);
    Date date;
    date.day = rec.insDay;
    date.month = rec.insMonth;
    date.year = rec.insYear;
    object->setInsuranceEnd(date);
    object->setStatus(rec.status);
    object->setTariff(rec.tariff);
    object->setExtra(rec.extra1);
    object->setDriverName(from_cstr(rec.driverName, sizeof(rec.driverName)));
    object->setDriverLicense(from_cstr(rec.driverLicense, sizeof(rec.driverLicense)));
    object->setDriverExperience(rec.driverExperience);
    return object;
}

void TaxiCar::to_text(ostream& os) const
{
    os << type_code() << '|' << stateNumber << '|' << vin << '|' << brand << '|'
        << model << '|' << color << '|' << year << '|' << mileage << '|'
        << fuelType << '|' << fuelConsumption << '|' << insuranceEnd << '|'
        << status << '|' << tariff << '|' << getExtra() << '|'
        << driverName << '|' << driverLicense << '|' << driverExperience;
}

shared_ptr<TaxiCar> TaxiCar::from_text(const string& line, int lineNo)
{
    vector<string> parts;
    stringstream stream(line);
    string part;
    while (getline(stream, part, '|'))
        parts.push_back(part);

    // 17 fields - the current format, 14 fields - the old one without drivers
    if (parts.size() != 17 && parts.size() != 14)
        throw Exc_file(FileFormat,
            "Text record must contain 17 fields separated by '|' (14 in old files).",
            "line " + to_string(lineNo));

    try
    {
        int32_t typeCode = static_cast<int32_t>(SafeInput::parse_long(parts[0]));
        shared_ptr<TaxiCar> object = create(typeCode);

        object->setStateNumber(parts[1]);
        object->setVin(parts[2]);
        object->setBrand(parts[3]);
        object->setModel(parts[4]);
        object->setColor(parts[5]);
        object->setYear(static_cast<int>(SafeInput::parse_long(parts[6])));
        object->setMileage(SafeInput::parse_double(parts[7]));
        if (typeCode == TYPE_ELECTRIC)
            object->setFuelType(FUEL_ELECTRIC);   // always electric, no choice
        else
            object->setFuelType(static_cast<int>(SafeInput::parse_long(parts[8])));
        object->setFuelConsumption(SafeInput::parse_double(parts[9]));
        object->setInsuranceEnd(SafeInput::parse_date(parts[10]));
        object->setStatus(static_cast<int>(SafeInput::parse_long(parts[11])));
        object->setTariff(SafeInput::parse_double(parts[12]));
        object->setExtra(SafeInput::parse_double(parts[13]));
        if (parts.size() == 17)
        {
            object->setDriverName(parts[14]);
            object->setDriverLicense(parts[15]);
            object->setDriverExperience(static_cast<int>(SafeInput::parse_long(parts[16])));
        }
        return object;
    }
    catch (const Exc_input& error)
    {
        throw Exc_file(FileFormat,
            ("Bad field in text record: " + error.getMsg()).c_str(),
            "line " + to_string(lineNo));
    }
}

shared_ptr<TaxiCar> TaxiCar::create(int32_t typeCode)
{
    switch (typeCode)
    {
    case TYPE_SEDAN:
        return shared_ptr<TaxiCar>(new SedanTaxi());
    case TYPE_MINIVAN:
        return shared_ptr<TaxiCar>(new MinivanTaxi());
    case TYPE_ELECTRIC:
        return shared_ptr<TaxiCar>(new ElectricTaxi());
    default:
        throw Exc_file(FileFormat, "Unknown car type code.", "type code " + to_string(typeCode));
    }
}
