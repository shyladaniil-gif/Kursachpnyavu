#pragma once
#include "MechanicalClock.h"

class WristWatch : public MechanicalClock {
private:
    std::string strapMaterial;

public:
    WristWatch();
    WristWatch(std::string b, double p, int pr, std::string sm);
    ~WristWatch() override;

    std::string getStrapMaterial() const;
    void setStrapMaterial(const std::string& sm);

    void printTableHeader() override;

    friend std::ostream& operator<<(std::ostream& os, const WristWatch& ww);
    friend std::istream& operator>>(std::istream& is, WristWatch& ww);
};