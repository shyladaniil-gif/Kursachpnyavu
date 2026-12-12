#include <iostream>
#include <windows.h>
#include "WristWatch.h"
#include "WallClock.h"
#include "SmartWatch.h"
//#include "BinaryTree.h"
#include "BinaryTree.tpp"

using namespace std;

template <typename T>
static bool menu()
{
	int choice;

	BinaryTree<T> watches;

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
			return false;
		case 1:
		{
			T clock;
			cin >> clock;

			if (watches.add(clock))
				std::cout << "Clock added\n";
			else
				std::cout << "Clock with this name already exists\n";

			puts("========================");
			break;
		}
		case 2:
		{
			T clock;
			cin >> clock;

			if (watches.remove(clock))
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
			T key;
			cin >> key;

			const T* found = watches.find(key);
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
			return true;
		}
		}
	}
}

static void choose_type()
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
		if (!menu<SmartWatch>())
			return;
		break;
	}
	case 2:
	{
		if (!menu<WallClock>())
			return;
		break;
	}
	case 3:
	{
		if (!menu<WristWatch>())
			return;
		break;
	}
	}
}

int main()
{
	choose_type();
	return 0;
}