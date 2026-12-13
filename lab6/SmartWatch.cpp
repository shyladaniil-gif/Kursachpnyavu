#include "SmartWatch.h"
#include <iomanip>
#include "SafeFunc.h"
#include "Exc_Input.h"
#include "ErrorCode.h"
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
    if (&os == &cout)
        os << static_cast<const ElectronicClock&>(sw)
            << "|" << left << setw(14) << "Smart" << "|" << setw(15) << (sw.hasGPS ? "Yes" : "No") << "|";
    else
        os << static_cast<const ElectronicClock&>(sw) << " " << (sw.hasGPS ? 1 : 0);
    return os;
}

istream& operator>>(istream& is, SmartWatch& sw)
{
    is >> static_cast<ElectronicClock&>(sw);

    string raw;
    if (&is == &cin)
        cout << "Has GPS (1 - yes, 0 - no): ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    long value = SafeInput::parse_long(raw);
    if (value != 0 && value != 1)
        throw Exc_input(INPUT_ERR_NOT_BOOL, "Expected 1 (yes) or 0 (no).", raw.c_str());
    sw.hasGPS = (value != 0);

    return is;
}

void SmartWatch::printTableHeader() {
    ElectronicClock::printTableHeader();
    cout << left
        << setw(15) << "| type"
        << setw(16) << "| GPS"
        << "|" << endl;
    cout << string(102, '-') << endl;
}
