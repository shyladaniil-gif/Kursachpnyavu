#include "File.h"

File::File() : name("untitled")
{
}

File::File(const std::string& name) : name(name)
{
}

File::~File()
{
	close();
}

void File::set_name(const std::string& name)
{
	this->name = name;
}

std::string File::get_name() const
{
	return name;
}

bool File::is_open() const
{
	return stream.is_open();
}

void File::close()
{
	if (stream.is_open())
		stream.close();
}
