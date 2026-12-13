#pragma once

#include "MyException.h"
#include <utility>

class Exc_file final : public MyException
{
public:
	std::string file_name;
public:
	Exc_file(int code, const char* message, const char* file) : MyException(code, message), file_name(file)
	{}

	std::string get_file_name() const
	{
		return file_name;
	}

	void print(std::ostream& stream) const override
	{
		MyException::print(stream);
		stream << " (file: \"" << this->file_name << "\")";
	}
};