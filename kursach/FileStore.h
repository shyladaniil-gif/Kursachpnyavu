#pragma once

#include "TaxiPark.h"
#include <string>

// Kursach. File storage of the taxi park. The information is kept in two
// binary files linked in a defined way:
//
//   taxi.dat - FileHeader + fixed-size RawRecord slots. Deleted slots are
//              chained into a free list (header.freeHead -> slot.nextFree),
//              so new records can reuse the freed space.
//   taxi.idx - IndexHeader + sorted IndexEntry array. Each entry links a
//              key (state number) to the byte offset of its record inside
//              taxi.dat - this is the index used for the direct search.
//
// A plain text file "taxi.txt" (one record per line, '|' separated) is
// also supported for loading and saving data.
class FileStore
{
public:
    static void save_binary(const TaxiPark& park,
        const std::string& dataPath = "taxi.dat",
        const std::string& indexPath = "taxi.idx");
    static void load_binary(TaxiPark& park,
        const std::string& dataPath = "taxi.dat",
        const std::string& indexPath = "taxi.idx");

    static void save_text(const TaxiPark& park, const std::string& path = "taxi.txt");
    static void load_text(TaxiPark& park, const std::string& path = "taxi.txt");

    static bool data_file_exists(const std::string& dataPath = "taxi.dat");
};
