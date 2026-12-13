#pragma once

#include "MyException.h"
#include <cstddef>
#include <utility>

class Exc_container final : public MyException
{
    
private:
    int info;                                                                                    
public:
    Exc_container(int code, const char* message, int info) : MyException(code, message), info(info)
    {}

    int get_info() const
    {
        return info;
    }

    void print(std::ostream& stream) const override
    {
        MyException::print(stream);
        stream << " (value: " << this->info << ")";
    }
};