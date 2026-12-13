#pragma once

#include "TaxiCar.h"
#include <memory>
#include <iostream>

// Kursach. Record for the containers: the unique key (state number) and an
// object of the inheritance hierarchy. Comparison operators compare by key
// only, so the key stays unique and search is performed by key (as in
// lab 8, where the element of std::set was the whole record).
class CarItem
{
private:
    std::string key;              // state number
    std::shared_ptr<TaxiCar> object;

public:
    CarItem();
    CarItem(const std::string& key, TaxiCar* object);
    CarItem(const std::string& key, std::shared_ptr<TaxiCar> object);
    explicit CarItem(const std::string& key);   // key-only record for searching

    std::string getKey() const;
    TaxiCar* get() const;

    bool operator<(const CarItem& other) const;
    bool operator>(const CarItem& other) const;
    bool operator==(const CarItem& other) const;

    friend std::ostream& operator<<(std::ostream& os, const CarItem& item);
};
