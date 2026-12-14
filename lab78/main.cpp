#include "ClockItem.h"
#include "Clock.h"
#include "MechanicalClock.h"
#include "WallClock.h"
#include "WristWatch.h"
#include "ElectronicClock.h"
#include "SmartWatch.h"
#include "Container.h"
#include "Iterator.h"
#include "Algorithm.h"
#include "SafeFunc.h"
#include "Exc_Input.h"
#include "Exc_container.h"
#include "ErrorCode.h"

#include <set>
#include <vector>
#include <string>
#include <functional>
#include <limits>

using namespace std;

// ---------- creating a record: unique key ID + object of the hierarchy ----------

static ClockItem make_item()
{
    int id = static_cast<int>(SafeInput::read_int(cin, "input unique ID: ", 1, 1000000000));

    cout << "Choose type of clock\n";
    cout << "1 - Clock\n";
    cout << "2 - MechanicalClock\n";
    cout << "3 - WallClock\n";
    cout << "4 - WristWatch\n";
    cout << "5 - ElectronicClock\n";
    cout << "6 - SmartWatch\n";
    int type = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 6));

    Clock* object = nullptr;
    switch (type)
    {
    case 1: object = new Clock(); break;
    case 2: object = new MechanicalClock(); break;
    case 3: object = new WallClock(); break;
    case 4: object = new WristWatch(); break;
    case 5: object = new ElectronicClock(); break;
    case 6: object = new SmartWatch(); break;
    }

    try
    {
        object->input(cin);
    }
    catch (...)
    {
        delete object;
        throw;
    }
    // ClockItem takes ownership of the pointer
    return ClockItem(id, object);
}

// ---------- predicates for filtering ----------

static function<bool(const ClockItem&)> make_predicate()
{
    cout << "Filter by:\n";
    cout << "1 - price in range [min; max]\n";
    cout << "2 - clock type\n";
    cout << "3 - brand contains substring\n";
    int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 3));

    switch (choice)
    {
    case 1:
    {
        double low = SafeInput::read_real(cin, "input min price: ", 0.01, 1000000000.0);
        double high = SafeInput::read_real(cin, "input max price: ", low, 1000000000.0);
        return [low, high](const ClockItem& item)
        {
            return item.get() && item.get()->getPrice() >= low && item.get()->getPrice() <= high;
        };
    }
    case 2:
    {
        cout << "Choose type of clock\n";
        cout << "1 - Clock\n";
        cout << "2 - MechanicalClock\n";
        cout << "3 - WallClock\n";
        cout << "4 - WristWatch\n";
        cout << "5 - ElectronicClock\n";
        cout << "6 - SmartWatch\n";
        int type = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 6));

        static const char* names[] = { "", "Clock", "MechanicalClock", "WallClock",
                                        "WristWatch", "ElectronicClock", "SmartWatch" };
        string name = names[type];
        return [name](const ClockItem& item)
        {
            return item.get() && name == item.get()->type_name();
        };
    }
    default:
    {
        string sub = SafeInput::read_letters(cin, "input brand substring: ");
        return [sub](const ClockItem& item)
        {
            return item.get() && item.get()->getBrand().find(sub) != string::npos;
        };
    }
    }
}

static void print_items(const vector<ClockItem>& items)
{
    if (items.empty())
    {
        cout << "No matching elements\n";
        return;
    }
    for (const ClockItem& item : items)
        cout << item << "\n";
}

// ---------- Lab 7: own Container + Iterator + Algorithm ----------

