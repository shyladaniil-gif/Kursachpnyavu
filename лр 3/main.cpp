#include <iostream>
#include <windows.h>
#include "WristWatch.h"
#include "WallClock.h"
#include "SmartWatch.h"

using namespace std;

int main() {

    const int count = 2;
    WristWatch watches[count];

    for (int i = 0; i < count; i++)
    {
        cin >> watches[i];
    }

    watches[0].printTableHeader();
    for (int i = 0; i < count; i++)
    {
        cout << watches[i] << endl;
    }

    cout << endl;

    watches[0].setBrand("rolex");
    watches[0].setPrice(120000);
    watches[0].setPowerReserve(300000);
    watches[0].setStrapMaterial("steel");

    watches[0].printTableHeader();
    for (int i = 0; i < count; i++)
    {
        cout << watches[i] << endl;
    }

    cout << endl;

    return 0;
}