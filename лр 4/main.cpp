#include <iostream>
#include <limits>
#include <string>

#include "WristWatch.h"
#include "WallClock.h"
#include "SmartWatch.h"
#include "BinaryTree.h"

using namespace std;

static int readChoice()
{
	int choice;
	if (cin >> choice)
		return choice;

	if (cin.eof())
		return 0;

	cin.clear();
	cin.ignore(numeric_limits<streamsize>::max(), '\n');
	return -1;
}

static string readBrand()
{
	string brand;
	cout << "Input brand: ";
	cin >> brand;
	return brand;
}

// Works with a tree of one concrete clock type.
// Returns false when the user wants to exit the program.
template <typename T>
static bool clockMenu()
{
	BinaryTree<T> watches;

	while (true)
	{
		cout << "\n1 - Add clock\n";
		cout << "2 - Remove clock\n";
		cout << "3 - Print tree\n";
		cout << "4 - Find clock\n";
		cout << "5 - Choose another clock type\n";
		cout << "0 - Exit\n";

		int choice = readChoice();

		switch (choice)
		{
		case 0:
			return false;
		case 1:
		{
			T clock;
			cin >> clock;

			if (watches.add(clock))
				cout << "Clock added\n";
			else
				cout << "Clock with this brand already exists\n";

			break;
		}
		case 2:
		{
			T key;
			key.setBrand(readBrand());

			if (watches.remove(key))
				cout << "Clock removed\n";
			else
				cout << "Clock not found\n";

			break;
		}
		case 3:
		{
			if (watches.is_empty())
			{
				cout << "Tree is empty\n";
				break;
			}

			T header;
			header.printTableHeader();
			watches.print();
			break;
		}
		case 4:
		{
			T key;
			key.setBrand(readBrand());

			const T* found = watches.find(key);
			if (found != nullptr)
			{
				cout << "Clock found:" << endl;
				cout << *found << endl;
			}
			else
			{
				cout << "Clock not found\n";
			}

			break;
		}
		case 5:
			return true;
		default:
			cout << "Wrong choice, try again\n";
			break;
		}
	}
}

int main()
{
	while (true)
	{
		cout << "\nChoose type of clock:\n";
		cout << "1 - SmartWatch\n";
		cout << "2 - WallClock\n";
		cout << "3 - WristWatch\n";
		cout << "0 - Exit\n";

		int choice = readChoice();

		switch (choice)
		{
		case 0:
			return 0;
		case 1:
			if (!clockMenu<SmartWatch>())
				return 0;
			break;
		case 2:
			if (!clockMenu<WallClock>())
				return 0;
			break;
		case 3:
			if (!clockMenu<WristWatch>())
				return 0;
			break;
		default:
			cout << "Wrong choice, try again\n";
			break;
		}
	}
}
