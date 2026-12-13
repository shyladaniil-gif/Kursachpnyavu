#pragma once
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
	File_txt();
	explicit File_txt(const std::string& name);
	~File_txt() override;

	bool open_read() override;
	bool open_write() override;

	template <class T>
	bool write(const T& object)
	{
		stream << object << '\n';
		return stream.good();
	}

	template <class T>
	bool read(T& object)
	{
		stream >> std::ws;
		if (stream.eof())
			return false; // конец файла - записей больше нет

		try
		{
			stream >> object;
		}
		catch (const Exc_input& error)
		{
			// ошибка разбора данных в файле
			throw Exc_file(FileFormat, error.getMsg().c_str(), name.c_str());
		}
		return true;
	}
};
