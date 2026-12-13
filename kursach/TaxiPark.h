#pragma once

#include "CarItem.h"
#include "Container.h"
#include "Iterator.h"
#include "Algorithm.h"
#include "Record.h"

#include <deque>
#include <functional>
#include <map>
#include <string>
#include <vector>

// Kursach. Class "TaxiPark" - the container class of the program. It uses:
//   * the own Container<T> binary search tree (lab 7) as the main storage,
//   * the own Iterator (lab 7) to traverse it,
//   * the own Algorithm templates (lab 7) for filtering and counting,
//   * STL containers and algorithms (std::map, std::deque, std::set,
//     std::vector, std::sort) for the secondary index, the undo log and
//     the sorted output.
// Every add / remove / edit is recorded in the undo log so the last
// actions can be cancelled (coursework requirement).

class TaxiPark
{
public:
    enum class SortKey
    {
        StateNumber,
        Brand,
        Model,
        Year,
        Mileage,
        Insurance
    };

    struct Stats
    {
        int count = 0;
        double totalMileage = 0.0;
        double avgMileage = 0.0;
        double minMileage = 0.0;
        double maxMileage = 0.0;
        std::string minMileageKey;
        std::string maxMileageKey;
        double avgConsumption = 0.0;
        double avgCostPerKm = 0.0;
    };

private:
    struct UndoAction
    {
        enum class Kind { Add, Remove, Edit };
        Kind kind;
        std::string key;
        CarItem saved;      // Add: added record; Remove: removed record; Edit: OLD record
    };

    Container<CarItem> tree;                          // own BST (lab 7)
    std::map<std::string, std::string> vinIndex;      // STL: VIN -> state number
    std::deque<UndoAction> undoLog;                   // STL: undo of last actions
    std::vector<Trip> tripLog;                        // minimal trip information

    void add_internal(const CarItem& item);           // without undo record
    bool remove_internal(const std::string& key);     // without undo record
    void record_undo(const UndoAction& action);

public:
    TaxiPark();
    ~TaxiPark();

    // basic operations (all except queries are undoable)
    bool add(const CarItem& item);
    bool remove(const std::string& key);

    // edit one field; the key (state number) is not changed.
    // Returns nullptr on success, otherwise an error message.
    const char* edit(const std::string& key, int field,
        const std::string& strValue, double numValue, const Date& dateValue);

    bool undo_last();
    int undo_depth() const;

    // queries
    const CarItem* find(const std::string& key) const;
    std::string find_by_vin(const std::string& vin) const;
    std::vector<CarItem> find_by_status(int status) const;
    std::vector<CarItem> find_by_brand(const std::string& substring) const;

    // sorted output: own Iterator -> std::vector -> std::sort
    std::vector<CarItem> sorted(SortKey key) const;

    // filter by predicate: own Algorithm::filter over the own Iterator
    template <typename Pred>
    std::vector<CarItem> filter(Pred pred) const
    {
        std::vector<CarItem> result;
        Algorithm::filter(tree.begin(), tree.end(), std::back_inserter(result), pred);
        return result;
    }

    // reports built with the own Algorithm templates
    Stats statistics() const;
    std::vector<std::pair<long, std::string>> insurance_expiring(const Date& today, int days) const;
    void status_counts(int counts[3]) const;
    int apply_eco_discount(double percent);

    // structure info
    int size() const;
    bool is_empty() const;
    bool is_sorted_by_key() const;
    int vin_index_size() const;

    // minimal trip log (coursework: information about the trips)
    void add_trip(const Trip& trip);
    void clear_trips();
    const std::vector<Trip>& trip_list() const;

    void clear();
    Container<CarItem>& container();
    const Container<CarItem>& container() const;
};
