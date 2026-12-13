#include "MechanicalClock.h"
#include <iomanip>
#include "SafeFunc.h"
#include "Exc_Input.h"
#include "ErrorCode.h"
using namespace std;

MechanicalClock::MechanicalClock() : Clock(), powerReserve(0) 
{
    cout << "Constructor MechanicalClock (Default)" << endl;
}

MechanicalClock::MechanicalClock(string b, double p, int pr)
    : Clock(b, p), powerReserve(pr) 
{
    cout << "Constructor MechanicalClock (Param): " << brand << endl;
}

MechanicalClock::~MechanicalClock() 
{
    cout << "Destructor MechanicalClock: " << brand << endl;
}

int MechanicalClock::getPowerReserve() const 
{ 
    return powerReserve; 
}
void MechanicalClock::setPowerReserve(int pr) 
{
    powerReserve = pr; 
}

void MechanicalClock::windUp() 
{
    cout << "Clock " << brand << " winded up. Power reserve: "
        << powerReserve << " h." << endl;
}

ostream& operator<<(ostream& os, const MechanicalClock& mc)
{
    if (&os == &cout)
        os << static_cast<const Clock&>(mc)
            << "|" << left << setw(19) << "mechanical" << "|" << setw(15) << mc.powerReserve;
    else
        os << static_cast<const Clock&>(mc) << " " << mc.powerReserve;
    return os;
}

istream& operator>>(istream& is, MechanicalClock& mc)
{
    is >> static_cast<Clock&>(mc);

    string raw;
    if (&is == &cin)
        cout << "Input power reserve (hours): ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    long hours = SafeInput::parse_long(raw);
    SafeInput::validate_range(hours, 1L, 100000L, raw);
    mc.powerReserve = static_cast<int>(hours);

    return is;
}

void MechanicalClock::printTableHeader() {
    Clock::printTableHeader();
    cout << left
        << setw(20) << "| power type"
        << setw(16) << "| power reserve";

}
