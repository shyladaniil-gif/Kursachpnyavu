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

    friend std::ostream& operator<<(std::ostream& os, const MechanicalClock& mc);
    friend std::istream& operator>>(std::istream& is, MechanicalClock& mc);
};