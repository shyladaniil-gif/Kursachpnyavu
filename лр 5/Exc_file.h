#pragma once

#include "MyException.h"

class Exc_file : public MyException
{
public:
    enum Code
    {
        OpenFailed = 101,
        InvalidRecord = 102,
        ReadFailed = 103
    };

    Exc_file(int errorCode, const std::string& text) : MyException(errorCode, text)
    {
        checkRange(101, 200);
    }
};
