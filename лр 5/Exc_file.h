#pragma once

#include "MyException.h"

class Exc_file : public MyException
{
private:
    std::string message;

public:
    enum Code
    {
        OpenFailed = 101,
        InvalidRecord = 102,
        ReadFailed = 103
    };

    Exc_file(int errorCode, const std::string& text) : MyException(errorCode), message(text)
    {
        checkRange(101, 200);
    }

    const char* what() const noexcept override { return message.c_str(); }
};
