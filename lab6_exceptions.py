#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Встроить обработку исключений из лр 5 в проект лр 6 (папка lab6/, CRLF)."""
import pathlib
import shutil

LAB6 = pathlib.Path('lab6')
GD = pathlib.Path('google_drive')


def crlf(text: str) -> bytes:
    return text.replace('\n', '\r\n').encode('utf-8')


def patch(path: pathlib.Path, old: str, new: str, what: str):
    data = path.read_bytes()
    o, n = crlf(old), crlf(new)
    cnt = data.count(o)
    assert cnt == 1, f'{path.name}: {what}: found {cnt} matches'
    path.write_bytes(data.replace(o, n))
    print(f'patched {path.name}: {what}')


def replace_span(path: pathlib.Path, start_marker: str, end_marker: str, new_text: str, what: str):
    data = path.read_bytes().decode('utf-8')
    i = data.find(start_marker)
    assert i != -1, f'{path.name}: start marker not found: {what}'
    j = data.find(end_marker, i)
    assert j != -1, f'{path.name}: end marker not found: {what}'
    out = data[:i] + new_text.replace('\n', '\r\n') + data[j:]
    path.write_bytes(out.encode('utf-8'))
    print(f'replaced span {path.name}: {what}')


# ---------- 1. копия классов исключений из лр 5 ----------
for name in ['ErrorCode.h', 'MyException.h', 'Exc_Input.h', 'Exc_container.h',
             'Exc_file.h', 'SafeFunc.h', 'SafeFunc.cpp']:
    shutil.copyfile(GD / name, LAB6 / name)
    print(f'copied {name}')

# ---------- 2. ErrorCode.h: код ошибки записи ----------
patch(LAB6 / 'ErrorCode.h',
      '    FileRead = 102,',
      '    FileRead = 102,\n    FileWrite = 103,',
      'FileWrite code')

# ---------- 3. File_txt.h / File_bin.h: исключения Exc_file ----------
file_txt_h = '''#pragma once
#include "File.h"
#include "Exc_Input.h"
#include "Exc_file.h"
#include "ErrorCode.h"

// Текстовый файл: любой объект сохраняется через operator<<
// и считывается через operator>> (пихать можно что угодно,
// у чего перегружены операторы ввода/вывода).
// Ошибки открытия/формата - исключения Exc_file (из лр 5).
class File_txt : public File
{
public:
\tFile_txt();
\texplicit File_txt(const std::string& name);
\t~File_txt() override;

\tbool open_read() override;
\tbool open_write() override;

\ttemplate <class T>
\tbool write(const T& object)
\t{
\t\tstream << object << '\\n';
\t\treturn stream.good();
\t}

\ttemplate <class T>
\tbool read(T& object)
\t{
\t\tstream >> std::ws;
\t\tif (stream.eof())
\t\t\treturn false; // конец файла - записей больше нет

\t\ttry
\t\t{
\t\t\tstream >> object;
\t\t}
\t\tcatch (const Exc_input& error)
\t\t{
\t\t\t// ошибка разбора данных в файле
\t\t\tthrow Exc_file(FileFormat, error.getMsg().c_str(), name.c_str());
\t\t}
\t\treturn true;
\t}
};
'''
(LAB6 / 'File_txt.h').write_bytes(crlf(file_txt_h))
print('rewrote File_txt.h')

