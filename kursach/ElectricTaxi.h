#pragma once

#include "TaxiCar.h"

// Kursach. Level 4 of the hierarchy: electric taxi (extra field - battery
// capacity). Overrides the polymorphic cost operation: electric taxis get
// an eco discount, which is used by the for_each algorithm.
class ElectricTaxi : public TaxiCar
{
private:
    double batteryCapacity;   // kWh

public:
    ElectricTaxi();
    ElectricTaxi(const std::string& brand, const std::string& color, int year, double mileage,
        const std::string& model, int fuelType, double fuelConsumption,
        const std::string& stateNumber, const std::string& vin, const Date& insuranceEnd,
        int status, double tariff, double batteryCapacity);
    ~ElectricTaxi() override;

    double getExtra() const override;
    void setExtra(double value) override;
    const char* extra_name() const override;

    const char* type_name() const override;
    int32_t type_code() const override;
    TaxiCar* clone() const override;

    // an electric taxi always runs on electricity - the fuel type is fixed
    int forced_fuel_type() const override;

    bool has_eco_discount() const override;
    double cost_per_km() const override;

    void input(std::istream& is) override;
    void print_full(std::ostream& os) const override;
};
