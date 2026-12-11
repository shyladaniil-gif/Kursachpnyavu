#include <iostream>
#include <windows.h>
#include "WristWatch.h"
#include "WallClock.h"
#include "SmartWatch.h"
//#include "BinaryTree.h"
#include "BinaryTree.tpp"

using namespace std;

static Clock choose_type(Clock& w)
{
	cout << "Choose type of clock\n";
	cout << "1 - SmartWatch\n";
	cout << "2 - WallClock\n";
	cout << "3 - WristWatch\n";
	int choice;
	cin >> choice;
	switch (choice)
	{
	case 1:
	{
		SmartWatch tmp;
		break;
	}
	case 2:
	{
		WallClock tmp;
		break;
	}
	case 3:
	{
		WristWatch tmp;
		break;
	}
	}
}

static void menu()
{
	int choice;

	BinaryTree* watches = choose_type();

	puts("========================");

	while (true)
	{
		cout << "1 - Add clock\n";
		cout << "2 - Remove clock\n";
		cout << "3 - Print tree\n";
		cout << "4 - Find clock\n";
		cout << "5 - Choose type of watch\n";
		cout << "0 - Exit" << endl;
		
		cin >> choice;

		switch (choice)
		{
		case 0:
			puts("========================");
			return;
		case 1:
		{
			WristWatch tmp;
			cin >> tmp;

			if (watches.add(tmp))
				std::cout << "Clock added\n";
			else
				std::cout << "Clock with this name already exists\n";

			puts("========================");
			break;
		}
		case 2:
		{
			WristWatch del;
			cin >> del;

			if (watches.remove(del))
				std::cout << "Clock removed\n";
			else
				std::cout << "Clock not found\n";

			puts("========================");
			break;
		}
		case 3:
		{
			watches.print();
			break;
		}
		case 4:
		{
			WristWatch key;
			cin >> key;

			const WristWatch* found = watches.find(key);
			if (found)
			{
				cout << "Clock found :" << endl;
				cout << *found << endl;
			}
			else
			{
				cout << "Clock not found" << endl;
			}

			break;
		}
		case 5:
		{
			choose_type();
		}
		}
	}
}

int main() 
{
	menu();
    return 0;
}