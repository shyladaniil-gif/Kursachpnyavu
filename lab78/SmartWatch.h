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

    void input(std::istream& is) override;
    void print(std::ostream& os) const override;
    const char* type_name() const override;
    Clock* clone() const override;

    friend std::ostream& operator<<(std::ostream& os, const SmartWatch& sw);
    friend std::istream& operator>>(std::istream& is, SmartWatch& sw);
};

inline void SmartWatch::input(std::istream& is)
{
    is >> *this;
}

inline void SmartWatch::print(std::ostream& os) const
{
    os << *this;
}

inline const char* SmartWatch::type_name() const
{
    return "SmartWatch";
}

inline Clock* SmartWatch::clone() const
{
    return new SmartWatch(*this);
}
