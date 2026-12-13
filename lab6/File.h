#pragma once
#include <fstream>
#include <string>

class File
{
protected:
	std::string name;
	std::fstream stream;

public:
	File();
	explicit File(const std::string& name);
	virtual ~File();

	void set_name(const std::string& name);
	std::string get_name() const;

	bool is_open() const;
	void close();

	// Открыть файл для чтения / для записи (режим задают наследники)
	virtual bool open_read() = 0;
	virtual bool open_write() = 0;
};
