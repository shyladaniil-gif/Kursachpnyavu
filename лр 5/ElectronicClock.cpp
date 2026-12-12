#include "ElectronicClock.h"
#include "SafeFunc.h"
#include <iomanip>
using namespace std;

ElectronicClock::ElectronicClock() : Clock(), displayType("LCD") 
{
    cout << "Constructor ElectronicClock (Default)" << endl;
}

ElectronicClock::ElectronicClock(string b, double p, string dt)
    : Clock(b, p), displayType(dt) 
{
    cout << "Constructor ElectronicClock (Param): " << brand << endl;
}

ElectronicClock::~ElectronicClock() 
{
    cout << "Destructor ElectronicClock: " << brand << endl;
}

string ElectronicClock::getDisplayType() const
{ 
    return displayType; 
}
void ElectronicClock::setDisplayType(const string& dt) 
{
    displayType = dt; 
}

ostream& operator<<(ostream& os, const ElectronicClock& ec)
{
    os << static_cast<const Clock&>(ec)
        << "|" << left << setw(19) << "electronic" << "|" << setw(15) << ec.displayType;
    return os;
}

istream& operator>>(istream& is, ElectronicClock& ec) 
{
    is >> static_cast<Clock&>(ec);
    cout << "Input display type: ";
    ec.displayType = input_string(is);
    return is;
}

void ElectronicClock::printTableHeader() {
    Clock::printTableHeader();
    cout << left
        << setw(20) << "| power type"
        << setw(16) << "| display";

}