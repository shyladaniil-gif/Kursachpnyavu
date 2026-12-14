#pragma once

#include <iostream>
#include <string>

class Clock {
protected:
    std::string brand;
    double price;

public:
    Clock();
    Clock(std::string b, double p);
    virtual ~Clock();

    std::string getBrand() const;
    void setBrand(const std::string& b);
    double getPrice() const;
    void setPrice(double p);

    virtual void printTableHeader();

    // Polymorphic input/output and type name for container items (labs 7-8)
    virtual void input(std::istream& is);
    virtual void print(std::ostream& os) const;
    virtual const char* type_name() const;
    virtual Clock* clone() const;          // deep copy for ClockItem

    bool operator>(const Clock& other) const;
    bool operator<(const Clock& other) const;

    friend std::ostream& operator<<(std::ostream& os, const Clock& c);
    friend std::istream& operator>>(std::istream& is, Clock& c);
};

inline Clock* Clock::clone() const
{
    return new Clock(*this);
}

inline void Clock::input(std::istream& is)
{
    is >> *this;
}

inline void Clock::print(std::ostream& os) const
{
    os << *this;
}

inline const char* Clock::type_name() const
{
    return "Clock";
}
