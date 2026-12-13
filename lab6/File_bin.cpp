#include "File_bin.h"

File_bin::File_bin() : File()
{
}

File_bin::File_bin(const std::string& name) : File(name)
{
}

File_bin::~File_bin()
{
}

bool File_bin::open_read()
{
	close();
	stream.open(name, std::ios::in | std::ios::binary);
	return stream.is_open();
}

bool File_bin::open_write()
{
	close();
	stream.open(name, std::ios::out | std::ios::trunc | std::ios::binary);
	return stream.is_open();
}
