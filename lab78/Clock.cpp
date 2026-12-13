#include "Clock.h"
#include <iomanip>
#include "SafeFunc.h"
#include "Exc_Input.h"
#include "ErrorCode.h"
using namespace std;

Clock::Clock() : brand("Unknown"), price(0.0) 
{
    cout << "Constructor Clock (Default): " << brand << endl;
}

Clock::Clock(string b, double p) : brand(b), price(p) 
{
    cout << "Constructor Clock (Param): " << brand << endl;
}

Clock::~Clock() 
{
    cout << "Destructor Clock: " << brand << endl;
}

string Clock::getBrand() const
{ 
    return brand; 
}
void Clock::setBrand(const string& b)
{ 
    brand = b; 
}

double Clock::getPrice() const
{
    return price;
}
void Clock::setPrice(double p) 
{ 
    price = p; 
}

ostream& operator<<(ostream& os, const Clock& c) 
{
    if (&os == &cout)
        os << "|" << left << setw(19) << c.brand << "|" << setw(13) << c.price;
    else
        os << c.brand << " " << c.price;
    return os;
}

istream& operator>>(istream& is, Clock& c)
{
    string raw;

    if (&is == &cin)
        cout << "input brand: ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    SafeInput::validate_letters(raw);
    c.brand = raw;

    if (&is == &cin)
        cout << "input price: ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    double value = SafeInput::parse_double(raw);
    SafeInput::validate_range(value, 0.01, 1000000000.0, raw);
    c.price = value;

    return is;
}

void Clock::printTableHeader() {
    cout << left
        << setw(20) << "| brand"
        << setw(14) << "| price";
}

bool Clock::operator>(const Clock& other) const
{
    return this->brand > other.brand;
}

bool Clock::operator<(const Clock& other) const
{
    return this->brand < other.brand;
}
