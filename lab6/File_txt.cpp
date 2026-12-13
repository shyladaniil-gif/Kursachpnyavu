#include "File_txt.h"

File_txt::File_txt() : File()
{
}

File_txt::File_txt(const std::string& name) : File(name)
{
}

File_txt::~File_txt()
{
}

bool File_txt::open_read()
{
	close();
	stream.open(name, std::ios::in);
	return stream.is_open();
}

bool File_txt::open_write()
{
	close();
	stream.open(name, std::ios::out | std::ios::trunc);
	return stream.is_open();
}
