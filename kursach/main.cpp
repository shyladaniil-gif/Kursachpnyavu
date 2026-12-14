// Kursach "Taxi park car registry" (program "Uchet avtomobiley v taksoparke").
//
// The program uses the files of the laboratory works:
//   SafeFunc, MyException, ErrorCode, Exc_Input   - exception handling (labs 5-6)
//   Container, Iterator, Algorithm                - own container / iterator /
//                                                   algorithm classes (lab 7)
//   STL set / map / deque / vector                - STL containers (lab 8)
// together with the new class hierarchy Vehicle -> Car -> TaxiCar ->
// SedanTaxi / MinivanTaxi / ElectricTaxi and the linked file storage
// (taxi.dat + taxi.idx + taxi.txt).

#include "TaxiPark.h"
#include "SedanTaxi.h"
#include "MinivanTaxi.h"
#include "ElectricTaxi.h"
#include "FileStore.h"
#include "SafeFunc.h"
#include "Exc_Input.h"
#include "Exc_container.h"
#include "Exc_file.h"
#include "ErrorCode.h"

#include <algorithm>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

static void print_items(const vector<CarItem>& items)
{
    if (items.empty())
    {
        cout << "No matching elements\n";
        return;
    }
    TaxiCar::print_row_header(cout);
    cout << "\n";
    for (const CarItem& item : items)
        cout << item << "\n";
}

// ---------- 1. add a car ----------

static void action_add(TaxiPark& park)
{
    cout << "Choose car type\n";
    cout << "1 - SedanTaxi\n";
    cout << "2 - MinivanTaxi\n";
    cout << "3 - ElectricTaxi\n";
    int type = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 3));

    TaxiCar* car = TaxiCar::create(type);
    try
    {
        car->input(cin);
    }
    catch (...)
    {
        delete car;
        throw;
    }

    if (park.find(car->getStateNumber()))
    {
        cout << "Car with this state number already exists.\n";
        delete car;
        return;
    }

    // CarItem takes ownership of the pointer
    if (park.add(CarItem(car->getStateNumber(), car)))
        cout << "Car added.\n";
}

// ---------- 2. show all (sorted) ----------

static void action_show(const TaxiPark& park)
{
    if (park.is_empty())
        throw Exc_container(ContainerEmpty, "Taxi park is empty.", park.size());

    cout << "Sort by:\n";
    cout << "1 - state number\n";
    cout << "2 - brand\n";
    cout << "3 - model\n";
    cout << "4 - year of release\n";
    cout << "5 - mileage\n";
    cout << "6 - insurance end date\n";
    int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 6));

    TaxiPark::SortKey key = TaxiPark::SortKey::StateNumber;
    switch (choice)
    {
    case 2: key = TaxiPark::SortKey::Brand; break;
    case 3: key = TaxiPark::SortKey::Model; break;
    case 4: key = TaxiPark::SortKey::Year; break;
    case 5: key = TaxiPark::SortKey::Mileage; break;
    case 6: key = TaxiPark::SortKey::Insurance; break;
    }

    print_items(park.sorted(key));
}

// ---------- 3. find ----------

static void action_find(const TaxiPark& park)
{
    if (park.is_empty())
        throw Exc_container(ContainerEmpty, "Taxi park is empty.", park.size());

    cout << "Find by:\n";
    cout << "1 - state number\n";
    cout << "2 - VIN\n";
    cout << "3 - status\n";
    cout << "4 - brand contains substring\n";
    int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 4));

    vector<CarItem> found;
    switch (choice)
    {
    case 1:
    {
        string key = read_code(cin, "input state number: ",
            "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-", 15);
        const CarItem* item = park.find(key);
        if (!item)
        {
            cout << "Car was not found.\n";
            return;
        }
        found.push_back(*item);
        break;
    }
    case 2:
    {
        string vin = read_code(cin, "input VIN: ",
            "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 23);
        string key = park.find_by_vin(vin);
        if (key.empty())
        {
            cout << "Car was not found.\n";
            return;
        }
        found.push_back(*park.find(key));
        break;
    }
    case 3:
    {
        int status = static_cast<int>(SafeInput::read_int(cin,
            "input status (0 parked, 1 on trip, 2 repair): ", 0, 2));
        found = park.find_by_status(status);
        break;
    }
    default:
    {
        string sub = SafeInput::read_letters(cin, "input brand substring: ");
        found = park.find_by_brand(sub);
        break;
    }
    }

    print_items(found);
}

// ---------- 4. edit (the key is not changed) ----------

