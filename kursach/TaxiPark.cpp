#include "TaxiPark.h"
#include "Exc_container.h"
#include "ErrorCode.h"

#include <algorithm>
#include <cmath>
#include <iterator>
#include <set>

using namespace std;

namespace
{
    const std::size_t UNDO_LIMIT = 32;

    struct Accumulator
    {
        double sumMileage = 0.0;
        double sumConsumption = 0.0;
        double sumCost = 0.0;
        double minMileage = 0.0;
        double maxMileage = 0.0;
        string minKey;
        string maxKey;
        bool first = true;
    };
}

TaxiPark::TaxiPark()
{
}

TaxiPark::~TaxiPark()
{
}

// ---------- internal helpers ----------

void TaxiPark::add_internal(const CarItem& item)
{
    tree.add(item);
    if (item.get())
        vinIndex[item.get()->getVin()] = item.getKey();
}

bool TaxiPark::remove_internal(const string& key)
{
    const CarItem* item = tree.find(CarItem(key));
    if (!item)
        return false;
    if (item->get())
        vinIndex.erase(item->get()->getVin());
    return tree.remove(CarItem(key));
}

void TaxiPark::record_undo(const UndoAction& action)
{
    if (undoLog.size() >= UNDO_LIMIT)
        undoLog.pop_front();
    undoLog.push_back(action);
}

// ---------- basic operations ----------

bool TaxiPark::add(const CarItem& item)
{
    if (tree.find(item))
        return false;

    add_internal(item);

    UndoAction action;
    action.kind = UndoAction::Kind::Add;
    action.key = item.getKey();
    action.saved = CarItem(item.getKey(), item.get() ? item.get()->clone() : nullptr);
    record_undo(action);
    return true;
}

bool TaxiPark::remove(const string& key)
{
    const CarItem* item = tree.find(CarItem(key));
    if (!item)
        return false;

    UndoAction action;
    action.kind = UndoAction::Kind::Remove;
    action.key = key;
    action.saved = CarItem(key, item->get() ? item->get()->clone() : nullptr);

    remove_internal(key);
    record_undo(action);
    return true;
}

const char* TaxiPark::edit(const string& key, int field,
    const string& strValue, double numValue, const Date& dateValue)
{
    const CarItem* item = tree.find(CarItem(key));
    if (!item || !item->get())
        return "Car with this state number was not found.";

    TaxiCar* car = item->get();

    if (field == 6 && car->type_code() == TYPE_ELECTRIC)
        return "An electric taxi always runs on electricity - the fuel type cannot be changed.";

    if (field == 8)
    {
        auto it = vinIndex.find(strValue);
        if (it != vinIndex.end() && it->second != key)
            return "Car with this VIN already exists.";
    }

    UndoAction action;
    action.kind = UndoAction::Kind::Edit;
    action.key = key;
    action.saved = CarItem(key, car->clone());

    switch (field)
    {
    case 1:  car->setBrand(strValue); break;
    case 2:  car->setColor(strValue); break;
    case 3:  car->setYear(static_cast<int>(numValue)); break;
    case 4:  car->setMileage(numValue); break;
    case 5:  car->setModel(strValue); break;
    case 6:  car->setFuelType(static_cast<int>(numValue)); break;
    case 7:  car->setFuelConsumption(numValue); break;
    case 8:
        vinIndex.erase(car->getVin());
        car->setVin(strValue);
        vinIndex[strValue] = key;
        break;
    case 9:  car->setInsuranceEnd(dateValue); break;
    case 10: car->setStatus(static_cast<int>(numValue)); break;
    case 11: car->setTariff(numValue); break;
    case 12: car->setExtra(numValue); break;
    case 13: car->setDriverName(strValue); break;
    case 14: car->setDriverLicense(strValue); break;
    case 15: car->setDriverExperience(static_cast<int>(numValue)); break;
    default: return "Unknown field number.";
    }

    record_undo(action);
    return nullptr;
}

bool TaxiPark::undo_last()
{
    if (undoLog.empty())
        return false;

    UndoAction action = undoLog.back();
    undoLog.pop_back();

    switch (action.kind)
    {
    case UndoAction::Kind::Add:
        remove_internal(action.key);
        break;
    case UndoAction::Kind::Remove:
        add_internal(action.saved);
        break;
    case UndoAction::Kind::Edit:
        remove_internal(action.key);
        add_internal(action.saved);
        break;
    }
    return true;
}

int TaxiPark::undo_depth() const
{
    return static_cast<int>(undoLog.size());
}

// ---------- queries ----------

const CarItem* TaxiPark::find(const string& key) const
{
    return tree.find(CarItem(key));
}

string TaxiPark::find_by_vin(const string& vin) const
{
    auto it = vinIndex.find(vin);
    return it == vinIndex.end() ? string() : it->second;
}

vector<CarItem> TaxiPark::find_by_status(int status) const
{
    return filter([status](const CarItem& item)
    {
        return item.get() && item.get()->getStatus() == status;
    });
}

