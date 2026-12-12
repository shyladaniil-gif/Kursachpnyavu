#pragma once

#include <iostream>
#include <string>

class Clock {
protected:
    std::string brand;
    double price;

public:
    Clock();
    Clock(std::string b, double p);
    virtual ~Clock();

    std::string getBrand() const;
    void setBrand(const std::string& b);
    double getPrice() const;
    void setPrice(double p);

    virtual void printTableHeader();
    virtual void printRow();

    bool operator>(const Clock& other) const;
    bool operator<(const Clock& other) const;

    friend std::ostream& operator<<(std::ostream& os, const Clock& c);
    friend std::istream& operator>>(std::istream& is, Clock& c);
};