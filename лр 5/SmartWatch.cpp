#include "SmartWatch.h"
#include "SafeFunc.h"
#include <iomanip>
using namespace std;

SmartWatch::SmartWatch() : ElectronicClock(), hasGPS(false)
{
    cout << "Constructor SmartWatch (Default)" << endl;
}

SmartWatch::SmartWatch(string b, double p, string dt, bool gps)
    : ElectronicClock(b, p, dt), hasGPS(gps) 
{
    cout << "Constructor SmartWatch (Param): " << brand << endl;
}

SmartWatch::~SmartWatch() 
{
    cout << "Destructor SmartWatch: " << brand << endl;
}

bool SmartWatch::getHasGPS() const
{
    return hasGPS; 
}
void SmartWatch::setHasGPS(bool gps)
{
    hasGPS = gps;
}

ostream& operator<<(ostream& os, const SmartWatch& sw)
{
    os << static_cast<const ElectronicClock&>(sw)
        << "|" << left << setw(14) << "Smart" << "|" << setw(15) << (sw.hasGPS ? "Yes" : "No");
    return os;
}

istream& operator>>(istream& is, SmartWatch& sw)
{
    is >> static_cast<ElectronicClock&>(sw);
    cout << "Has GPS (yes/no): ";
    sw.hasGPS = input_bool(is);
    return is;
}

void SmartWatch::printTableHeader() {
    ElectronicClock::printTableHeader();
    cout << left
        << setw(15) << "| type"
        << setw(16) << "| GPS"
        << "|" << endl;
    cout << string(101, '-') << endl;
}