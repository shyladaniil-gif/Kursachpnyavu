#pragma once

#include "MyException.h"

class Exc_container : public MyException
{
public:
    enum Code
    {
        Empty = 201,
        InvalidIndex = 202
    };

    Exc_container(int errorCode, const std::string& text) : MyException(errorCode, text)
    {
        checkRange(201, 300);
    }
};
