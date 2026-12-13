#pragma once

#include "Vehicle.h"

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

    const char* type_name() const override;
    void input(std::istream& is) override;
    void print_full(std::ostream& os) const override;
};
