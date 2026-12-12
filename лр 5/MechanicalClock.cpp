#include "MechanicalClock.h"
#include "SafeFunc.h"
#include <iomanip>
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

ostream& operator<<(ostream& os, const MechanicalClock& ec)
{
    os << static_cast<const Clock&>(ec)
        << "|" << left << setw(19) << "mechanical" << "|" << setw(15) << ec.powerReserve;
    return os;
}

istream& operator>>(istream& is, MechanicalClock& mc) 
{
    is >> static_cast<Clock&>(mc);
    cout << "Input power reserve (hours): ";
    mc.powerReserve = input_int(is);
    return is;
}


void MechanicalClock::printTableHeader() {
    Clock::printTableHeader();
    cout << left
        << setw(20) << "| power type"
        << setw(16) << "| power reserve";

}