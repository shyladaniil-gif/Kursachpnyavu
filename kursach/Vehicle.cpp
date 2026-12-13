#include "Vehicle.h"
#include "Exc_Input.h"
#include "ErrorCode.h"

#include <algorithm>
#include <cctype>

using namespace std;

Vehicle::Vehicle() : brand("Unknown"), color("Unknown"), year(2000), mileage(0.0)
{
    cout << "constructor Vehicle (Default)" << endl;
}

Vehicle::Vehicle(const string& brand, const string& color, int year, double mileage)
    : brand(brand), color(color), year(year), mileage(mileage)
{
    cout << "constructor Vehicle (Custom)" << endl;
}

Vehicle::~Vehicle()
{
    cout << "destructor Vehicle" << endl;
}

string Vehicle::getBrand() const
{
    return brand;
}

void Vehicle::setBrand(const string& value)
{
    brand = value;
}

string Vehicle::getColor() const
{
    return color;
}

void Vehicle::setColor(const string& value)
{
    color = value;
}

int Vehicle::getYear() const
{
    return year;
}

void Vehicle::setYear(int value)
{
    year = value;
}

double Vehicle::getMileage() const
{
    return mileage;
}

void Vehicle::setMileage(double value)
{
    mileage = value;
}

const char* Vehicle::type_name() const
{
    return "Vehicle";
}

double Vehicle::cost_per_km() const
{
    return 0.0;
}

bool Vehicle::has_eco_discount() const
{
    return false;
}

void Vehicle::input(istream& is)
{
    brand = SafeInput::read_letters(is, "input brand: ");
    color = SafeInput::read_letters(is, "input color: ");
    year = static_cast<int>(SafeInput::read_int(is, "input year of release: ", 1950, 2026));
    mileage = SafeInput::read_real(is, "input mileage (km): ", 0.0, 10000000.0);
}

void Vehicle::print_full(ostream& os) const
{
    os << "brand:      " << brand << "\n";
    os << "color:      " << color << "\n";
    os << "year:       " << year << "\n";
    os << "mileage:    " << mileage << " km\n";
}

// ---------- helpers ----------

string read_code(istream& is, const string& prompt, const string& allowed, size_t max_len)
{
    while (true)
    {
        cout << prompt;
        string token;
        if (!(is >> token))
            throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");

        bool ok = !token.empty() && token.size() <= max_len;
        for (char symbol : token)
            if (allowed.find(symbol) == string::npos)
            {
                ok = false;
                break;
            }

        if (ok)
            return token;

        string message = "Only the following characters are allowed here: " + allowed + ".";
        if (token.size() > max_len)
            message = "Field is too long (max " + to_string(max_len) + " characters).";
        cout << Exc_input(INPUT_ERR_INVALID_LETTERS, message.c_str(), token.c_str()) << '\n';
    }
}

bool date_before(const Date& a, const Date& b)
{
    return date_serial(a) < date_serial(b);
}

long date_serial(const Date& date)
{
    // days since 01.01.1970 (civil calendar algorithm)
    long y = date.year;
    unsigned m = static_cast<unsigned>(date.month);
    unsigned d = static_cast<unsigned>(date.day);

    y -= m <= 2;
    const long era = (y >= 0 ? y : y - 399) / 400;
    const unsigned yoe = static_cast<unsigned>(y - era * 400);
    const unsigned doy = (153 * (m + (m > 2 ? -3 : 9)) + 2) / 5 + d - 1;
    const unsigned doe = yoe * 365 + yoe / 4 - yoe / 100 + doy;
    return era * 146097 + static_cast<long>(doe) - 719468;
}

Date serial_date(long serial)
{
    serial += 719468;
    const long era = (serial >= 0 ? serial : serial - 146096) / 146097;
    const unsigned doe = static_cast<unsigned>(serial - era * 146097);
    const unsigned yoe = (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365;
    const long y = static_cast<long>(yoe) + era * 400;
    const unsigned doy = doe - (365 * yoe + yoe / 4 - yoe / 100);
    const unsigned mp = (5 * doy + 2) / 153;
    const unsigned d = doy - (153 * mp + 2) / 5 + 1;
    const unsigned m = mp + (mp < 10 ? 3 : -9);

    Date date;
    date.day = static_cast<int>(d);
    date.month = static_cast<int>(m);
    date.year = static_cast<int>(y + (m <= 2));
    return date;
}
