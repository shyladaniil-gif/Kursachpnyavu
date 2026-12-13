#include "MinivanTaxi.h"

using namespace std;

MinivanTaxi::MinivanTaxi() : seats(7)
{
    cout << "constructor MinivanTaxi" << endl;
}

MinivanTaxi::MinivanTaxi(const string& brand, const string& color, int year, double mileage,
    const string& model, int fuelType, double fuelConsumption,
    const string& stateNumber, const string& vin, const Date& insuranceEnd,
    int status, double tariff, int seats)
    : TaxiCar(brand, color, year, mileage, model, fuelType, fuelConsumption,
        stateNumber, vin, insuranceEnd, status, tariff),
    seats(seats)
{
    cout << "constructor MinivanTaxi (Custom)" << endl;
}

MinivanTaxi::~MinivanTaxi()
{
    cout << "destructor MinivanTaxi" << endl;
}

double MinivanTaxi::getExtra() const
{
    return static_cast<double>(seats);
}

void MinivanTaxi::setExtra(double value)
{
    seats = static_cast<int>(value);
}

const char* MinivanTaxi::extra_name() const
{
    return "seats";
}

const char* MinivanTaxi::type_name() const
{
    return "Minivan";
}

int32_t MinivanTaxi::type_code() const
{
    return TYPE_MINIVAN;
}

TaxiCar* MinivanTaxi::clone() const
{
    return new MinivanTaxi(*this);
}

void MinivanTaxi::input(istream& is)
{
    TaxiCar::input(is);
    seats = static_cast<int>(SafeInput::read_int(is, "input seats (2..9): ", 2, 9));
}

void MinivanTaxi::print_full(ostream& os) const
{
    TaxiCar::print_full(os);
    os << "seats:      " << seats << "\n";
}
