#include "CarItem.h"

#include <utility>

using namespace std;

CarItem::CarItem() : object(nullptr)
{
}

CarItem::CarItem(const string& key, TaxiCar* object) : key(key), object(object)
{
}

CarItem::CarItem(const string& key) : key(key), object(nullptr)
{
}

CarItem::CarItem(const CarItem& other)
    : key(other.key), object(other.object ? other.object->clone() : nullptr)
{
}

CarItem::CarItem(CarItem&& other) noexcept
    : key(std::move(other.key)), object(other.object)
{
    other.object = nullptr;
}

CarItem& CarItem::operator=(const CarItem& other)
{
    if (this != &other)
    {
        TaxiCar* fresh = other.object ? other.object->clone() : nullptr;
        delete object;
        key = other.key;
        object = fresh;
    }
    return *this;
}

CarItem& CarItem::operator=(CarItem&& other) noexcept
{
    if (this != &other)
    {
        delete object;
        key = std::move(other.key);
        object = other.object;
        other.object = nullptr;
    }
    return *this;
}

CarItem::~CarItem()
{
    delete object;
}

string CarItem::getKey() const
{
    return key;
}

TaxiCar* CarItem::get() const
{
    return object;
}

bool CarItem::operator<(const CarItem& other) const
{
    return key < other.key;
}

bool CarItem::operator>(const CarItem& other) const
{
    return key > other.key;
}

bool CarItem::operator==(const CarItem& other) const
{
    return key == other.key;
}

ostream& operator<<(ostream& os, const CarItem& item)
{
    if (item.object)
        item.object->print_row(os);
    else
        os << item.key << " <no object>";
    return os;
}
