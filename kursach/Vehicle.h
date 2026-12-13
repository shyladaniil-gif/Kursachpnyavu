#pragma once

#include "SafeFunc.h"
#include <iostream>
#include <string>

// Kursach "Taxi park car registry". Level 1 of the inheritance hierarchy
// (Vehicle -> Car -> TaxiCar -> SedanTaxi / MinivanTaxi / ElectricTaxi).
class Vehicle
{
protected:
    std::string brand;
    std::string color;
    int year;
    double mileage;

public:
    Vehicle();
    Vehicle(const std::string& brand, const std::string& color, int year, double mileage);
    virtual ~Vehicle();

    std::string getBrand() const;
    void setBrand(const std::string& value);
    std::string getColor() const;
    void setColor(const std::string& value);
    int getYear() const;
    void setYear(int value);
    double getMileage() const;
    void setMileage(double value);

    // polymorphic interface used by the containers and algorithms
    virtual const char* type_name() const;
    virtual double cost_per_km() const;
    virtual bool has_eco_discount() const;

    virtual void input(std::istream& is);
    virtual void print_full(std::ostream& os) const;
};

// ---------- helpers shared by the hierarchy input/output ----------

// Reads one non-empty token and checks that every character belongs to
// "allowed" and the token is not longer than max_len characters.
std::string read_code(std::istream& is, const std::string& prompt,
    const std::string& allowed, std::size_t max_len);

// Date comparison and conversion (used for sorting and reports).
bool date_before(const Date& a, const Date& b);
long date_serial(const Date& date);
Date serial_date(long serial);
