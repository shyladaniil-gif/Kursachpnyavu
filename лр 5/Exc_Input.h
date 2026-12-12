#pragma once
#include "MyException.h"

class Exc_input : public MyException
{
public:
	Exc_input(const char* err) : MyException(err)
		{ }
};