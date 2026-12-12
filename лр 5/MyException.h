#pragma once

#include "ErrorCode.h"
#include <algorithm>
#include <ostream>
#include <stdexcept>
#include <string>

class MyException : public std::runtime_error
{
private:
    const int code;
    char shortMessage[80]{};

    virtual void printContext(std::ostream& os) const = 0;

protected:
    MyException(int errorCode, const std::string& text)
        : std::runtime_error(text), code(errorCode)
    {
        // what() возвращает полный текст. Краткую копию не обрываем внутри символа UTF-8.
        auto length = std::min(text.size(), sizeof(shortMessage) - 1);
        while (length > 0 && length < text.size() &&
               (static_cast<unsigned char>(text[length]) & 0xC0) == 0x80)
            --length;
        std::copy_n(text.data(), length, shortMessage);
    }

    void checkRange(int first, int last) const
    {
        if (code < first || code > last)
            throw std::out_of_range("Error code " + std::to_string(code) +
                " must be in [" + std::to_string(first) + ", " + std::to_string(last) + "]");
    }

public:
    int getCode() const noexcept { return code; }
    const char* getShortMessage() const noexcept { return shortMessage; }

    friend std::ostream& operator<<(std::ostream& os, const MyException& error)
    {
        os << (error.code == ErrorCode::InputCancelled ? "Cancelled " : "Error ")
           << error.code << ": " << error.what();
        error.printContext(os);
        return os;
    }
};
