#include "SafeFunc.h"
#include "Exc_Input.h"
#include "ErrorCode.h"
#include <charconv>
#include <cctype>
#include <format>
#include <limits>
#include <vector>


bool Date::operator==(const Date& other) const
{
    return this->day == other.day && this->month == other.month && this->year == other.year;
}


bool Date::operator!=(const Date& other) const
{
    return !(*this == other);
}


std::ostream& operator<<(std::ostream& stream, const Date& date)
{
    stream << std::format("{:02}.{:02}.{:04}", date.day, date.month, date.year);
    return stream;
}

namespace
{

    enum class Alphabet
    {
        None,                                                                                       
        Latin,                                                                                     
        Cyrillic                                                                                    
    };

  
    char32_t decode_utf8(const std::string& text, std::size_t& pos)
    {
        unsigned char lead = static_cast<unsigned char>(text[pos]);

        if (lead < 0x80)
        {
            pos += 1;
            return lead;
        }

        if ((lead & 0xE0) == 0xC0 && pos + 1 < text.size())
        {
            unsigned char next = static_cast<unsigned char>(text[pos + 1]);
            char32_t code = static_cast<char32_t>((lead & 0x1F) << 6 | (next & 0x3F));
            pos += 2;
            return code;
        }

        pos += 1;
        return lead;
    }

  
    Alphabet classify_codepoint(char32_t code)
    {
        if ((code >= U'a' && code <= U'z') || (code >= U'A' && code <= U'Z'))
            return Alphabet::Latin;

        // Cyrillic (Russian/Belarusian/Ukrainian) letters as universal character names, encoding-independent
        if ((code >= U'\u0430' && code <= U'\u044F') || (code >= U'\u0410' && code <= U'\u042F') ||
            code == U'\u0451' || code == U'\u0401' || code == U'\u045E' || code == U'\u040E' ||
            code == U'\u0456' || code == U'\u0406')
            return Alphabet::Cyrillic;

        return Alphabet::None;
    }
}

namespace SafeInput
{
  
    long parse_long(const std::string& text)
    {
        if (text.empty())
            throw Exc_input(INPUT_ERR_EMPTY, "Empty input instead of integer.", text.c_str());

        long value = 0;
        auto [ptr, error] = std::from_chars(text.data(), text.data() + text.size(), value);

        if (error != std::errc{} || ptr != text.data() + text.size())
            throw Exc_input(INPUT_ERR_NOT_INTEGER, "Input is not an integer.", text.c_str());

        return value;
    }


    double parse_double(const std::string& text)
    {
        if (text.empty())
            throw Exc_input(INPUT_ERR_EMPTY, "Empty input instead of number.", text.c_str());

        double value = 0;
        auto [ptr, error] = std::from_chars(text.data(), text.data() + text.size(), value);

        if (error != std::errc{} || ptr != text.data() + text.size())
            throw Exc_input(INPUT_ERR_NOT_REAL, "Input is not a valid real number.", text.c_str());

        return value;
    }


    void validate_range(long value, long min, long max, const std::string& raw_text)
    {
        if (value < min || value > max)
        {
            std::string message = std::format("Number is out of range [{}; {}].", min, max);
            throw Exc_input(INPUT_ERR_OUT_OF_RANGE, message.c_str(), raw_text.c_str());
        }
    }


    void validate_range(double value, double min, double max, const std::string& raw_text)
    {
        if (value < min || value > max)
        {
            std::string message = std::format("Number is out of range [{}; {}].", min, max);
            throw Exc_input(INPUT_ERR_OUT_OF_RANGE, message.c_str(), raw_text.c_str());
        }
    }

    void validate_letters(const std::string& text)
    {
        if (text.empty())
            throw Exc_input(INPUT_ERR_EMPTY, "Empty input instead of letters.", text.c_str());

        Alphabet expected = Alphabet::None;
        std::size_t pos = 0;
        while (pos < text.size())
        {
            char32_t code = decode_utf8(text, pos);
            Alphabet current = classify_codepoint(code);

            if (current == Alphabet::None)
                throw Exc_input(INPUT_ERR_INVALID_LETTERS,
                    "Only letters of a single alphabet are allowed.", text.c_str());

            if (expected == Alphabet::None)
                expected = current;
            else if (current != expected)
                throw Exc_input(INPUT_ERR_INVALID_LETTERS,
                    "Cannot mix Latin and Cyrillic letters.", text.c_str());
        }
    }