static void lab7_menu()
{
    Container<ClockItem> container;

    puts("========================");

    while (true)
    {
        try
        {
            cout << "Lab 7: Container (BST) + Iterator + Algorithm\n";
            cout << "1 - Add clock\n";
            cout << "2 - Show all (Iterator, in-order)\n";
            cout << "3 - Print tree structure\n";
            cout << "4 - Find by ID\n";
            cout << "5 - Remove by ID\n";
            cout << "6 - Algorithm: count_if\n";
            cout << "7 - Algorithm: filter\n";
            cout << "8 - Algorithm: for_each (10% discount)\n";
            cout << "9 - Algorithm: min_element / max_element\n";
            cout << "0 - Back to main menu" << endl;

            int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 9));

            switch (choice)
            {
            case 0:
            {
                container.clear();
                puts("========================");
                return;
            }
            case 1:
            {
                ClockItem item = make_item();
                if (container.add(item))
                    cout << "Clock added\n";
                else
                    cout << "Clock with this ID already exists\n";
                break;
            }
            case 2:
            {
                if (container.is_empty())
                {
                    cout << "Container is empty\n";
                    break;
                }
                cout << "Elements in ascending key (ID) order:\n";
                for (auto it = container.begin(); it != container.end(); ++it)
                    cout << *it << "\n";
                break;
            }
            case 3:
            {
                container.print();
                break;
            }
            case 4:
            {
                if (container.is_empty())
                    throw Exc_container(ContainerEmpty, "Container is empty.", 0);

                int id = static_cast<int>(SafeInput::read_int(cin, "input ID to find: ", 1, 1000000000));
                const ClockItem* found = container.find(ClockItem(id));
                if (found)
                    cout << "Clock found: " << *found << "\n";
                else
                    cout << "Clock not found\n";
                break;
            }
            case 5:
            {
                if (container.is_empty())
                    throw Exc_container(ContainerEmpty, "Container is empty.", 0);

                int id = static_cast<int>(SafeInput::read_int(cin, "input ID to remove: ", 1, 1000000000));
                if (container.remove(ClockItem(id)))
                    cout << "Clock removed\n";
                else
                    cout << "Clock not found\n";
                break;
            }
            case 6:
            {
                if (container.is_empty())
                    throw Exc_container(ContainerEmpty, "Container is empty.", 0);

                auto pred = make_predicate();
                int total = Algorithm::count_if(container.begin(), container.end(), pred);
                cout << "Matching elements: " << total << "\n";
                break;
            }
            case 7:
            {
                if (container.is_empty())
                    throw Exc_container(ContainerEmpty, "Container is empty.", 0);

                auto pred = make_predicate();
                vector<ClockItem> result;
                Algorithm::filter(container.begin(), container.end(), back_inserter(result), pred);
                cout << "Filtered elements:\n";
                print_items(result);
                break;
            }
            case 8:
            {
                if (container.is_empty())
                    throw Exc_container(ContainerEmpty, "Container is empty.", 0);

                Algorithm::for_each(container.begin(), container.end(), [](ClockItem& item)
                    {
                        if (item.get())
                            item.get()->setPrice(item.get()->getPrice() * 0.9);
                    });
                cout << "Prices reduced by 10%\n";
                break;
            }
            case 9:
            {
                if (container.is_empty())
                    throw Exc_container(ContainerEmpty, "Container is empty.", 0);

                auto min_it = Algorithm::min_element(container.begin(), container.end());
                auto max_it = Algorithm::max_element(container.begin(), container.end());
                cout << "Cheapest: " << *min_it << "\n";
                cout << "Most expensive: " << *max_it << "\n";
                break;
            }
            }
            puts("========================");
        }
        catch (const Exc_input& error)
        {
            cout << error << endl;
            if (cin.good())
                cin.ignore((numeric_limits<streamsize>::max)(), '\n');
            if (cin.eof())
            {
                puts("End of input");
                return;
            }
        }
        catch (const MyException& error)
        {
            cout << error << endl;
            if (cin.eof())
            {
                puts("End of input");
                return;
            }
        }
    }
}

// ---------- Lab 8: STL container std::set ----------

