#pragma once

#include "Vehicle.h"

// Fuel types (the code is stored in the files).
enum : int
{
    FUEL_PETROL = 0,
    FUEL_DIESEL = 1,
    FUEL_GAS = 2,
    FUEL_ELECTRIC = 3,
    FUEL_HYBRID = 4
};

// Kursach. Level 2 of the hierarchy: a passenger car.
class Car : public Vehicle
{
protected:
    std::string model;
    int fuelType;            // 0 petrol, 1 diesel, 2 gas, 3 electric, 4 hybrid
    double fuelConsumption;  // l/100 km (kWh/100 km for electric)

public:
    Car();
    Car(const std::string& brand, const std::string& color, int year, double mileage,
        const std::string& model, int fuelType, double fuelConsumption);
    ~Car() override;

    std::string getModel() const;
    void setModel(const std::string& value);
    int getFuelType() const;
    void setFuelType(int value);
    double getFuelConsumption() const;
    void setFuelConsumption(double value);

    static const char* fuel_name(int fuelType);

    // An electric car always runs on electricity: it returns FUEL_ELECTRIC,
    // and the input code then does not offer a fuel choice. The base
    // implementation returns -1 (free choice of any fuel type).
    virtual int forced_fuel_type() const;

    const char* type_name() const override;
    void input(std::istream& is) override;
    void print_full(std::ostream& os) const override;
};
