#pragma once

#include "MyException.h"
#include <utility>

class Exc_input final : public MyException
{
private:
    std::string input_value;
public:
    Exc_input(int code, const char* message, const char* value) : MyException(code, message), input_value(value)
    {}

    std::string get_input_value() const
    {
        return input_value;
    }

    void print(std::ostream& stream) const override
    {
        MyException::print(stream);
        stream << " (input: \"" << this->input_value << "\")";
    }
};