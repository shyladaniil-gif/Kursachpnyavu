#include "Clock.h"
#include "SafeFunc.h"
#include <iomanip>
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
    os << "|" << left << setw(19) << c.brand << "|" << setw(13) << c.price;
     return os;

}

istream& operator>>(istream& is, Clock& c)
{
    c.brand = input_string(is, "input brand: ");
    c.price = input_double(is, "input price: ");
    return is;
}

void Clock::printTableHeader() {
    cout << left
        << setw(20) << "| brand"
        << setw(14) << "| price";
}

