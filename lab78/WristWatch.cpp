#include "WristWatch.h"
#include <iomanip>
#include "SafeFunc.h"
#include "Exc_Input.h"
#include "ErrorCode.h"
using namespace std;

WristWatch::WristWatch() : MechanicalClock(), strapMaterial("leather") 
{
    cout << "Constructor WristWatch (Default)" << endl;
}

WristWatch::WristWatch(string b, double p, int pr, string sm)
    : MechanicalClock(b, p, pr), strapMaterial(sm) 
{
    cout << "Constructor WristWatch (Param): " << brand << endl;
}

WristWatch::~WristWatch() 
{
    cout << "Destructor WristWatch: " << brand << endl;
}

string WristWatch::getStrapMaterial() const
{
    return strapMaterial; 
}
void WristWatch::setStrapMaterial(const string& sm) 
{ 
    strapMaterial = sm;
}

ostream& operator<<(ostream& os, const WristWatch& ww)
{
    if (&os == &cout)
        os << static_cast<const MechanicalClock&>(ww)
            << "|" << left << setw(14) << "Wrist" << "|" << setw(15) << ww.strapMaterial << "|";
    else
        os << static_cast<const MechanicalClock&>(ww) << " " << ww.strapMaterial;
    return os;
}

istream& operator>>(istream& is, WristWatch& ww)
{
    is >> static_cast<MechanicalClock&>(ww);

    string raw;
    if (&is == &cin)
        cout << "Input strap material: ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    SafeInput::validate_letters(raw);
    ww.strapMaterial = raw;

    return is;
}

void WristWatch::printTableHeader() {
    MechanicalClock::printTableHeader();
    cout << left
        << setw(15) << "| Type"
        << setw(16) << "| Strap Material"
        << "|" << endl;
    cout << string(102, '-') << endl;
}
