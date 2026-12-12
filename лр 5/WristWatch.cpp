#include "WristWatch.h"
#include "SafeFunc.h"
#include <iomanip>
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
    os << static_cast<const MechanicalClock&>(ww)
        << "|" << left << setw(14) << "Wrist" << "|" << setw(15) << ww.strapMaterial;
    return os;
}

istream& operator>>(istream& is, WristWatch& ww) 
{
    is >> static_cast<MechanicalClock&>(ww);
    cout << "Input strap material: ";
    ww.strapMaterial = input_string(is);
    return is;
}

void WristWatch::printTableHeader() {
    MechanicalClock::printTableHeader();
    cout << left
        << setw(15) << "| Type"
        << setw(16) << "| Strap Material"
        << "|" << endl;
    cout << string(101, '-') << endl;
}