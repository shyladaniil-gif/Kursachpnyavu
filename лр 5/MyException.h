#pragma once

#include <exception>
#include <ostream>
#include <stdexcept>
#include <string>

class MyException : public std::exception
{
private:
    const int code;

protected:
    explicit MyException(int errorCode) noexcept : code(errorCode) {}

    void checkRange(int first, int last) const
    {
        if (code < first || code > last)
            throw std::out_of_range("Error code " + std::to_string(code) +
                " must be in [" + std::to_string(first) + ", " + std::to_string(last) + "]");
    }

public:
    int getCode() const noexcept { return code; }
    const char* what() const noexcept override = 0;
};

inline std::ostream& operator<<(std::ostream& os, const MyException& error)
{
    return os << "Error " << error.getCode() << ": " << error.what();
}
