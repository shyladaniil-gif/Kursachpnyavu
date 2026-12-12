#pragma once

#include <istream>
#include <string>

int input_int(std::istream& is, const std::string& field = {});
double input_double(std::istream& is, const std::string& field = {});
std::string input_string(std::istream& is, const std::string& field = {});
bool input_bool(std::istream& is, const std::string& field = {});
