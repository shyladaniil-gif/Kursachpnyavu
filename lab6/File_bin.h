#pragma once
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
	File_bin();
	explicit File_bin(const std::string& name);
	~File_bin() override;

	bool open_read() override;
	bool open_write() override;

	template <class T>
	bool write(const T& object)
	{
		std::ostringstream buffer;
		buffer << object;
		std::string record = buffer.str();
		std::uint64_t size = record.size();

		stream.write(reinterpret_cast<const char*>(&size), sizeof(size));
		stream.write(record.data(), static_cast<std::streamsize>(record.size()));
		return stream.good();
	}

	template <class T>
	bool read(T& object)
	{
		std::uint64_t size = 0;
		stream.read(reinterpret_cast<char*>(&size), sizeof(size));
		if (!stream)
		{
			if (stream.gcount() == 0 && stream.eof())
				return false; // конец файла - записей больше нет
			throw Exc_file(FileFormat, "Broken record header.", name.c_str());
		}
		if (size == 0 || size > 1048576)
			throw Exc_file(FileFormat, "Invalid record size.", name.c_str());

		std::string record(size, '\0');
		stream.read(record.data(), static_cast<std::streamsize>(size));
		if (!stream)
			throw Exc_file(FileRead, "Unexpected end of file.", name.c_str());

		std::istringstream buffer(record);
		try
		{
			buffer >> object;
		}
		catch (const Exc_input& error)
		{
			// ошибка разбора данных записи
			throw Exc_file(FileFormat, error.getMsg().c_str(), name.c_str());
		}
		return true;
	}
};