static void action_edit(TaxiPark& park)
{
    if (park.is_empty())
        throw Exc_container(ContainerEmpty, "Taxi park is empty.", park.size());

    string key = read_code(cin, "input state number of the car to edit: ",
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-", 15);
    const CarItem* item = park.find(key);
    if (!item || !item->get())
    {
        cout << "Car was not found.\n";
        return;
    }

    item->get()->print_full(cout);

    cout << "Field to edit:\n";
    cout << "1 - brand\n";
    cout << "2 - color\n";
    cout << "3 - year of release\n";
    cout << "4 - mileage\n";
    cout << "5 - model\n";
    if (item->get()->type_code() == TYPE_ELECTRIC)
        cout << "6 - fuel type (fixed: electric)\n";
    else
        cout << "6 - fuel type\n";
    cout << "7 - fuel consumption\n";
    cout << "8 - VIN\n";
    cout << "9 - insurance end date\n";
    cout << "10 - status\n";
    cout << "11 - tariff\n";
    cout << "12 - " << item->get()->extra_name() << "\n";
    cout << "13 - driver full name\n";
    cout << "14 - driver license number\n";
    cout << "15 - driver experience (years)\n";
    int field = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 15));

    if (field == 6 && item->get()->type_code() == TYPE_ELECTRIC)
    {
        cout << "An electric taxi always runs on electricity - the fuel type cannot be changed.\n";
        return;
    }

    string strValue;
    double numValue = 0.0;
    Date dateValue;

    switch (field)
    {
    case 1:  strValue = SafeInput::read_letters(cin, "input new brand: "); break;
    case 2:  strValue = SafeInput::read_letters(cin, "input new color: "); break;
    case 3:  numValue = SafeInput::read_int(cin, "input new year of release: ", 1950, 2026); break;
    case 4:  numValue = SafeInput::read_real(cin, "input new mileage (km): ", 0.0, 10000000.0); break;
    case 5:  strValue = read_code(cin, "input new model: ",
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 31); break;
    case 6:  numValue = SafeInput::read_int(cin,
        "input new fuel type (0 petrol, 1 diesel, 2 gas, 3 electric, 4 hybrid): ", 0, 4); break;
    case 7:  numValue = SafeInput::read_real(cin, "input new fuel consumption (l/100km): ", 0.1, 100.0); break;
    case 8:  strValue = read_code(cin, "input new VIN: ",
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 23); break;
    case 9:  dateValue = SafeInput::read_date(cin, "input new insurance end date (dd.mm.yyyy): "); break;
    case 10: numValue = SafeInput::read_int(cin, "input new status (0 parked, 1 on trip, 2 repair): ", 0, 2); break;
    case 11: numValue = SafeInput::read_real(cin, "input new tariff (BYN per km): ", 0.01, 1000.0); break;
    case 13:
    {
        string surname = SafeInput::read_letters(cin, "input new driver surname: ");
        string name = SafeInput::read_letters(cin, "input new driver first name: ");
        strValue = surname + " " + name;
        break;
    }
    case 14: strValue = read_code(cin, "input new driver license number: ",
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789", 19); break;
    case 15: numValue = SafeInput::read_int(cin, "input new driver experience (years): ", 0, 80); break;
    default:
        if (item->get()->type_code() == TYPE_MINIVAN)
            numValue = SafeInput::read_int(cin, "input new seats (2..9): ", 2, 9);
        else if (item->get()->type_code() == TYPE_ELECTRIC)
            numValue = SafeInput::read_real(cin, "input new battery capacity (kWh): ", 5.0, 300.0);
        else
            numValue = SafeInput::read_real(cin, "input new trunk volume (l): ", 10.0, 500.0);
        break;
    }

    const char* error = park.edit(key, field, strValue, numValue, dateValue);
    if (error)
        cout << error << "\n";
    else
        cout << "Car edited (use item 6 to cancel).\n";
}

// ---------- 5. delete ----------

static void action_delete(TaxiPark& park)
{
    string key = read_code(cin, "input state number of the car to delete: ",
        "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-", 15);
    if (park.remove(key))
        cout << "Car deleted (use item 6 to cancel).\n";
    else
        cout << "Car was not found.\n";
}

// ---------- 7. reports and algorithms ----------

