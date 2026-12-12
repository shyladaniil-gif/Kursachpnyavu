#pragma once
#include "MyException.h"

class Exc_container : public MyException
{
public:
	Exc_container(const char* err) : MyException(err)
		{ }
};