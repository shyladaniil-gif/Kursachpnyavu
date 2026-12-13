#include "CarItem.h"

using namespace std;

CarItem::CarItem()
{
}

CarItem::CarItem(const string& key, TaxiCar* object) : key(key), object(object)
{
}

CarItem::CarItem(const string& key, shared_ptr<TaxiCar> object) : key(key), object(std::move(object))
{
}

CarItem::CarItem(const string& key) : key(key)
{
}

string CarItem::getKey() const
{
    return key;
}

TaxiCar* CarItem::get() const
{
    return object.get();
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
