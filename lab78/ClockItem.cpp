#include "ClockItem.h"
#include <iomanip>

using namespace std;

ClockItem::ClockItem() : id(0), object(nullptr)
{
}

ClockItem::ClockItem(int id, Clock* object) : id(id), object(object)
{
}

ClockItem::ClockItem(int id) : id(id), object(nullptr)
{
}

int ClockItem::getId() const
{
    return id;
}

Clock* ClockItem::get() const
{
    return object.get();
}

bool ClockItem::operator<(const ClockItem& other) const
{
    return id < other.id;
}

bool ClockItem::operator>(const ClockItem& other) const
{
    return id > other.id;
}

bool ClockItem::operator==(const ClockItem& other) const
{
    return id == other.id;
}

ostream& operator<<(ostream& os, const ClockItem& item)
{
    os << "|" << left << setw(5) << item.id;
    if (item.object)
        item.object->print(os);
    else
        os << "<no object>";
    return os;
}
