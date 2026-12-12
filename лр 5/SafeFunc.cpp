#include "SafeFunc.h"
#include "Exc_Input.h"
#include <cctype>
#include <charconv>
#include <cmath>
#include <iostream>

using namespace std;

namespace
{
    template <typename Parser>
    auto readValue(istream& is, const char* prompt, Parser parse)
    {
        const bool interactive = &is == &cin;
        while (true)
        {
            if (interactive)
                cout << prompt;

            string line;
            if (!getline(is, line))
                throw Exc_input(Exc_input::ReadFailed, "Input ended or could not be read.");

            try
            {
                const auto first = line.find_first_not_of(" \t\r");
                if (first == string::npos)
                    throw Exc_input(Exc_input::EmptyLine, "The line is empty.");

                const auto last = line.find_last_not_of(" \t\r");
                return parse(line.substr(first, last - first + 1));
            }
            catch (const Exc_input& error)
            {
                // Повторный ввод возможен только с клавиатуры. В файле следующая строка — уже другое поле.
                if (!interactive)
                    throw;
                cout << error << '\n';
            }
        }
    }
}

int input_int(istream& is, const char* prompt)
{
    return readValue(is, prompt, [](const string& text) {
        int value = 0;
        const char* end = text.data() + text.size();
        const auto result = from_chars(text.data(), end, value);
        if (result.ec == errc::result_out_of_range)
            throw Exc_input(Exc_input::NumberOutOfRange, "Integer is out of range.");
        if (result.ec != errc{} || result.ptr != end || text.front() == '-')
            throw Exc_input(Exc_input::InvalidInteger, "Enter a non-negative integer.");
        return value;
    });
}

double input_double(istream& is, const char* prompt)
{
    return readValue(is, prompt, [](const string& text) {
        double value = 0;
        const char* end = text.data() + text.size();
        const auto result = from_chars(text.data(), end, value, chars_format::fixed);
        if (result.ec == errc::result_out_of_range)
            throw Exc_input(Exc_input::NumberOutOfRange, "Decimal number is out of range.");
        if (result.ec != errc{} || result.ptr != end || text.front() == '-' || !isfinite(value))
            throw Exc_input(Exc_input::InvalidDecimal, "Enter a non-negative number, e.g. 125.50.");
        return value;
    });
}

string input_string(istream& is, const char* prompt)
{
    return readValue(is, prompt, [](string text) {
        for (char ch : text)
        {
            if (!isalpha(static_cast<unsigned char>(ch)) && ch != ' ' && ch != ',' && ch != '.')
                throw Exc_input(Exc_input::InvalidText, "Use letters, spaces, commas and periods only.");
        }
        return text;
    });
}

bool input_bool(istream& is, const char* prompt)
{
    return readValue(is, prompt, [](string text) {
        for (char& ch : text)
            ch = static_cast<char>(tolower(static_cast<unsigned char>(ch)));

        if (text == "1" || text == "true" || text == "yes" || text == "y")
            return true;
        if (text == "0" || text == "false" || text == "no" || text == "n")
            return false;
        throw Exc_input(Exc_input::InvalidBoolean, "Enter 1/0, true/false, y/n or yes/no.");
    });
}
