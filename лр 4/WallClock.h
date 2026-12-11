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

    friend std::ostream& operator<<(std::ostream& os, const WallClock& wc);
    friend std::istream& operator>>(std::istream& is, WallClock& wc);
};