#include "Exc_input.h"
#include "SafeFunc.h"

using namespace std;

int input_int(istream& is)
{
    while (true)
    {
        try
        {
            string tmp;
            getline(is >> ws, tmp);
            int len = tmp.length();
            if (tmp.empty())
                throw Exc_input("Line is empty");

            int num = 0;

            for (int i = 0; i < len; ++i)
            {
                if (tmp[i] >= '0' && tmp[i] <= '9')
                    num = num * 10 + (tmp[i] - '0');
                else
                    throw Exc_input("Only positive numbers are allowed");
            }
            return num;
        }
        catch (const Exc_input& err)
        {
            cout << err.what() << endl;
        }
    }
}

double input_double(istream& is)
{
    while (true)
    {
        try
        {
            string tmp;
            getline(is >> ws, tmp);
            int len = tmp.length();

            bool hasDot = false;
            bool hasDigit = false;

            for (size_t i = 0; i < len; ++i)
            {
                if (tmp[i] >= '0' && tmp[i] <= '9') {
                    hasDigit = true;
                }
                else if (tmp[i] == '.' && !hasDot) {
                    hasDot = true;
                }
                else {
                    throw Exc_input("Only positive floating-point numbers are allowed");
                }
            }

            if (!hasDigit) {
                throw Exc_input("Number must contain at least one digit");
            }

            return std::stod(tmp);
        }
        catch (const Exc_input& err)
        {
            cout << err.what() << endl;
        }
    }
}

std::string input_string(istream& is)
{
    while (true)
    {
        try
        {
            string tmp;
            getline(is >> ws, tmp);
            int len = tmp.length();

            for (size_t i = 0; i < len; ++i)
            {
                if (!(tmp[i] >= 'a' && tmp[i] <= 'z') && !(tmp[i] >= 'A' && tmp[i] <= 'Z') && tmp[i] != ' ' && tmp[i] != ',' && tmp[i] != '.')
                {
                    throw Exc_input("Only letters and delimiters ('.', ' ', ',') are allowed");
                }
            }
            return tmp;
        }
        catch (const Exc_input& err)
        {
            cout << err.what() << endl;
        }
    }
}

bool input_bool(istream& is)
{
    while (true)
    {
        try
        {
            string tmp;
            getline(is >> ws, tmp);

            for (size_t i = 0; i < tmp.length(); ++i)
            {
                tmp[i] = tolower(static_cast<unsigned char>(tmp[i]));
            }

            if (tmp == "1" || tmp == "true" || tmp == "yes" || tmp == "y")
            {
                return true;
            }
            if (tmp == "0" || tmp == "false" || tmp == "no" || tmp == "n")
            {
                return false;
            }

            throw Exc_input("Incorrect input. Enter 1/0, true/false, y/n, or yes/no");
        }
        catch (const Exc_input& err)
        {
            cout << err.what() << endl;
        }
    }
}