#pragma once

#include "ErrorCode.h"
#include <algorithm>
#include <ostream>
#include <stdexcept>
#include <string>

class MyException
{
protected:
    int code;
    std::string msg;

public:

    MyException(int code, std::string err) : code(code), msg(err)
    {}
    virtual ~MyException() = default;

    int getCode() const noexcept 
    {
        return code;
    }
    std::string getMsg() const noexcept 
    {
        return msg;
    }

    virtual void print(std::ostream& stream) const
    {
        stream << "[code " << this->code << "] " << this->msg;
    }

    friend std::ostream& operator<<(std::ostream& stream, const MyException& error)
    {
        error.print(stream);
        return stream;
    }

};