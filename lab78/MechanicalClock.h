#pragma once

#include "Clock.h"

class MechanicalClock : public Clock {
protected:
    int powerReserve;

public:
    MechanicalClock();
    MechanicalClock(std::string b, double p, int pr);
    ~MechanicalClock() override;

    int getPowerReserve() const;
    void setPowerReserve(int pr);
    void windUp();

    void printTableHeader() override;

    void input(std::istream& is) override;
    void print(std::ostream& os) const override;
    const char* type_name() const override;
    Clock* clone() const override;

    friend std::ostream& operator<<(std::ostream& os, const MechanicalClock& mc);
    friend std::istream& operator>>(std::istream& is, MechanicalClock& mc);
};

inline void MechanicalClock::input(std::istream& is)
{
    is >> *this;
}

inline void MechanicalClock::print(std::ostream& os) const
{
    os << *this;
}

inline const char* MechanicalClock::type_name() const
{
    return "MechanicalClock";
}

inline Clock* MechanicalClock::clone() const
{
    return new MechanicalClock(*this);
}
