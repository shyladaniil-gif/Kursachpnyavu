#pragma once

#include <exception>
#include <ostream>
#include <stdexcept>
#include <string>

class MyException : public std::exception
{
private:
    const int code;
    std::string message;

protected:
    MyException(int errorCode, const std::string& text) : code(errorCode), message(text) {}

    void checkRange(int first, int last) const
    {
        if (code < first || code > last)
            throw std::out_of_range("Error code " + std::to_string(code) +
                " must be in [" + std::to_string(first) + ", " + std::to_string(last) + "]");
    }

public:
    ~MyException() override = 0;
    int getCode() const noexcept { return code; }
    const char* what() const noexcept override { return message.c_str(); }
};

inline MyException::~MyException() = default;

inline std::ostream& operator<<(std::ostream& os, const MyException& error)
{
    return os << "Error " << error.getCode() << ": " << error.what();
}
