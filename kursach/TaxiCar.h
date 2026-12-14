#pragma once

#include "Car.h"
#include "Record.h"

// Kursach. Level 3 of the hierarchy: a taxi car. The class keeps the key
// (state number) and the data common to every taxi; concrete level-4
// classes (SedanTaxi / MinivanTaxi / ElectricTaxi) add one specific field
// and override the type codes and the extra-field accessors.

enum : int32_t
{
    TYPE_SEDAN = 1,
    TYPE_MINIVAN = 2,
    TYPE_ELECTRIC = 3
};

enum : int
{
    STATUS_PARKED = 0,
    STATUS_ON_TRIP = 1,
    STATUS_REPAIR = 2
};

class TaxiCar : public Car
{
protected:
    std::string stateNumber;   // unique key of the record
    std::string vin;
    Date insuranceEnd;
    int status;                // 0 parked, 1 on trip, 2 repair
    double tariff;             // BYN per km
    std::string driverName;    // full name of the assigned driver
    std::string driverLicense; // driver's license number
    int driverExperience;      // driving experience, years

public:
    TaxiCar();
    TaxiCar(const std::string& brand, const std::string& color, int year, double mileage,
        const std::string& model, int fuelType, double fuelConsumption,
        const std::string& stateNumber, const std::string& vin, const Date& insuranceEnd,
        int status, double tariff);
    ~TaxiCar() override;

    std::string getStateNumber() const;
    void setStateNumber(const std::string& value);
    std::string getVin() const;
    void setVin(const std::string& value);
    Date getInsuranceEnd() const;
    void setInsuranceEnd(const Date& value);
    int getStatus() const;
    void setStatus(int value);
    double getTariff() const;
    void setTariff(double value);
    std::string getDriverName() const;
    void setDriverName(const std::string& value);
    std::string getDriverLicense() const;
    void setDriverLicense(const std::string& value);
    int getDriverExperience() const;
    void setDriverExperience(int value);

    static const char* status_name(int status);

    // extra field of the concrete class (trunk / seats / battery)
    virtual double getExtra() const;
    virtual void setExtra(double value);
    virtual const char* extra_name() const;

    double cost_per_km() const override;

    // polymorphic interface for the containers, files and algorithms
    virtual int32_t type_code() const;
    virtual TaxiCar* clone() const = 0;

    void input(std::istream& is) override;
    void print_full(std::ostream& os) const override;

    // table row output (coursework requirement: sorted table output)
    virtual void print_row(std::ostream& os) const;
    static void print_row_header(std::ostream& os);

    // binary record serialization
    virtual void to_record(RawRecord& rec) const;
    static TaxiCar* from_record(const RawRecord& rec);   // a new object, the caller owns it

    // text line serialization: typeCode|stateNumber|vin|brand|model|color|
    // year|mileage|fuelType|fuelConsumption|dd.mm.yyyy|status|tariff|extra|
    // driverName|driverLicense|driverExperience (the first line of the file
    // is the table header with the field names)
    virtual void to_text(std::ostream& os) const;
    static TaxiCar* from_text(const std::string& line, int lineNo);   // a new object, the caller owns it

    // factory: 1 - SedanTaxi, 2 - MinivanTaxi, 3 - ElectricTaxi
    static TaxiCar* create(int32_t typeCode);   // a new object, the caller owns it
};
