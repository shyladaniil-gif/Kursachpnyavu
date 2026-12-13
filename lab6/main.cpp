#include "WristWatch.h"
#include "WallClock.h"
#include "SmartWatch.h"
//#include "BinaryTree.h"
#include "BinaryTree.tpp"
#include "File_txt.h"
#include "File_bin.h"
#include "SafeFunc.h"
#include "Exc_Input.h"
#include "Exc_container.h"
#include "Exc_file.h"
#include "ErrorCode.h"
#include <limits>

using namespace std;

// ---------- сохранение из шаблона (дерева) в файлы ----------

template <typename T>
static void save_to_text(const BinaryTree<T>& watches, const string& file_name)
{
	File_txt file(file_name);

	if (!file.open_write())
		throw Exc_file(FileOpen, "Cannot open text file for writing.", file_name.c_str());

	watches.for_each([&file, &file_name](const T& clock)
		{
			if (!file.write(clock))
				throw Exc_file(FileWrite, "Cannot write record.", file_name.c_str());
		});
	file.close();
	cout << "All info saved to text file " << file_name << endl;

	// для проверки считываем файл обратно (проверка учителя)
	BinaryTree<T> check;
	File_txt reader(file_name);
	if (!reader.open_read())
		throw Exc_file(FileOpen, "Cannot open text file for verification.", file_name.c_str());

	T clock;
	while (reader.read(clock))
		check.add(clock);
	reader.close();

	cout << "File read back for verification:" << endl;
	check.print();
}

template <typename T>
static void save_to_bin(const BinaryTree<T>& watches, const string& file_name)
{
	File_bin file(file_name);

	if (!file.open_write())
		throw Exc_file(FileOpen, "Cannot open binary file for writing.", file_name.c_str());

	watches.for_each([&file, &file_name](const T& clock)
		{
			if (!file.write(clock))
				throw Exc_file(FileWrite, "Cannot write record.", file_name.c_str());
		});
	file.close();
	cout << "All info saved to binary file " << file_name << endl;

	// для проверки считываем файл обратно (проверка учителя)
	BinaryTree<T> check;
	File_bin reader(file_name);
	if (!reader.open_read())
		throw Exc_file(FileOpen, "Cannot open binary file for verification.", file_name.c_str());

	T clock;
	while (reader.read(clock))
		check.add(clock);
	reader.close();

	cout << "File read back for verification:" << endl;
	check.print();
}

// ---------- считывание из файлов в шаблон (дерево) ----------

template <typename T>
static void load_from_text(BinaryTree<T>& watches, const string& file_name)
{
	File_txt file(file_name);

	if (!file.open_read())
		throw Exc_file(FileOpen, "Cannot open text file for reading.", file_name.c_str());

	T clock;
	while (file.read(clock))
		watches.add(clock);
	file.close();

	cout << "Info from text file " << file_name << " rewritten into the tree:" << endl;
	watches.print();
}

template <typename T>
static void load_from_bin(BinaryTree<T>& watches, const string& file_name)
{
	File_bin file(file_name);

	if (!file.open_read())
		throw Exc_file(FileOpen, "Cannot open binary file for reading.", file_name.c_str());

	T clock;
	while (file.read(clock))
		watches.add(clock);
	file.close();

	cout << "Info from binary file " << file_name << " rewritten into the tree:" << endl;
	watches.print();
}

// ---------- меню работы с деревом ----------

template <typename T>
static bool menu(const string& base_name)
{
	BinaryTree<T> watches;
	const string text_name = base_name + ".txt";
	const string bin_name = base_name + ".bin";

	puts("========================");

	// вначале спрашиваем, откуда вводить информацию
	cout << "Where to get info from?\n";
	cout << "1 - Input from keyboard\n";
	cout << "2 - Text file (" << text_name << ")\n";
	cout << "3 - Binary file (" << bin_name << ")\n";

	try
	{
		int source = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 3));
		if (source == 2)
			load_from_text(watches, text_name);
		else if (source == 3)
			load_from_bin(watches, bin_name);
	}
	catch (const MyException& error)
	{
		cout << error << endl;
		if (cin.eof())
		{
			puts("End of input");
			return false;
		}
		cout << "Starting with empty tree." << endl;
	}

	puts("========================");

	while (true)
	{
		try
		{
			cout << "1 - Add clock\n";
			cout << "2 - Remove clock\n";
			cout << "3 - Print tree\n";
			cout << "4 - Find clock\n";
			cout << "5 - Save to text file\n";
			cout << "6 - Save to binary file\n";
			cout << "7 - Choose type of watch\n";
			cout << "0 - Exit" << endl;

			int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 7));

			switch (choice)
			{
			case 0:
			{
				// при выходе тоже спрашиваем, куда сохранять
				cout << "Save before exit?\n";
				cout << "1 - Text file\n";
				cout << "2 - Binary file\n";
				cout << "3 - Both\n";
				cout << "0 - Don't save\n";
				int save_choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 3));

				if (save_choice == 1 || save_choice == 3)
					save_to_text(watches, text_name);
				if (save_choice == 2 || save_choice == 3)
					save_to_bin(watches, bin_name);

				puts("========================");
				return false;
			}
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
					cout << "Clock found : " << *found << endl;
				}
				else
				{
					cout << "Clock not found" << endl;
				}

				puts("========================");
				break;
			}
			case 5:
			{
				save_to_text(watches, text_name);
				puts("========================");
				break;
			}
			case 6:
			{
				save_to_bin(watches, bin_name);
				puts("========================");
				break;
			}
			case 7:
			{
				puts("========================");
				return true;
			}
			}
		}
		catch (const Exc_input& error)
		{
			// ошибка ввода с клавиатуры: печатаем и очищаем остаток строки
			cout << error << endl;
			if (cin.good())
				cin.ignore((numeric_limits<streamsize>::max)(), '\n');
			if (cin.eof())
			{
				puts("End of input");
				return false;
			}
		}
		catch (const MyException& error)
		{
			// файлы и дерево: печатаем и продолжаем работу
			cout << error << endl;
			if (cin.eof())
			{
				puts("End of input");
				return false;
			}
		}
	}
}

static void choose_type()
{
	while (true)
	{
		try
		{
			cout << "Choose type of clock\n";
			cout << "1 - SmartWatch\n";
			cout << "2 - WallClock\n";
			cout << "3 - WristWatch\n";
			cout << "0 - Exit program\n";

			int choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 3));

			bool again = true;
			switch (choice)
			{
			case 1:
				again = menu<SmartWatch>("smartwatch");
				break;
			case 2:
				again = menu<WallClock>("wallclock");
				break;
			case 3:
				again = menu<WristWatch>("wristwatch");
				break;
			case 0:
				return;
			}

			if (!again)
				return;
		}
		catch (const Exc_input& error)
		{
			cout << error << endl;
			if (cin.good())
				cin.ignore((numeric_limits<streamsize>::max)(), '\n');
			if (cin.eof())
				return;
		}
		catch (const MyException& error)
		{
			cout << error << endl;
			if (cin.eof())
				return;
		}
	}
}

int main()
{
	choose_type();
	return 0;
}
