#include "ElectronicClock.h"
#include <iomanip>
#include "SafeFunc.h"
#include "Exc_Input.h"
#include "ErrorCode.h"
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
    if (&os == &cout)
        os << static_cast<const Clock&>(ec)
            << "|" << left << setw(19) << "electronic" << "|" << setw(15) << ec.displayType;
    else
        os << static_cast<const Clock&>(ec) << " " << ec.displayType;
    return os;
}

istream& operator>>(istream& is, ElectronicClock& ec)
{
    is >> static_cast<Clock&>(ec);

    string raw;
    if (&is == &cin)
        cout << "Input display type: ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    SafeInput::validate_letters(raw);
    ec.displayType = raw;

    return is;
}

void ElectronicClock::printTableHeader() {
    Clock::printTableHeader();
    cout << left
        << setw(20) << "| power type"
        << setw(16) << "| display";

}