static void action_reports(TaxiPark& park)
{
    if (park.is_empty())
        throw Exc_container(ContainerEmpty, "Taxi park is empty.", park.size());

    cout << "Reports:\n";
    cout << "1 - mileage and fuel statistics\n";
    cout << "2 - cars with insurance expiring soon\n";
    cout << "3 - cars by status\n";
    cout << "4 - filter by mileage range\n";
    cout << "5 - apply eco discount to electric taxis\n";
    cout << "6 - structure info\n";
    int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 6));

    switch (choice)
    {
    case 1:
    {
        TaxiPark::Stats stats = park.statistics();
        cout << "cars:                " << stats.count << "\n";
        cout << "total mileage:       " << stats.totalMileage << " km\n";
        cout << "average mileage:     " << stats.avgMileage << " km\n";
        cout << "min mileage:         " << stats.minMileage << " km (" << stats.minMileageKey << ")\n";
        cout << "max mileage:         " << stats.maxMileage << " km (" << stats.maxMileageKey << ")\n";
        cout << "avg consumption:     " << stats.avgConsumption << " l/100km\n";
        cout << "avg cost per km:     " << stats.avgCostPerKm << " BYN\n";
        break;
    }
    case 2:
    {
        Date today = SafeInput::read_date(cin, "input today's date (dd.mm.yyyy): ");
        int days = static_cast<int>(SafeInput::read_int(cin, "input window (days): ", 0, 3660));
        vector<pair<long, string>> report = park.insurance_expiring(today, days);
        if (report.empty())
        {
            cout << "No cars with insurance expiring in this window.\n";
            break;
        }
        long todaySerial = date_serial(today);
        for (const auto& entry : report)
        {
            long left = entry.first - todaySerial;
            const CarItem* item = park.find(entry.second);
            cout << entry.second << "  insurance " << (item && item->get() ? item->get()->getInsuranceEnd() : Date());
            if (left < 0)
                cout << "  EXPIRED " << -left << " day(s) ago\n";
            else
                cout << "  " << left << " day(s) left\n";
        }
        break;
    }
    case 3:
    {
        int counts[3];
        park.status_counts(counts);
        cout << "Parked:     " << counts[0] << "\n";
        cout << "On trip:    " << counts[1] << "\n";
        cout << "In repair:  " << counts[2] << "\n";
        break;
    }
    case 4:
    {
        double low = SafeInput::read_real(cin, "input min mileage (km): ", 0.0, 10000000.0);
        double high = SafeInput::read_real(cin, "input max mileage (km): ", low, 10000000.0);
        print_items(park.filter([low, high](const CarItem& item)
        {
            return item.get() && item.get()->getMileage() >= low && item.get()->getMileage() <= high;
        }));
        break;
    }
    case 5:
    {
        double percent = SafeInput::read_real(cin, "input discount (%): ", 1.0, 90.0);
        int changed = park.apply_eco_discount(percent);
        cout << "Discount applied to " << changed << " electric taxi(s).\n";
        break;
    }
    default:
    {
        cout << "cars in the park:       " << park.size() << "\n";
        cout << "STL VIN index entries:  " << park.vin_index_size() << "\n";
        cout << "undo log depth:         " << park.undo_depth() << "\n";
        cout << "tree sorted by key:     " << (park.is_sorted_by_key() ? "yes" : "no") << "\n";
        break;
    }
    }
}

// ---------- 8. trips (minimal information about the trips) ----------

static void action_trips(TaxiPark& park)
{
    cout << "Trips:\n";
    cout << "1 - add trip\n";
    cout << "2 - show all trips (sorted by date)\n";
    cout << "0 - back\n";
    int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 2));

    if (choice == 1)
    {
        string key = read_code(cin, "input state number of the car: ",
            "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-", 15);
        const CarItem* item = park.find(key);
        if (!item || !item->get())
        {
            cout << "Car was not found.\n";
            return;
        }

        Trip trip;
        trip.stateNumber = key;
        trip.driverName = item->get()->getDriverName();
        trip.date = SafeInput::read_date(cin, "input trip date (dd.mm.yyyy): ");
        trip.distance = SafeInput::read_real(cin, "input trip distance (km): ", 0.1, 100000.0);
        park.add_trip(trip);
        cout << "Trip added.\n";
        return;
    }

    if (choice == 2)
    {
        const vector<Trip>& trips = park.trip_list();
        if (trips.empty())
        {
            cout << "No trips recorded.\n";
            return;
        }

        vector<Trip> ordered = trips;
        sort(ordered.begin(), ordered.end(), [](const Trip& a, const Trip& b)
        {
            if (date_serial(a.date) != date_serial(b.date))
                return date_serial(a.date) < date_serial(b.date);
            return a.stateNumber < b.stateNumber;
        });

        cout << "|" << left << setw(12) << "Date"
            << "|" << setw(10) << "State num"
            << "|" << setw(18) << "Driver"
            << "|" << setw(10) << "Distance" << "\n";
        double total = 0.0;
        for (const Trip& trip : ordered)
        {
            total += trip.distance;
            cout << "|" << left << setw(12) << trip.date
                << "|" << setw(10) << trip.stateNumber
                << "|" << setw(18) << trip.driverName
                << "|" << setw(10) << trip.distance << "\n";
        }
        cout << "trips: " << ordered.size() << "\n";
        cout << "total distance: " << total << " km\n";
    }
}

