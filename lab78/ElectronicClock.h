#pragma once
#include "Clock.h"

class ElectronicClock : public Clock {
protected:
    std::string displayType;

public:
    ElectronicClock();
    ElectronicClock(std::string b, double p, std::string dt);
    ~ElectronicClock() override;

    std::string getDisplayType() const;
    void setDisplayType(const std::string& dt);

    void printTableHeader() override;

    void input(std::istream& is) override;
    void print(std::ostream& os) const override;
    const char* type_name() const override;
    Clock* clone() const override;

    friend std::ostream& operator<<(std::ostream& os, const ElectronicClock& ec);
    friend std::istream& operator>>(std::istream& is, ElectronicClock& ec);
};

inline void ElectronicClock::input(std::istream& is)
{
    is >> *this;
}

inline void ElectronicClock::print(std::ostream& os) const
{
    os << *this;
}

inline const char* ElectronicClock::type_name() const
{
    return "ElectronicClock";
}

inline Clock* ElectronicClock::clone() const
{
    return new ElectronicClock(*this);
}