file_bin_h = '''#pragma once
#include "File.h"
#include "Exc_Input.h"
#include "Exc_file.h"
#include "ErrorCode.h"
#include <cstdint>
#include <sstream>
#include <string>

// Бинарный файл: объект хранится как запись
// [8 байт - длина записи][данные объекта].
// Данные сериализуются через operator>>, поэтому пихать можно
// что угодно, у чего перегружены операторы ввода/вывода.
// Ошибки открытия/чтения/формата - исключения Exc_file (из лр 5).
class File_bin : public File
{
public:
\tFile_bin();
\texplicit File_bin(const std::string& name);
\t~File_bin() override;

\tbool open_read() override;
\tbool open_write() override;

\ttemplate <class T>
\tbool write(const T& object)
\t{
\t\tstd::ostringstream buffer;
\t\tbuffer << object;
\t\tstd::string record = buffer.str();
\t\tstd::uint64_t size = record.size();

\t\tstream.write(reinterpret_cast<const char*>(&size), sizeof(size));
\t\tstream.write(record.data(), static_cast<std::streamsize>(record.size()));
\t\treturn stream.good();
\t}

\ttemplate <class T>
\tbool read(T& object)
\t{
\t\tstd::uint64_t size = 0;
\t\tstream.read(reinterpret_cast<char*>(&size), sizeof(size));
\t\tif (!stream)
\t\t{
\t\t\tif (stream.gcount() == 0 && stream.eof())
\t\t\t\treturn false; // конец файла - записей больше нет
\t\t\tthrow Exc_file(FileFormat, "Broken record header.", name.c_str());
\t\t}
\t\tif (size == 0 || size > 1048576)
\t\t\tthrow Exc_file(FileFormat, "Invalid record size.", name.c_str());

\t\tstd::string record(size, '\\0');
\t\tstream.read(record.data(), static_cast<std::streamsize>(size));
\t\tif (!stream)
\t\t\tthrow Exc_file(FileRead, "Unexpected end of file.", name.c_str());

\t\tstd::istringstream buffer(record);
\t\ttry
\t\t{
\t\t\tbuffer >> object;
\t\t}
\t\tcatch (const Exc_input& error)
\t\t{
\t\t\t// ошибка разбора данных записи
\t\t\tthrow Exc_file(FileFormat, error.getMsg().c_str(), name.c_str());
\t\t}
\t\treturn true;
\t}
};
'''
(LAB6 / 'File_bin.h').write_bytes(crlf(file_bin_h))
print('rewrote File_bin.h')

# ---------- 4. операторы >> с валидацией и исключениями ----------
INC = ('#include "SafeFunc.h"\n'
       '#include "Exc_Input.h"\n'
       '#include "ErrorCode.h"\n')

clock_op = '''istream& operator>>(istream& is, Clock& c)
{
    string raw;

    if (&is == &cin)
        cout << "input brand: ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    SafeInput::validate_letters(raw);
    c.brand = raw;

    if (&is == &cin)
        cout << "input price: ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    double value = SafeInput::parse_double(raw);
    SafeInput::validate_range(value, 0.01, 1000000000.0, raw);
    c.price = value;

    return is;
}

'''

electronic_op = '''istream& operator>>(istream& is, ElectronicClock& ec)
{
    is >> static_cast<Clock&>(ec);

    string raw;
    if (&is == &cin)
        cout << "Input display type: ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    SafeInput::validate_letters(raw);
    ec.displayType = raw;

    return is;
}

'''

mechanical_op = '''istream& operator>>(istream& is, MechanicalClock& mc)
{
    is >> static_cast<Clock&>(mc);

    string raw;
    if (&is == &cin)
        cout << "Input power reserve (hours): ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    long hours = SafeInput::parse_long(raw);
    SafeInput::validate_range(hours, 1L, 100000L, raw);
    mc.powerReserve = static_cast<int>(hours);

    return is;
}

'''

smartwatch_op = '''istream& operator>>(istream& is, SmartWatch& sw)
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

'''

wallclock_op = '''istream& operator>>(istream& is, WallClock& wc)
{
    is >> static_cast<MechanicalClock&>(wc);

    string raw;
    if (&is == &cin)
        cout << "Input diameter: ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    double value = SafeInput::parse_double(raw);
    SafeInput::validate_range(value, 0.1, 10000.0, raw);
    wc.diameter = value;

    return is;
}

'''

wristwatch_op = '''istream& operator>>(istream& is, WristWatch& ww)
{
    is >> static_cast<MechanicalClock&>(ww);

    string raw;
    if (&is == &cin)
        cout << "Input strap material: ";
    if (!(is >> raw))
        throw Exc_input(INPUT_ERR_EOF, "Unexpected end of input.", "");
    SafeInput::validate_letters(raw);
    ww.strapMaterial = raw;

    return is;
}

'''

