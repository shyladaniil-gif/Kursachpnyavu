#pragma once

#include "MyException.h"
#include <iostream>
#include <string>
#include <format>

struct Date
{
    int day = 1;                                                                                     
    int month = 1;                                                                                    
    int year = 2000;                                                                                  

    bool operator==(const Date& other) const;                                                        
    bool operator!=(const Date& other) const;                                                         
};

std::ostream& operator<<(std::ostream& stream, const Date& date);                                     

template<>
struct std::formatter<Date> : std::formatter<std::string>
{
    std::format_context::iterator format(const Date& date, std::format_context& ctx) const             
    {
        return std::formatter<std::string>::format(std::format("{:02}.{:02}.{:04}", date.day, date.month, date.year), ctx);
    }
};

#define SAFEINPUT_DATE_MIN_YEAR 1900                                                                  
#define SAFEINPUT_DATE_MAX_YEAR 2100                                                                   

namespace SafeInput
{
    long parse_long(const std::string& text);                                                          
    double parse_double(const std::string& text);                                                      

    void validate_range(long value, long min, long max, const std::string& raw_text);                  
    void validate_range(double value, double min, double max, const std::string& raw_text);            

    void validate_letters(const std::string& text);                                                     

    Date parse_date(const std::string& text);                                                           

    long read_int(std::istream& stream, const std::string& prompt, long min, long max);                
    double read_real(std::istream& stream, const std::string& prompt, double min, double max);          
    std::string read_letters(std::istream& stream, const std::string& prompt);                          
    Date read_date(std::istream& stream, const std::string& prompt);                                    
}

int input_int(std::istream& stream);
double input_double(std::istream& stream);
std::string input_string(std::istream& stream);
bool input_bool(std::istream& stream);
