#include "WallClock.h"
#include <iomanip>
#include "SafeFunc.h"
#include "Exc_Input.h"
#include "ErrorCode.h"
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
    if (&os == &cout)
        os << static_cast<const MechanicalClock&>(wc)
           << "|" << left << setw(14) << "Wall" << "|" << setw(15) << wc.diameter << "|";
    else
        os << static_cast<const MechanicalClock&>(wc) << " " << wc.diameter;
    return os;
}

istream& operator>>(istream& is, WallClock& wc)
{
    is >> static_cast<MechanicalClock&>(wc);

    string raw;
    if (&is == &cin)
        cout << "Input diameter: ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    double value = SafeInput::parse_double(raw);
    SafeInput::validate_range(value, 0.1, 10000.0, raw);
    wc.diameter = value;

    return is;
}

void WallClock::printTableHeader() {
    MechanicalClock::printTableHeader();
    cout << left
        << setw(15) << "| type"
        << setw(16) << "| Diameter"
        << "|" << endl;
    cout << string(102, '-') << endl;
}