ops = [
    ('Clock.cpp', 'Clock.h', 'istream& operator>>(istream& is, Clock& c)',
     'void Clock::printTableHeader', clock_op),
    ('ElectronicClock.cpp', 'ElectronicClock.h', 'istream& operator>>(istream& is, ElectronicClock& ec)',
     'void ElectronicClock::printTableHeader', electronic_op),
    ('MechanicalClock.cpp', 'MechanicalClock.h', 'istream& operator>>(istream& is, MechanicalClock& mc)',
     'void MechanicalClock::printTableHeader', mechanical_op),
    ('SmartWatch.cpp', 'SmartWatch.h', 'istream& operator>>(istream& is, SmartWatch& sw)',
     'void SmartWatch::printTableHeader', smartwatch_op),
    ('WallClock.cpp', 'WallClock.h', 'istream& operator>>(istream& is, WallClock& wc)',
     'void WallClock::printTableHeader', wallclock_op),
    ('WristWatch.cpp', 'WristWatch.h', 'istream& operator>>(istream& is, WristWatch& ww)',
     'void WristWatch::printTableHeader', wristwatch_op),
]

for fname, header, start, end, new_body in ops:
    p = LAB6 / fname
    replace_span(p, start, end, new_body, 'operator>>')
    patch(p,
          f'#include "{header}"\n#include <iomanip>\n',
          f'#include "{header}"\n#include <iomanip>\n' + INC,
          'includes')

# ---------- 5. BinaryTree.tpp: Exc_container на пустом дереве ----------
patch(LAB6 / 'BinaryTree.tpp',
      '#pragma once\n#include "BinaryTree.h"\n',
      '#pragma once\n#include "BinaryTree.h"\n#include "Exc_container.h"\n#include "ErrorCode.h"\n',
      'includes')

patch(LAB6 / 'BinaryTree.tpp',
      'bool BinaryTree<T>::remove(const T& value)\n{\n\tbool removed = false;',
      'bool BinaryTree<T>::remove(const T& value)\n{\n'
      '\tif (!root)\n'
      '\t\tthrow Exc_container(ContainerEmpty, "Tree is empty.", 0);\n\n'
      '\tbool removed = false;',
      'remove throws on empty')

patch(LAB6 / 'BinaryTree.tpp',
      'const T* BinaryTree<T>::find(const T& value) const\n{\n\tconst Node* node = find_node(root, value);',
      'const T* BinaryTree<T>::find(const T& value) const\n{\n'
      '\tif (!root)\n'
      '\t\tthrow Exc_container(ContainerEmpty, "Tree is empty.", 0);\n\n'
      '\tconst Node* node = find_node(root, value);',
      'find throws on empty')