    Date parse_date(const std::string& text)
    {
        std::vector<std::string> parts;
        std::string current;
        for (char symbol : text)
        {
            if (symbol == '.')
            {
                parts.push_back(current);
                current.clear();
            }
            else
            {
                current += symbol;
            }
        }
        parts.push_back(current);

        if (parts.size() != 3 || parts[0].empty() || parts[1].empty() || parts[2].empty())
            throw Exc_input(INPUT_ERR_DATE_FORMAT,
                "Expected date format: dd.mm.yyyy (e.g., 20.10.2024).", text.c_str());

        Date date;
        try
        {
            date.day = static_cast<int>(parse_long(parts[0]));
            date.month = static_cast<int>(parse_long(parts[1]));
            date.year = static_cast<int>(parse_long(parts[2]));
        }
        catch (const Exc_input&)
        {
            throw Exc_input(INPUT_ERR_DATE_FORMAT,
                "Date parts must be valid integers (dd.mm.yyyy).", text.c_str());
        }

        if (date.day < 1 || date.day > 31 || date.month < 1 || date.month > 12 ||
            date.year < SAFEINPUT_DATE_MIN_YEAR || date.year > SAFEINPUT_DATE_MAX_YEAR)
            throw Exc_input(INPUT_ERR_DATE_VALUE,
                "Date day/month/year is out of allowed range.", text.c_str());

        return date;
    }


    long read_int(std::istream& stream, const std::string& prompt, long min, long max)
    {
        while (true)
        {
            std::cout << prompt;
            std::string token;
            if (!(stream >> token))
                throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");

            try
            {
                long value = parse_long(token);
                validate_range(value, min, max, token);
                return value;
            }
            catch (const Exc_input& error)
            {
                std::cout << error << '\n';
            }
        }
    }


    double read_real(std::istream& stream, const std::string& prompt, double min, double max)
    {
        while (true)
        {
            std::cout << prompt;
            std::string token;
            if (!(stream >> token))
                throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");

            try
            {
                double value = parse_double(token);
                validate_range(value, min, max, token);
                return value;
            }
            catch (const Exc_input& error)
            {
                std::cout << error << '\n';
            }
        }
    }

    std::string read_letters(std::istream& stream, const std::string& prompt)
    {
        while (true)
        {
            std::cout << prompt;
            std::string token;
            if (!(stream >> token))
                throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");

            try
            {
                validate_letters(token);
                return token;
            }
            catch (const Exc_input& error)
            {
                std::cout << error << '\n';
            }
        }
    }


    Date read_date(std::istream& stream, const std::string& prompt)
    {
        while (true)
        {
            std::cout << prompt;
            std::string token;
            if (!(stream >> token))
                throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");

            try
            {
                return parse_date(token);
            }
            catch (const Exc_input& error)
            {
                std::cout << error << '\n';
            }
        }
    }
}

int input_int(std::istream& stream)
{
    return static_cast<int>(SafeInput::read_int(stream, "",
        static_cast<long>(std::numeric_limits<int>::min()),
        static_cast<long>(std::numeric_limits<int>::max())));
}


double input_double(std::istream& stream)
{
    return SafeInput::read_real(stream, "",
        std::numeric_limits<double>::lowest(),
        std::numeric_limits<double>::max());
}


std::string input_string(std::istream& stream)
{
    return SafeInput::read_letters(stream, "");
}


bool input_bool(std::istream& stream)
{
    while (true)
    {
        std::string token;
        if (!(stream >> token))
            throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");

        std::string lower;
        lower.reserve(token.size());
        for (unsigned char symbol : token)
            lower.push_back(static_cast<char>(std::tolower(symbol)));

        if (lower == "yes" || lower == "y" || lower == "true" || lower == "1")
            return true;

        if (lower == "no" || lower == "n" || lower == "false" || lower == "0")
            return false;

        std::cout << Exc_input(INPUT_ERR_NOT_BOOL, "Expected yes or no.", token.c_str()) << '\n';
    }
}
