#pragma once
#include "ElectronicClock.h"

class SmartWatch : public ElectronicClock {
private:
    bool hasGPS;

public:
    SmartWatch();
    SmartWatch(std::string b, double p, std::string dt, bool gps);
    ~SmartWatch() override;

    bool getHasGPS() const;
    void setHasGPS(bool gps);

    void printTableHeader() override;

    friend std::ostream& operator<<(std::ostream& os, const SmartWatch& sw);
    friend std::istream& operator>>(std::istream& is, SmartWatch& sw);
};