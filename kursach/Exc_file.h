#pragma once

#include "MyException.h"
#include <string>

// Kursach. File operation exceptions (codes 101-105 from ErrorCode.h)
// and the undo-stack exception (301).
class Exc_file final : public MyException
{
private:
    std::string filename;

public:
    Exc_file(int code, const char* message, std::string filename)
        : MyException(code, message), filename(std::move(filename))
    {}

    std::string get_filename() const
    {
        return filename;
    }

    void print(std::ostream& stream) const override
    {
        MyException::print(stream);
        stream << " (file: \"" << this->filename << "\")";
    }
};

class Exc_undo final : public MyException
{
public:
    Exc_undo(int code, const char* message) : MyException(code, message)
    {}
};