# ---------- 6. main.cpp: try/catch (MyException), SafeInput, Exc_file ----------
main_cpp = '''#include "WristWatch.h"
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
\tFile_txt file(file_name);

\tif (!file.open_write())
\t\tthrow Exc_file(FileOpen, "Cannot open text file for writing.", file_name.c_str());

\twatches.for_each([&file, &file_name](const T& clock)
\t\t{
\t\t\tif (!file.write(clock))
\t\t\t\tthrow Exc_file(FileWrite, "Cannot write record.", file_name.c_str());
\t\t});
\tfile.close();
\tcout << "All info saved to text file " << file_name << endl;

\t// для проверки считываем файл обратно (проверка учителя)
\tBinaryTree<T> check;
\tFile_txt reader(file_name);
\tif (!reader.open_read())
\t\tthrow Exc_file(FileOpen, "Cannot open text file for verification.", file_name.c_str());

\tT clock;
\twhile (reader.read(clock))
\t\tcheck.add(clock);
\treader.close();

\tcout << "File read back for verification:" << endl;
\tcheck.print();
}

template <typename T>
static void save_to_bin(const BinaryTree<T>& watches, const string& file_name)
{
\tFile_bin file(file_name);

\tif (!file.open_write())
\t\tthrow Exc_file(FileOpen, "Cannot open binary file for writing.", file_name.c_str());

\twatches.for_each([&file, &file_name](const T& clock)
\t\t{
\t\t\tif (!file.write(clock))
\t\t\t\tthrow Exc_file(FileWrite, "Cannot write record.", file_name.c_str());
\t\t});
\tfile.close();
\tcout << "All info saved to binary file " << file_name << endl;

\t// для проверки считываем файл обратно (проверка учителя)
\tBinaryTree<T> check;
\tFile_bin reader(file_name);
\tif (!reader.open_read())
\t\tthrow Exc_file(FileOpen, "Cannot open binary file for verification.", file_name.c_str());

\tT clock;
\twhile (reader.read(clock))
\t\tcheck.add(clock);
\treader.close();

\tcout << "File read back for verification:" << endl;
\tcheck.print();
}

// ---------- считывание из файлов в шаблон (дерево) ----------

template <typename T>
static void load_from_text(BinaryTree<T>& watches, const string& file_name)
{
\tFile_txt file(file_name);

\tif (!file.open_read())
\t\tthrow Exc_file(FileOpen, "Cannot open text file for reading.", file_name.c_str());

\tT clock;
\twhile (file.read(clock))
\t\twatches.add(clock);
\tfile.close();

\tcout << "Info from text file " << file_name << " rewritten into the tree:" << endl;
\twatches.print();
}

template <typename T>
static void load_from_bin(BinaryTree<T>& watches, const string& file_name)
{
\tFile_bin file(file_name);

\tif (!file.open_read())
\t\tthrow Exc_file(FileOpen, "Cannot open binary file for reading.", file_name.c_str());

\tT clock;
\twhile (file.read(clock))
\t\twatches.add(clock);
\tfile.close();

\tcout << "Info from binary file " << file_name << " rewritten into the tree:" << endl;
\twatches.print();
}

// ---------- меню работы с деревом ----------

template <typename T>
static bool menu(const string& base_name)
{
\tBinaryTree<T> watches;
\tconst string text_name = base_name + ".txt";
\tconst string bin_name = base_name + ".bin";

\tputs("========================");

\t// вначале спрашиваем, откуда вводить информацию
\tcout << "Where to get info from?\\n";
\tcout << "1 - Input from keyboard\\n";
\tcout << "2 - Text file (" << text_name << ")\\n";
\tcout << "3 - Binary file (" << bin_name << ")\\n";

\ttry
\t{
\t\tint source = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 1, 3));
\t\tif (source == 2)
\t\t\tload_from_text(watches, text_name);
\t\telse if (source == 3)
\t\t\tload_from_bin(watches, bin_name);
\t}
\tcatch (const MyException& error)
\t{
\t\tcout << error << endl;
\t\tif (cin.eof())
\t\t{
\t\t\tputs("End of input");
\t\t\treturn false;
\t\t}
\t\tcout << "Starting with empty tree." << endl;
\t}

\tputs("========================");

\twhile (true)
\t{
\t\ttry
\t\t{
\t\t\tcout << "1 - Add clock\\n";
\t\t\tcout << "2 - Remove clock\\n";
\t\t\tcout << "3 - Print tree\\n";
\t\t\tcout << "4 - Find clock\\n";
\t\t\tcout << "5 - Save to text file\\n";
\t\t\tcout << "6 - Save to binary file\\n";
\t\t\tcout << "7 - Choose type of watch\\n";
\t\t\tcout << "0 - Exit" << endl;

\t\t\tint choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 7));

\t\t\tswitch (choice)
\t\t\t{
\t\t\tcase 0:
\t\t\t{
\t\t\t\t// при выходе тоже спрашиваем, куда сохранять
\t\t\t\tcout << "Save before exit?\\n";
\t\t\t\tcout << "1 - Text file\\n";
\t\t\t\tcout << "2 - Binary file\\n";
\t\t\t\tcout << "3 - Both\\n";
\t\t\t\tcout << "0 - Don't save\\n";
\t\t\t\tint save_choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 3));

\t\t\t\tif (save_choice == 1 || save_choice == 3)
\t\t\t\t\tsave_to_text(watches, text_name);
\t\t\t\tif (save_choice == 2 || save_choice == 3)
\t\t\t\t\tsave_to_bin(watches, bin_name);

\t\t\t\tputs("========================");
\t\t\t\treturn false;
\t\t\t}
\t\t\tcase 1:
\t\t\t{
\t\t\t\tT clock;
\t\t\t\tcin >> clock;

\t\t\t\tif (watches.add(clock))
\t\t\t\t\tstd::cout << "Clock added\\n";
\t\t\t\telse
\t\t\t\t\tstd::cout << "Clock with this name already exists\\n";

\t\t\t\tputs("========================");
\t\t\t\tbreak;
\t\t\t}
\t\t\tcase 2:
\t\t\t{
\t\t\t\tT clock;
\t\t\t\tcin >> clock;

\t\t\t\tif (watches.remove(clock))
\t\t\t\t\tstd::cout << "Clock removed\\n";
\t\t\t\telse
\t\t\t\t\tstd::cout << "Clock not found\\n";

\t\t\t\tputs("========================");
\t\t\t\tbreak;
\t\t\t}
\t\t\tcase 3:
\t\t\t{
\t\t\t\twatches.print();
\t\t\t\tbreak;
\t\t\t}
\t\t\tcase 4:
\t\t\t{
\t\t\t\tT key;
\t\t\t\tcin >> key;

\t\t\t\tconst T* found = watches.find(key);
\t\t\t\tif (found)
\t\t\t\t{
\t\t\t\t\tcout << "Clock found : " << *found << endl;
\t\t\t\t}
\t\t\t\telse
\t\t\t\t{
\t\t\t\t\tcout << "Clock not found" << endl;
\t\t\t\t}

\t\t\t\tputs("========================");
\t\t\t\tbreak;
\t\t\t}
\t\t\tcase 5:
\t\t\t{
\t\t\t\tsave_to_text(watches, text_name);
\t\t\t\tputs("========================");
\t\t\t\tbreak;
\t\t\t}
\t\t\tcase 6:
\t\t\t{
\t\t\t\tsave_to_bin(watches, bin_name);
\t\t\t\tputs("========================");
\t\t\t\tbreak;
\t\t\t}
\t\t\tcase 7:
\t\t\t{
\t\t\t\tputs("========================");
\t\t\t\treturn true;
\t\t\t}
\t\t\t}
\t\t}
\t\tcatch (const Exc_input& error)
\t\t{
\t\t\t// ошибка ввода с клавиатуры: печатаем и очищаем остаток строки
\t\t\tcout << error << endl;
\t\t\tif (cin.good())
\t\t\t\tcin.ignore((numeric_limits<streamsize>::max)(), '\\n');
\t\t\tif (cin.eof())
\t\t\t{
\t\t\t\tputs("End of input");
\t\t\t\treturn false;
\t\t\t}
\t\t}
\t\tcatch (const MyException& error)
\t\t{
\t\t\t// файлы и дерево: печатаем и продолжаем работу
\t\t\tcout << error << endl;
\t\t\tif (cin.eof())
\t\t\t{
\t\t\t\tputs("End of input");
\t\t\t\treturn false;
\t\t\t}
\t\t}
\t}
}

static void choose_type()
{
\twhile (true)
\t{
\t\ttry
\t\t{
\t\t\tcout << "Choose type of clock\\n";
\t\t\tcout << "1 - SmartWatch\\n";
\t\t\tcout << "2 - WallClock\\n";
\t\t\tcout << "3 - WristWatch\\n";
\t\t\tcout << "0 - Exit program\\n";

\t\t\tint choice = static_cast<int>(SafeInput::read_int(cin, "Your choice: ", 0, 3));

\t\t\tbool again = true;
\t\t\tswitch (choice)
\t\t\t{
\t\t\tcase 1:
\t\t\t\tagain = menu<SmartWatch>("smartwatch");
\t\t\t\tbreak;
\t\t\tcase 2:
\t\t\t\tagain = menu<WallClock>("wallclock");
\t\t\t\tbreak;
\t\t\tcase 3:
\t\t\t\tagain = menu<WristWatch>("wristwatch");
\t\t\t\tbreak;
\t\t\tcase 0:
\t\t\t\treturn;
\t\t\t}

\t\t\tif (!again)
\t\t\t\treturn;
\t\t}
\t\tcatch (const Exc_input& error)
\t\t{
\t\t\tcout << error << endl;
\t\t\tif (cin.good())
\t\t\t\tcin.ignore((numeric_limits<streamsize>::max)(), '\\n');
\t\t\tif (cin.eof())
\t\t\t\treturn;
\t\t}
\t\tcatch (const MyException& error)
\t\t{
\t\t\tcout << error << endl;
\t\t\tif (cin.eof())
\t\t\t\treturn;
\t\t}
\t}
}

int main()
{
\tchoose_type();
\treturn 0;
}
'''
(LAB6 / 'main.cpp').write_bytes(crlf(main_cpp))
print('rewrote main.cpp')
print('ALL DONE')
