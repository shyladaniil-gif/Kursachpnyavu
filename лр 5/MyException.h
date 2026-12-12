#pragma once
#include <iostream>
#include <exception>

class MyException : public std::exception
{
private:
	std::string msg;
public:
	MyException(const char* err) : msg(err)
		{ }
	MyException(const MyException& other) : msg(other.msg)
		{ }
	~MyException()
		{ }
	const char* what() const noexcept override
	{
		return msg.c_str();
	}
};