static void lab8_menu()
{
    set<ClockItem> data;

    puts("========================");

    while (true)
    {
        try
        {
            cout << "Lab 8: std::set with unique ID keys\n";
            cout << "1 - Insert clock (std::set::insert)\n";
            cout << "2 - Show all (std::for_each)\n";
            cout << "3 - Find by ID (std::set::find)\n";
            cout << "4 - Edit by ID\n";
            cout << "5 - Remove by ID (std::set::erase)\n";
            cout << "6 - Filter (std::copy_if)\n";
            cout << "7 - Count matching (std::count_if)\n";
            cout << "0 - Back to main menu" << endl;

            int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 7));

            switch (choice)
            {
            case 0:
            {
                puts("========================");
                return;
            }
            case 1:
            {
                ClockItem item = make_item();
                auto result = data.insert(item);
                if (result.second)
                    cout << "Clock inserted\n";
                else
                    cout << "Clock with this ID already exists\n";
                break;
            }
            case 2:
            {
                if (data.empty())
                {
                    cout << "Set is empty\n";
                    break;
                }
                cout << "Elements in ascending key (ID) order:\n";
                for_each(data.begin(), data.end(), [](const ClockItem& item)
                    {
                        cout << item << "\n";
                    });
                break;
            }
            case 3:
            {
                if (data.empty())
                    throw Exc_container(ContainerEmpty, "Set is empty.", 0);

                int id = static_cast<int>(SafeInput::read_int(cin, "input ID to find: ", 1, 1000000000));
                auto it = data.find(ClockItem(id));
                if (it != data.end())
                    cout << "Clock found: " << *it << "\n";
                else
                    cout << "Clock not found\n";
                break;
            }
            case 4:
            {
                if (data.empty())
                    throw Exc_container(ContainerEmpty, "Set is empty.", 0);

                int id = static_cast<int>(SafeInput::read_int(cin, "input ID to edit: ", 1, 1000000000));
                auto it = data.find(ClockItem(id));
                if (it == data.end())
                {
                    cout << "Clock not found\n";
                    break;
                }
                cout << "Current data: " << *it << "\n";
                cout << "Re-enter the clock fields (the key ID stays the same):\n";
                it->get()->input(cin);
                cout << "Clock edited: " << *it << "\n";
                break;
            }
            case 5:
            {
                if (data.empty())
                    throw Exc_container(ContainerEmpty, "Set is empty.", 0);

                int id = static_cast<int>(SafeInput::read_int(cin, "input ID to remove: ", 1, 1000000000));
                if (data.erase(ClockItem(id)) > 0)
                    cout << "Clock removed\n";
                else
                    cout << "Clock not found\n";
                break;
            }
            case 6:
            {
                if (data.empty())
                    throw Exc_container(ContainerEmpty, "Set is empty.", 0);

                auto pred = make_predicate();
                vector<ClockItem> result;
                copy_if(data.begin(), data.end(), back_inserter(result), pred);
                cout << "Filtered elements:\n";
                print_items(result);
                break;
            }
            case 7:
            {
                if (data.empty())
                    throw Exc_container(ContainerEmpty, "Set is empty.", 0);

                auto pred = make_predicate();
                int total = static_cast<int>(count_if(data.begin(), data.end(), pred));
                cout << "Matching elements: " << total << "\n";
                break;
            }
            }
            puts("========================");
        }
        catch (const Exc_input& error)
        {
            cout << error << endl;
            if (cin.good())
                cin.ignore((numeric_limits<streamsize>::max)(), '\n');
            if (cin.eof())
            {
                puts("End of input");
                return;
            }
        }
        catch (const MyException& error)
        {
            cout << error << endl;
            if (cin.eof())
            {
                puts("End of input");
                return;
            }
        }
    }
}

// ---------- main menu ----------

int main()
{
    while (true)
    {
        try
        {
            puts("========================");
            cout << "Laboratory work 7-8: Container, Iterator, Algorithm / STL\n";
            cout << "1 - Lab 7: own container (Container + Iterator + Algorithm)\n";
            cout << "2 - Lab 8: std::set\n";
            cout << "0 - Exit" << endl;

            int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 2));

            switch (choice)
            {
            case 0:
                return 0;
            case 1:
                lab7_menu();
                break;
            case 2:
                lab8_menu();
                break;
            }
        }
        catch (const Exc_input& error)
        {
            cout << error << endl;
            if (cin.good())
                cin.ignore((numeric_limits<streamsize>::max)(), '\n');
            if (cin.eof())
            {
                puts("End of input");
                return 0;
            }
        }
        catch (const MyException& error)
        {
            cout << error << endl;
            if (cin.eof())
            {
                puts("End of input");
                return 0;
            }
        }
    }
}
