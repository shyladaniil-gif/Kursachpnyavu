#include "WallClock.h"
#include "SafeFunc.h"
#include <iomanip>
using namespace std;

WallClock::WallClock() : MechanicalClock(), diameter(0.0)
{
    cout << "Constructor WallClock (Default)" << endl;
}

WallClock::WallClock(string b, double p, int pr, double d)
    : MechanicalClock(b, p, pr), diameter(d) 
{
    cout << "Constructor WallClock (Param): " << brand << endl;
}

WallClock::~WallClock() 
{
    cout << "Destructor WallClock: " << brand << endl;
}

double WallClock::getDiameter() const 
{
    return diameter;
}
void WallClock::setDiameter(double d) 
{ 
    diameter = d; 
}

ostream& operator<<(ostream& os, const WallClock& wc)
{
    os << static_cast<const MechanicalClock&>(wc)
       << "|" << left << setw(14) << "Wall" << "|" << setw(15) << wc.diameter;
    return os;
}

istream& operator>>(istream& is, WallClock& wc)
{
    is >> static_cast<MechanicalClock&>(wc);
    wc.diameter = input_double(is, "Input diameter: ");
    return is;
}

void WallClock::printTableHeader() {
    MechanicalClock::printTableHeader();
    cout << left
        << setw(15) << "| type"
        << setw(16) << "| Display size"
        << "|" << endl;
    cout << string(101, '-') << endl;
}