// ---------- 9 / 10. load and save ----------

static void action_load(TaxiPark& park)
{
    cout << "Load from:\n";
    cout << "1 - text files (taxi.txt + trips.txt)\n";
    cout << "2 - binary files (taxi.dat + taxi.idx + trips.dat)\n";
    int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 2));
    if (choice == 1)
    {
        FileStore::load_text(park);
        if (FileStore::trips_file_exists("trips.txt"))
            FileStore::load_trips_text(park);
        else
            cout << "trips.txt was not found - the trips were not loaded.\n";
    }
    else
    {
        FileStore::load_binary(park);
        cout << "Loaded " << park.size() << " record(s) from taxi.dat + taxi.idx\n";
        if (FileStore::trips_file_exists())
            FileStore::load_trips_binary(park);
        else
            cout << "trips.dat was not found - the trips were not loaded.\n";
    }
}

static void action_save(const TaxiPark& park)
{
    cout << "Save to:\n";
    cout << "1 - text files (taxi.txt + trips.txt)\n";
    cout << "2 - binary files (taxi.dat + taxi.idx + trips.dat)\n";
    int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 2));
    if (choice == 1)
    {
        FileStore::save_text(park);
        FileStore::save_trips_text(park);
    }
    else
    {
        FileStore::save_binary(park);
        FileStore::save_trips_binary(park);
    }
    cout << "Saved " << park.size() << " car(s) and "
        << park.trip_list().size() << " trip(s).\n";
}

int main()
{
    cout << "===== Taxi park - car registry (coursework) =====\n";

    TaxiPark park;

    // auto-load the previous session data if the files exist
    try
    {
        if (FileStore::data_file_exists())
        {
            FileStore::load_binary(park);
            cout << "Previous data loaded from taxi.dat + taxi.idx (" << park.size() << " record(s)).\n";
        }
        else
        {
            ifstream text("taxi.txt");
            if (text.good())
            {
                text.close();
                FileStore::load_text(park);
            }
            else
            {
                cout << "No data files found - starting with an empty taxi park.\n";
            }
        }
    }
    catch (const MyException& error)
    {
        cout << "Auto-load failed: " << error << "\n";
    }

    // auto-load the trip log (independent of the car data)
    try
    {
        if (FileStore::trips_file_exists())
            FileStore::load_trips_binary(park);
        else
        {
            ifstream tripsText("trips.txt");
            if (tripsText.good())
            {
                tripsText.close();
                FileStore::load_trips_text(park);
            }
        }
    }
    catch (const MyException& error)
    {
        cout << "Auto-load of trips failed: " << error << "\n";
    }

    bool running = true;
    try
    {
        while (running)
        {
            cout << "\n1 - Add car\n";
            cout << "2 - Show all (sorted)\n";
            cout << "3 - Find\n";
            cout << "4 - Edit car\n";
            cout << "5 - Delete car\n";
            cout << "6 - Undo last action\n";
            cout << "7 - Reports and algorithms\n";
            cout << "8 - Trips (add / show)\n";
            cout << "9 - Load from file\n";
            cout << "10 - Save to file\n";
            cout << "0 - Exit\n";

            int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 10));

            try
            {
                switch (choice)
                {
                case 1: action_add(park); break;
                case 2: action_show(park); break;
                case 3: action_find(park); break;
                case 4: action_edit(park); break;
                case 5: action_delete(park); break;
                case 6:
                    if (park.undo_last())
                        cout << "Last action cancelled.\n";
                    else
                        throw Exc_undo(301, "There is nothing to undo.");
                    break;
                case 7: action_reports(park); break;
                case 8: action_trips(park); break;
                case 9: action_load(park); break;
                case 10: action_save(park); break;
                case 0:
                {
                    cout << "Save before exit? (0 - no, 1 - text files, 2 - binary files): ";
                    int save = static_cast<int>(SafeInput::read_int(cin, "", 0, 2));
                    if (save == 1)
                    {
                        FileStore::save_text(park);
                        FileStore::save_trips_text(park);
                    }
                    else if (save == 2)
                    {
                        FileStore::save_binary(park);
                        FileStore::save_trips_binary(park);
                    }
                    running = false;
                    break;
                }
                }
            }
            catch (const Exc_input& error)
            {
                if (error.getCode() == INPUT_ERR_EOF)
                    throw;
                cout << error << "\n";
            }
            catch (const MyException& error)
            {
                cout << error << "\n";
            }
        }
    }
    catch (const Exc_input& error)
    {
        cout << error << "\n";
    }
    catch (const MyException& error)
    {
        cout << error << "\n";
    }
    catch (const std::exception& error)
    {
        cout << "error: " << error.what() << "\n";
    }

    cout << "Bye.\n";
    return 0;
}
