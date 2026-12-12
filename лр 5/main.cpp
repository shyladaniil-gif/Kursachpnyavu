#include <iostream>
#include "WristWatch.h"
#include "WallClock.h"
#include "SmartWatch.h"

using namespace std;

int main()
{

    const int count = 1;
    SmartWatch watches[count];

    for (int i = 0; i < count; i++)
    {
        cin >> watches[i];
    }
    cout << endl;

    watches[0].printTableHeader();
    for (int i = 0; i < count; i++)
    {
        cout << watches[i] << endl;
    }
    cout << endl;

    return 0;
}