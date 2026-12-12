#pragma once
#include "MyException.h"

class Exc_file : public MyException
{
public:
	Exc_file(const char* err) : MyException(err)
		{ }
};