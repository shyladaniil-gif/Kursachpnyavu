#include "ElectricTaxi.h"

using namespace std;

ElectricTaxi::ElectricTaxi() : batteryCapacity(60.0)
{
    cout << "constructor ElectricTaxi" << endl;
}

ElectricTaxi::ElectricTaxi(const string& brand, const string& color, int year, double mileage,
    const string& model, int fuelType, double fuelConsumption,
    const string& stateNumber, const string& vin, const Date& insuranceEnd,
    int status, double tariff, double batteryCapacity)
    : TaxiCar(brand, color, year, mileage, model, fuelType, fuelConsumption,
        stateNumber, vin, insuranceEnd, status, tariff),
    batteryCapacity(batteryCapacity)
{
    cout << "constructor ElectricTaxi (Custom)" << endl;
}

ElectricTaxi::~ElectricTaxi()
{
    cout << "destructor ElectricTaxi" << endl;
}

double ElectricTaxi::getExtra() const
{
    return batteryCapacity;
}

void ElectricTaxi::setExtra(double value)
{
    batteryCapacity = value;
}

const char* ElectricTaxi::extra_name() const
{
    return "battery, kWh";
}

const char* ElectricTaxi::type_name() const
{
    return "Electric";
}

int32_t ElectricTaxi::type_code() const
{
    return TYPE_ELECTRIC;
}

TaxiCar* ElectricTaxi::clone() const
{
    return new ElectricTaxi(*this);
}

int ElectricTaxi::forced_fuel_type() const
{
    return FUEL_ELECTRIC;   // choosing the fuel type makes no sense here
}

bool ElectricTaxi::has_eco_discount() const
{
    return true;
}

double ElectricTaxi::cost_per_km() const
{
    return tariff * 0.9;   // eco discount 10%
}

void ElectricTaxi::input(istream& is)
{
    TaxiCar::input(is);
    batteryCapacity = SafeInput::read_real(is, "input battery capacity (kWh): ", 5.0, 300.0);
}

void ElectricTaxi::print_full(ostream& os) const
{
    TaxiCar::print_full(os);
    os << "battery:    " << batteryCapacity << " kWh\n";
}
