#include "SafeFunc.h"
#include "Exc_Input.h"
#include <algorithm>
#include <cctype>
#include <charconv>
#include <cmath>
#include <iostream>
#include <type_traits>

using namespace std;

namespace
{
    void require(bool condition, ErrorCode code, const char* message, const string& field)
    {
        if (!condition)
            throw Exc_input(code, message, field);
    }

    template <typename T>
    T parseNumber(const string& text, const string& field)
    {
        T value{};
        const char* end = text.data() + text.size();
        const auto result = from_chars(text.data(), end, value);
        require(result.ec != errc::result_out_of_range, ErrorCode::NumberOutOfRange,
                "Number is out of range.", field);
        require(result.ec == errc{} && result.ptr == end && isfinite(value), ErrorCode::InvalidNumber,
                is_integral_v<T> ? "Enter a whole number." : "Enter a finite number, e.g. 125.50.", field);
        require(value >= 0, ErrorCode::NumberOutOfRange, "Number must be non-negative.", field);
        return value;
    }

    template <typename Parser>
    auto readValue(istream& is, const string& field, Parser parse)
    {
        const bool interactive = &is == &cin;
        while (true)
        {
            if (interactive && !field.empty())
                cout << "Input " << field << ": ";

            // Отмена и ошибки потока не должны приводить к повторному запросу.
            string line;
            if (!getline(is, line))
            {
                if (interactive && is.eof() && !is.bad())
                    throw Exc_input(ErrorCode::InputCancelled, "End of input.", field);
                throw Exc_input(ErrorCode::InputReadFailed, "Could not read the next field.", field);
            }
            if (!line.empty() && line.back() == '\r')
                line.pop_back();
            if (interactive && line == ":q")
                throw Exc_input(ErrorCode::InputCancelled, "Input cancelled.", field);

            try
            {
                return parse(line, field);
            }
            catch (const Exc_input& error)
            {
                // В файле следующая строка — уже другое поле.
                if (!interactive)
                    throw;
                cout << error << '\n';
            }
        }
    }
}

int input_int(istream& is, const string& field)
{
    return readValue(is, field, parseNumber<int>);
}

double input_double(istream& is, const string& field)
{
    return readValue(is, field, [&is](string text, const string& name) {
        if (&is == &cin)
            replace(text.begin(), text.end(), ',', '.');
        return parseNumber<double>(text, name);
    });
}

string input_string(istream& is, const string& field)
{
    return readValue(is, field, [](const string& text, const string& name) {
        const auto first = text.find_first_not_of(' ');
        require(first != string::npos, ErrorCode::InvalidText, "The line is empty.", name);
        for (char ch : text)
        {
            require(isalpha(static_cast<unsigned char>(ch)) || ch == ' ' || ch == ',' || ch == '.',
                    ErrorCode::InvalidText, "Use letters, spaces, commas and periods only.", name);
        }
        return text.substr(first, text.find_last_not_of(' ') - first + 1);
    });
}

bool input_bool(istream& is, const string& field)
{
    return readValue(is, field, [](string text, const string& name) {
        for (char& ch : text)
            ch = static_cast<char>(tolower(static_cast<unsigned char>(ch)));

        if (text == "1" || text == "true" || text == "yes" || text == "y")
            return true;
        if (text == "0" || text == "false" || text == "no" || text == "n")
            return false;
        throw Exc_input(ErrorCode::InvalidText, "Enter 1/0, true/false, y/n or yes/no.", name);
    });
}