vector<CarItem> TaxiPark::find_by_brand(const string& substring) const
{
    return filter([&substring](const CarItem& item)
    {
        return item.get() && item.get()->getBrand().find(substring) != string::npos;
    });
}

vector<CarItem> TaxiPark::sorted(SortKey key) const
{
    vector<CarItem> result;
    Algorithm::for_each(tree.begin(), tree.end(), [&result](const CarItem& item)
    {
        result.push_back(item);
    });

    std::sort(result.begin(), result.end(), [key](const CarItem& a, const CarItem& b)
    {
        const TaxiCar* left = a.get();
        const TaxiCar* right = b.get();
        if (!left || !right)
            return a < b;

        switch (key)
        {
        case SortKey::StateNumber: return a < b;
        case SortKey::Brand:       return left->getBrand() < right->getBrand();
        case SortKey::Model:       return left->getModel() < right->getModel();
        case SortKey::Year:        return left->getYear() < right->getYear();
        case SortKey::Mileage:     return left->getMileage() < right->getMileage();
        case SortKey::Insurance:
            return date_serial(left->getInsuranceEnd()) < date_serial(right->getInsuranceEnd());
        }
        return a < b;
    });

    return result;
}

// ---------- reports ----------

TaxiPark::Stats TaxiPark::statistics() const
{
    if (is_empty())
        throw Exc_container(ContainerEmpty, "Taxi park is empty.", size());

    Accumulator acc;
    Algorithm::for_each(tree.begin(), tree.end(), [&acc](const CarItem& item)
    {
        const TaxiCar* car = item.get();
        if (!car)
            return;

        double mileage = car->getMileage();
        acc.sumMileage += mileage;
        acc.sumConsumption += car->getFuelConsumption();
        acc.sumCost += car->cost_per_km();

        if (acc.first)
        {
            acc.minMileage = acc.maxMileage = mileage;
            acc.minKey = acc.maxKey = item.getKey();
            acc.first = false;
        }
        else if (mileage < acc.minMileage)
        {
            acc.minMileage = mileage;
            acc.minKey = item.getKey();
        }
        else if (mileage > acc.maxMileage)
        {
            acc.maxMileage = mileage;
            acc.maxKey = item.getKey();
        }
    });

    Stats result;
    result.count = size();
    result.totalMileage = acc.sumMileage;
    result.avgMileage = acc.sumMileage / result.count;
    result.minMileage = acc.minMileage;
    result.maxMileage = acc.maxMileage;
    result.minMileageKey = acc.minKey;
    result.maxMileageKey = acc.maxKey;
    result.avgConsumption = acc.sumConsumption / result.count;
    result.avgCostPerKm = acc.sumCost / result.count;
    return result;
}

vector<pair<long, string>> TaxiPark::insurance_expiring(const Date& today, int days) const
{
    long todaySerial = date_serial(today);
    long limitSerial = todaySerial + days;

    // STL container std::set keeps the report sorted by the remaining days
    // and removes duplicates automatically.
    std::set<pair<long, string>> report;
    Algorithm::for_each(tree.begin(), tree.end(), [&report, limitSerial](const CarItem& item)
    {
        const TaxiCar* car = item.get();
        if (!car)
            return;
        long serial = date_serial(car->getInsuranceEnd());
        if (serial <= limitSerial)
            report.insert({ serial, item.getKey() });
    });

    return vector<pair<long, string>>(report.begin(), report.end());
}

void TaxiPark::status_counts(int counts[3]) const
{
    for (int status = 0; status < 3; ++status)
        counts[status] = Algorithm::count_if(tree.begin(), tree.end(),
            [status](const CarItem& item)
        {
            return item.get() && item.get()->getStatus() == status;
        });
}

int TaxiPark::apply_eco_discount(double percent)
{
    int changed = 0;
    for (Iterator<CarItem> it = tree.begin(); it != tree.end(); ++it)
    {
        TaxiCar* car = it->get();
        if (car && car->has_eco_discount())
        {
            car->setTariff(car->getTariff() * (1.0 - percent / 100.0));
            ++changed;
        }
    }
    return changed;
}

// ---------- structure info ----------

int TaxiPark::size() const
{
    return tree.size();
}

bool TaxiPark::is_empty() const
{
    return tree.is_empty();
}

bool TaxiPark::is_sorted_by_key() const
{
    return Algorithm::is_sorted(tree.begin(), tree.end());
}

int TaxiPark::vin_index_size() const
{
    return static_cast<int>(vinIndex.size());
}

// ---------- trip log ----------

void TaxiPark::add_trip(const Trip& trip)
{
    tripLog.push_back(trip);
}

void TaxiPark::clear_trips()
{
    tripLog.clear();
}

const std::vector<Trip>& TaxiPark::trip_list() const
{
    return tripLog;
}

void TaxiPark::clear()
{
    tree.clear();
    vinIndex.clear();
    undoLog.clear();
}

Container<CarItem>& TaxiPark::container()
{
    return tree;
}

const Container<CarItem>& TaxiPark::container() const
{
    return tree;
}
