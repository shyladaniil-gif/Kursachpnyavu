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

    friend std::ostream& operator<<(std::ostream& os, const ElectronicClock& ec);
    friend std::istream& operator>>(std::istream& is, ElectronicClock& ec);
};