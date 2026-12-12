#include "SmartWatch.h"
#include "SafeFunc.h"
#include "Exc_Input.h"
#include "Exc_file.h"
#include "Exc_container.h"
#include <deque>
#include <fstream>
#include <iostream>
#include <optional>
#include <sstream>

using namespace std;

namespace
{
    deque<SmartWatch> loadWatches(const string& path)
    {
        ifstream file(path);
        if (!file)
            throw Exc_file(Exc_file::OpenFailed, "Cannot open file: " + path);

        deque<SmartWatch> watches;
        file.exceptions(ios::badbit);
        try
        {
            while (file >> ws && !file.eof())
            {
                watches.emplace_back();
                file >> watches.back();
            }
        }
        catch (const Exc_input& error)
        {
            throw Exc_file(Exc_file::InvalidRecord, "Record " + to_string(watches.size()) +
                " in " + path + ": " + error.what());
        }
        catch (const ios::failure&)
        {
            throw Exc_file(Exc_file::ReadFailed, "Cannot read file: " + path);
        }
        return watches;
    }

    void printWatches(deque<SmartWatch>& watches, optional<size_t> number)
    {
        if (watches.empty())
            throw Exc_container(Exc_container::Empty, "The watch collection is empty.");
        if (number && (*number == 0 || *number > watches.size()))
            throw Exc_container(Exc_container::InvalidIndex,
                "Watch number must be between 1 and " + to_string(watches.size()) + ".");

        cout << '\n';
        watches.front().printTableHeader();
        if (number)
            cout << watches[*number - 1] << '\n';
        else
            for (const auto& watch : watches)
                cout << watch << '\n';
    }
}

int main(int argc, char* argv[])
{
    try
    {
        if (argc > 3)
            throw Exc_input(Exc_input::InvalidArguments, "Usage: lab5 [file [watch_number]]");

        optional<size_t> number;
        if (argc == 3)
        {
            istringstream argument(argv[2]);
            number = input_int(argument);
        }

        deque<SmartWatch> watches;
        if (argc == 1)
        {
            watches.emplace_back();
            cin >> watches.back();
        }
        else
            watches = loadWatches(argv[1]);

        printWatches(watches, number);
    }
    catch (const MyException& error)
    {
        cerr << error << '\n';
        return 1;
    }
    return 0;
}
