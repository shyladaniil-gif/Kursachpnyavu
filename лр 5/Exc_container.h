#pragma once

#include "MyException.h"

class Exc_container : public MyException
{
private:
    std::string message;

public:
    enum Code
    {
        Empty = 201,
        InvalidIndex = 202
    };

    Exc_container(int errorCode, const std::string& text) : MyException(errorCode), message(text)
    {
        checkRange(201, 300);
    }

    const char* what() const noexcept override { return message.c_str(); }
};
