#pragma once

#include "MyException.h"

class Exc_input : public MyException
{
public:
    enum Code
    {
        EmptyLine = 1,
        ReadFailed = 2,
        InvalidText = 3,
        InvalidBoolean = 4,
        InvalidArguments = 5,
        InvalidInteger = 50,
        InvalidDecimal = 51,
        NumberOutOfRange = 52
    };

    Exc_input(int errorCode, const std::string& text) : MyException(errorCode, text)
    {
        checkRange(1, 100);
    }
};
