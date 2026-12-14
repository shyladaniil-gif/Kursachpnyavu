#include "ClockItem.h"

#include <iomanip>
#include <utility>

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

ClockItem::ClockItem(const ClockItem& other)
    : id(other.id), object(other.object ? other.object->clone() : nullptr)
{
}

ClockItem::ClockItem(ClockItem&& other) noexcept
    : id(other.id), object(other.object)
{
    other.object = nullptr;
}

ClockItem& ClockItem::operator=(const ClockItem& other)
{
    if (this != &other)
    {
        Clock* fresh = other.object ? other.object->clone() : nullptr;
        delete object;
        id = other.id;
        object = fresh;
    }
    return *this;
}

ClockItem& ClockItem::operator=(ClockItem&& other) noexcept
{
    if (this != &other)
    {
        delete object;
        id = other.id;
        object = other.object;
        other.object = nullptr;
    }
    return *this;
}

ClockItem::~ClockItem()
{
    delete object;
}

int ClockItem::getId() const
{
    return id;
}

Clock* ClockItem::get() const
{
    return object;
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
