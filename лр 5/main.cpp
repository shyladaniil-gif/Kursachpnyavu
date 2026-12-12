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
            throw Exc_file(ErrorCode::FileOpen, "Cannot open the file.", path, "open");

        deque<SmartWatch> watches;
        file.exceptions(ios::badbit);
        try
        {
            while (file.peek() != char_traits<char>::eof())
            {
                watches.emplace_back();
                file >> watches.back();
            }
        }
        catch (const Exc_input& error)
        {
            // В файле ошибка поля означает неверный формат всей записи.
            throw Exc_file(ErrorCode::FileFormat, "Record " + to_string(watches.size()) +
                ", field " + error.getField() + ": " + error.what(), path, "read");
        }
        catch (const ios::failure& error)
        {
            throw Exc_file(ErrorCode::FileRead, error.what(), path, "read");
        }
        return watches;
    }

    void printWatches(deque<SmartWatch>& watches, optional<size_t> number)
    {
        if (watches.empty())
            throw Exc_container(ErrorCode::ContainerEmpty, "The watch collection is empty.",
                                "front", watches.size());
        if (number && (*number == 0 || *number > watches.size()))
            throw Exc_container(ErrorCode::ContainerIndex, "Watch number " + to_string(*number) +
                                " is out of range.", "at", watches.size());

        cout << '\n';
        watches.front().printTableHeader();
        if (number)
            cout << watches.at(*number - 1) << '\n';
        else
            for (const auto& watch : watches)
                cout << watch << '\n';
    }
}

static int runApplication(int argc, char* argv[])
{
    try
    {
        if (argc > 3)
            throw Exc_input(ErrorCode::InvalidArgument, "Usage: lab5 [file [watch_number]]", "arguments");

        optional<size_t> number;
        if (argc == 3)
        {
            istringstream argument(argv[2]);
            number = input_int(argument, "watch number");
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
        if (error.getCode() == ErrorCode::InputCancelled)
        {
            if (!cin.fail())
                cout << error << '\n';
            return 0;
        }
        cerr << error << '\n';
        return 1;
    }
    catch (const std::exception& error)
    {
        cerr << "Error: " << error.what() << '\n';
        return 1;
    }
    return 0;
}

int main(int argc, char* argv[])
{
    return runApplication(argc, argv);
}
