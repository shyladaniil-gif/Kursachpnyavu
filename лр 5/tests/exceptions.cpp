#include "../Exc_Input.h"
#include "../Exc_file.h"
#include "../Exc_container.h"
#include "../SafeFunc.h"
#include <cassert>
#include <sstream>
#include <type_traits>
#include <utility>

static_assert(std::is_base_of_v<std::runtime_error, MyException>);
static_assert(std::is_same_v<
    decltype(std::declval<const MyException&>().getShortMessage()), const std::string&>);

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
            assert(std::string(error.getShortMessage()) == "test message");
        }
        catch (const std::out_of_range&)
        {
            assert(code < first || code > last);
        }
    }
}

void checkDetails()
{
    // Буква Я занимает два байта и не помещается в последний свободный байт.
    const std::string prefix(78, 'x');
    const std::string text = prefix + "Я!";
    const Exc_input input(ErrorCode::InvalidText, text, "brand");
    assert(input.getField() == "brand");
    assert(input.getShortMessage() == prefix);
    assert(input.what() == text);

    const Exc_file file(ErrorCode::FileOpen, std::string(80, 'z'), "watches.txt", "open");
    assert(file.getCode() == 101);
    assert(file.getPath() == "watches.txt");
    assert(file.getOperation() == "open");
    assert(file.getShortMessage() == std::string(79, 'z'));

    const Exc_container container(ErrorCode::ContainerIndex, "Bad index", "at", 2);
    assert(container.getCode() == 202);
    assert(container.getOperation() == "at");
    assert(container.getSize() == 2);

    std::ostringstream output;
    output << input << file << container;
    assert(output.str().find("field: brand") != std::string::npos);
    assert(output.str().find("file: watches.txt") != std::string::npos);
    assert(output.str().find("operation: at, size: 2") != std::string::npos);
}

template <typename Reader>
void checkInput(Reader read, const std::string& text, int code)
{
    std::istringstream input(text);
    try
    {
        read(input, "test field");
        assert(false && "Expected Exc_input");
    }
    catch (const Exc_input& error)
    {
        assert(error.getCode() == code);
        assert(error.getField() == "test field");
    }
}

int main()
{
    checkCodes<Exc_input>(1, 100);
    checkCodes<Exc_file>(101, 200);
    checkCodes<Exc_container>(201, 300);
    checkDetails();

    checkInput(input_string, "  \n", 4);
    checkInput(input_int, "", 9);
    checkInput(input_string, "abc1", 4);
    checkInput(input_bool, "maybe", 4);
    checkInput(input_int, "12x", 1);
    checkInput(input_double, "1..2", 1);
    checkInput(input_int, " 10", 1);
    checkInput(input_double, "NaN", 1);
    checkInput(input_double, "inf", 1);
    checkInput(input_int, "-2", 2);
    checkInput(input_double, "-1.5", 2);
    checkInput(input_int, std::string(40, '9'), 2);
    checkInput(input_double, std::string(400, '9'), 2);

    std::istringstream data("24\n125.50\nSmart Watch\nYeS\n");
    assert(input_int(data) == 24);
    assert(input_double(data) == 125.5);
    assert(input_string(data) == "Smart Watch");
    assert(input_bool(data));
}
