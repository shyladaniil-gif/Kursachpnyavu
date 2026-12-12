#pragma once

#include "MyException.h"
#include <cstddef>
#include <utility>

class Exc_container final : public MyException
{
private:
    std::string operation;
    std::size_t size;

    void printContext(std::ostream& os) const override
    {
        if (!operation.empty())
            os << " [operation: " << operation << ", size: " << size << ']';
    }

public:
    Exc_container(int errorCode, const std::string& text, std::string action = {},
                  std::size_t containerSize = 0)
        : MyException(errorCode, text), operation(std::move(action)), size(containerSize)
    {
        checkRange(201, 300);
    }

    const std::string& getOperation() const noexcept { return operation; }
    std::size_t getSize() const noexcept { return size; }
};
