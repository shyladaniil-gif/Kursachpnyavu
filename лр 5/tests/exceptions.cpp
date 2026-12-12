#include "../Exc_Input.h"
#include "../Exc_file.h"
#include "../Exc_container.h"
#include "../SafeFunc.h"
#include <cassert>
#include <sstream>

// Проверяем весь диапазон и по одному недопустимому коду с каждой стороны.
template <typename Error>
void checkCodes(int first, int last)
{
    for (int code = first - 1; code <= last + 1; ++code)
    {
        try
        {
            const Error original(code, "test message");
            throw original;
        }
        catch (const MyException& error)
        {
            assert(first <= code && code <= last);
            assert(error.getCode() == code);
            assert(std::string(error.what()) == "test message");
        }
        catch (const std::out_of_range&)
        {
            assert(code < first || code > last);
        }
    }
}

template <typename Reader>
void checkInput(Reader read, const std::string& text, int code)
{
    std::istringstream input(text);
    try
    {
        read(input, "");
        assert(false && "Expected Exc_input");
    }
    catch (const Exc_input& error)
    {
        assert(error.getCode() == code);
    }
}

int main()
{
    checkCodes<Exc_input>(1, 100);
    checkCodes<Exc_file>(101, 200);
    checkCodes<Exc_container>(201, 300);

    checkInput(input_string, "  \n", 1);
    checkInput(input_int, "", 2);
    checkInput(input_string, "abc1", 3);
    checkInput(input_bool, "maybe", 4);
    checkInput(input_int, "12x", 50);
    checkInput(input_double, "1..2", 51);
    checkInput(input_int, std::string(40, '9'), 52);
    checkInput(input_double, std::string(400, '9'), 52);

    std::istringstream data("24\n125.50\nSmart Watch\nYeS\n");
    assert(input_int(data) == 24);
    assert(input_double(data) == 125.5);
    assert(input_string(data) == "Smart Watch");
    assert(input_bool(data));
}
