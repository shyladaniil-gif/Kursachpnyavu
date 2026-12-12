#include "SafeFunc.h"
#include "Exc_Input.h"
#include <algorithm>
#include <cctype>
#include <charconv>
#include <cmath>
#include <iostream>
#include <type_traits>

static void requireInput(bool condition, ErrorCode code, const char* message,
                         const std::string& field)
{
    if (!condition)
        throw Exc_input(code, message, field);
}

template <typename T>
static T parseNumber(const std::string& text, const std::string& field)
{
    T value{};
    const char* end = text.data() + text.size();
    const auto result = std::from_chars(text.data(), end, value);
    requireInput(result.ec != std::errc::result_out_of_range, ErrorCode::NumberOutOfRange,
                 "Number is out of range.", field);
    requireInput(result.ec == std::errc{} && result.ptr == end && std::isfinite(value),
                 ErrorCode::InvalidNumber,
                 std::is_integral_v<T> ? "Enter a whole number."
                                       : "Enter a finite number, e.g. 125.50.",
                 field);
    requireInput(value >= 0, ErrorCode::NumberOutOfRange,
                 "Number must be non-negative.", field);
    return value;
}

static int parseInt(const std::string& text, const std::string& field, bool)
{
    return parseNumber<int>(text, field);
}

static double parseDouble(const std::string& text, const std::string& field, bool interactive)
{
    std::string normalized = text;
    if (interactive)
        std::replace(normalized.begin(), normalized.end(), ',', '.');
    return parseNumber<double>(normalized, field);
}

static std::string parseString(const std::string& text, const std::string& field, bool)
{
    const auto first = text.find_first_not_of(' ');
    requireInput(first != std::string::npos, ErrorCode::InvalidText,
                 "The line is empty.", field);
    for (char ch : text)
    {
        requireInput(std::isalpha(static_cast<unsigned char>(ch)) || ch == ' ' ||
                         ch == ',' || ch == '.',
                     ErrorCode::InvalidText,
                     "Use letters, spaces, commas and periods only.", field);
    }
    return text.substr(first, text.find_last_not_of(' ') - first + 1);
}

static bool parseBool(const std::string& text, const std::string& field, bool)
{
    std::string normalized = text;
    for (char& ch : normalized)
        ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));

    if (normalized == "1" || normalized == "true" || normalized == "yes" || normalized == "y")
        return true;
    if (normalized == "0" || normalized == "false" || normalized == "no" || normalized == "n")
        return false;
    throw Exc_input(ErrorCode::InvalidText,
                    "Enter 1/0, true/false, y/n or yes/no.", field);
}

static std::string readLine(std::istream& is, const std::string& field)
{
    const bool interactive = &is == &std::cin;
    if (interactive && !field.empty())
        std::cout << "Input " << field << ": ";

    std::string line;
    if (!std::getline(is, line))
    {
        if (interactive && is.eof() && !is.bad())
            throw Exc_input(ErrorCode::InputCancelled, "End of input.", field);
        throw Exc_input(ErrorCode::InputReadFailed, "Could not read the next field.", field);
    }
    if (!line.empty() && line.back() == '\r')
        line.pop_back();
    if (interactive && line == ":q")
        throw Exc_input(ErrorCode::InputCancelled, "Input cancelled.", field);
    return line;
}

int input_int(std::istream& is, const std::string& field)
{
    const bool interactive = &is == &std::cin;
    while (true)
    {
        const std::string line = readLine(is, field);
        try
        {
            return parseInt(line, field, interactive);
        }
        catch (const Exc_input& error)
        {
            // В файле следующая строка — уже другое поле, поэтому повторного запроса нет.
            if (!interactive)
                throw;
            std::cout << error << '\n';
        }
    }
}

double input_double(std::istream& is, const std::string& field)
{
    const bool interactive = &is == &std::cin;
    while (true)
    {
        const std::string line = readLine(is, field);
        try
        {
            return parseDouble(line, field, interactive);
        }
        catch (const Exc_input& error)
        {
            if (!interactive)
                throw;
            std::cout << error << '\n';
        }
    }
}

std::string input_string(std::istream& is, const std::string& field)
{
    const bool interactive = &is == &std::cin;
    while (true)
    {
        const std::string line = readLine(is, field);
        try
        {
            return parseString(line, field, interactive);
        }
        catch (const Exc_input& error)
        {
            if (!interactive)
                throw;
            std::cout << error << '\n';
        }
    }
}

bool input_bool(std::istream& is, const std::string& field)
{
    const bool interactive = &is == &std::cin;
    while (true)
    {
        const std::string line = readLine(is, field);
        try
        {
            return parseBool(line, field, interactive);
        }
        catch (const Exc_input& error)
        {
            if (!interactive)
                throw;
            std::cout << error << '\n';
        }
    }
}
