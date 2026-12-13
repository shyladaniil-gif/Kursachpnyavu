#include "SedanTaxi.h"

using namespace std;

SedanTaxi::SedanTaxi() : trunkVolume(400.0)
{
    cout << "constructor SedanTaxi" << endl;
}

SedanTaxi::SedanTaxi(const string& brand, const string& color, int year, double mileage,
    const string& model, int fuelType, double fuelConsumption,
    const string& stateNumber, const string& vin, const Date& insuranceEnd,
    int status, double tariff, double trunkVolume)
    : TaxiCar(brand, color, year, mileage, model, fuelType, fuelConsumption,
        stateNumber, vin, insuranceEnd, status, tariff),
    trunkVolume(trunkVolume)
{
    cout << "constructor SedanTaxi (Custom)" << endl;
}

SedanTaxi::~SedanTaxi()
{
    cout << "destructor SedanTaxi" << endl;
}

double SedanTaxi::getExtra() const
{
    return trunkVolume;
}

void SedanTaxi::setExtra(double value)
{
    trunkVolume = value;
}

const char* SedanTaxi::extra_name() const
{
    return "trunk, l";
}

const char* SedanTaxi::type_name() const
{
    return "Sedan";
}

int32_t SedanTaxi::type_code() const
{
    return TYPE_SEDAN;
}

TaxiCar* SedanTaxi::clone() const
{
    return new SedanTaxi(*this);
}

void SedanTaxi::input(istream& is)
{
    TaxiCar::input(is);
    trunkVolume = SafeInput::read_real(is, "input trunk volume (l): ", 10.0, 500.0);
}

void SedanTaxi::print_full(ostream& os) const
{
    TaxiCar::print_full(os);
    os << "trunk:      " << trunkVolume << " l\n";
}
