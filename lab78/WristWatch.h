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

    void input(std::istream& is) override;
    void print(std::ostream& os) const override;
    const char* type_name() const override;
    Clock* clone() const override;

    friend std::ostream& operator<<(std::ostream& os, const WristWatch& ww);
    friend std::istream& operator>>(std::istream& is, WristWatch& ww);
};

inline void WristWatch::input(std::istream& is)
{
    is >> *this;
}

inline void WristWatch::print(std::ostream& os) const
{
    os << *this;
}

inline const char* WristWatch::type_name() const
{
    return "WristWatch";
}

inline Clock* WristWatch::clone() const
{
    return new WristWatch(*this);
}
