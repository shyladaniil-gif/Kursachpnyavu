#pragma once

#include "TaxiCar.h"

// Kursach. Level 4 of the hierarchy: minivan taxi (extra field - seats).
class MinivanTaxi : public TaxiCar
{
private:
    int seats;

public:
    MinivanTaxi();
    MinivanTaxi(const std::string& brand, const std::string& color, int year, double mileage,
        const std::string& model, int fuelType, double fuelConsumption,
        const std::string& stateNumber, const std::string& vin, const Date& insuranceEnd,
        int status, double tariff, int seats);
    ~MinivanTaxi() override;

    double getExtra() const override;
    void setExtra(double value) override;
    const char* extra_name() const override;

    const char* type_name() const override;
    int32_t type_code() const override;
    TaxiCar* clone() const override;

    void input(std::istream& is) override;
    void print_full(std::ostream& os) const override;
};
