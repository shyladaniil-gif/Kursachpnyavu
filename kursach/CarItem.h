#pragma once

#include "TaxiCar.h"
#include <iostream>

// Kursach. Record for the containers: the unique key (state number) and an
// object of the inheritance hierarchy. Comparison operators compare by key
// only, so the key stays unique and search is performed by key (as in
// lab 8, where the element of std::set was the whole record).
// The record owns its object through a raw pointer: the destructor deletes
// the object, copies are deep (clone()), moves transfer the pointer.
class CarItem
{
private:
    std::string key;              // state number
    TaxiCar* object;              // owned object, deleted in the destructor

public:
    CarItem();
    CarItem(const std::string& key, TaxiCar* object);   // takes ownership
    explicit CarItem(const std::string& key);   // key-only record for searching
    CarItem(const CarItem& other);              // deep copy of the object (clone)
    CarItem(CarItem&& other) noexcept;          // move: the pointer is transferred
    CarItem& operator=(const CarItem& other);
    CarItem& operator=(CarItem&& other) noexcept;
    ~CarItem();

    std::string getKey() const;
    TaxiCar* get() const;

    bool operator<(const CarItem& other) const;
    bool operator>(const CarItem& other) const;
    bool operator==(const CarItem& other) const;

    friend std::ostream& operator<<(std::ostream& os, const CarItem& item);
};
