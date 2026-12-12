#pragma once

#include <istream>
#include <string>

int input_int(std::istream& is, const char* prompt = "");
double input_double(std::istream& is, const char* prompt = "");
std::string input_string(std::istream& is, const char* prompt = "");
bool input_bool(std::istream& is, const char* prompt = "");
