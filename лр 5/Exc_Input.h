#pragma once

#include "MyException.h"
#include <utility>

class Exc_input final : public MyException
{
private:
    std::string field;

    void printContext(std::ostream& os) const override
    {
        if (!field.empty())
            os << " [field: " << field << ']';
    }

public:
    Exc_input(int errorCode, const std::string& text, std::string fieldName = {})
        : MyException(errorCode, text), field(std::move(fieldName))
    {
        checkRange(1, 100);
    }

    const std::string& getField() const noexcept { return field; }
};
