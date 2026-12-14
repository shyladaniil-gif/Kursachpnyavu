#pragma once

#include "Clock.h"
#include <iostream>

// Record for the containers of labs 7 and 8: a unique integer key ID and
// an object of the "Inheritance" lab class hierarchy (Clock and derived).
// Comparison operators compare by key ID only, so the key stays unique
// and search is performed by key (like map<int, T>, but the element of
// std::set is the whole record).
// The record owns its object through a raw pointer: the destructor deletes
// the object, copies are deep (clone()), moves transfer the pointer.
class ClockItem
{
private:
    int id;
    Clock* object;                         // owned object, deleted in the destructor

public:
    ClockItem();
    ClockItem(int id, Clock* object);      // takes ownership
    explicit ClockItem(int id);            // key-only record for searching
    ClockItem(const ClockItem& other);     // deep copy of the object (clone)
    ClockItem(ClockItem&& other) noexcept; // move: the pointer is transferred
    ClockItem& operator=(const ClockItem& other);
    ClockItem& operator=(ClockItem&& other) noexcept;
    ~ClockItem();

    int getId() const;
    Clock* get() const;                    // access to the object (for editing)

    bool operator<(const ClockItem& other) const;
    bool operator>(const ClockItem& other) const;
    bool operator==(const ClockItem& other) const;

    friend std::ostream& operator<<(std::ostream& os, const ClockItem& item);
};
