#pragma once
#include "MechanicalClock.h"

class WallClock : public MechanicalClock {
private:
    double diameter;

public:
    WallClock();
    WallClock(std::string b, double p, int pr, double d);
    ~WallClock() override;

    double getDiameter() const;
    void setDiameter(double d);

    void printTableHeader() override;

    void input(std::istream& is) override;
    void print(std::ostream& os) const override;
    const char* type_name() const override;
    Clock* clone() const override;

    friend std::ostream& operator<<(std::ostream& os, const WallClock& wc);
    friend std::istream& operator>>(std::istream& is, WallClock& wc);
};

inline void WallClock::input(std::istream& is)
{
    is >> *this;
}

inline void WallClock::print(std::ostream& os) const
{
    os << *this;
}

inline const char* WallClock::type_name() const
{
    return "WallClock";
}

inline Clock* WallClock::clone() const
{
    return new WallClock(*this);
}
