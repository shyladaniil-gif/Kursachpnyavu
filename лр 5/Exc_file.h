#pragma once

#include "MyException.h"
#include <utility>

class Exc_file final : public MyException
{
private:
    std::string path;
    std::string operation;

    void printContext(std::ostream& os) const override
    {
        if (!path.empty())
            os << " [file: " << path << ']';
        if (!operation.empty())
            os << " [operation: " << operation << ']';
    }

public:
    Exc_file(int errorCode, const std::string& text, std::string filePath = {},
             std::string action = {})
        : MyException(errorCode, text), path(std::move(filePath)), operation(std::move(action))
    {
        checkRange(101, 200);
    }

    const std::string& getPath() const noexcept { return path; }
    const std::string& getOperation() const noexcept { return operation; }
};
