#include "Car.h"
#include "ErrorCode.h"

using namespace std;

Car::Car() : model("Unknown"), fuelType(0), fuelConsumption(0.0)
{
    cout << "constructor Car (Default)" << endl;
}

Car::Car(const string& brand, const string& color, int year, double mileage,
    const string& model, int fuelType, double fuelConsumption)
    : Vehicle(brand, color, year, mileage),
    model(model), fuelType(fuelType), fuelConsumption(fuelConsumption)
{
    cout << "constructor Car (Custom)" << endl;
}

Car::~Car()
{
    cout << "destructor Car" << endl;
}

string Car::getModel() const
{
    return model;
}

void Car::setModel(const string& value)
{
    model = value;
}

int Car::getFuelType() const
{
    return fuelType;
}

void Car::setFuelType(int value)
{
    fuelType = value;
}

double Car::getFuelConsumption() const
{
    return fuelConsumption;
}

void Car::setFuelConsumption(double value)
{
    fuelConsumption = value;
}

const char* Car::fuel_name(int fuelType)
{
    static const char* names[] = { "Petrol", "Diesel", "Gas", "Electric", "Hybrid" };
    if (fuelType < 0 || fuelType > 4)
        return "Unknown";
    return names[fuelType];
}

int Car::forced_fuel_type() const
{
    return -1;   // any fuel type can be chosen
}

const char* Car::type_name() const
{
    return "Car";
}

void Car::input(istream& is)
{
    Vehicle::input(is);
    model = read_code(is, "input model: ",
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 31);
    int forced = forced_fuel_type();
    if (forced >= 0)
    {
        // e.g. an electric car: the fuel type is not chosen, it is fixed
        fuelType = forced;
        cout << "fuel type:  " << fuel_name(fuelType) << " (fixed for this car type)\n";
    }
    else
    {
        fuelType = static_cast<int>(SafeInput::read_int(is,
            "input fuel type (0 petrol, 1 diesel, 2 gas, 3 electric, 4 hybrid): ", 0, 4));
    }
    fuelConsumption = SafeInput::read_real(is, "input fuel consumption (l/100km): ", 0.1, 100.0);
}

void Car::print_full(ostream& os) const
{
    Vehicle::print_full(os);
    os << "model:      " << model << "\n";
    os << "fuel:       " << fuel_name(fuelType) << "\n";
    os << "consumption:" << fuelConsumption << " l/100km\n";
}
