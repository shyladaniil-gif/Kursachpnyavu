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
// A plain text file "taxi.txt" (one record per line, '|' separated, the
// first line is the table header with the field names) is also supported
// for loading and saving data.
//
// The minimal information about the trips is stored the same way in two
// linked formats: the binary "trips.dat" (TripHeader + fixed RawTrip
// records) and the text "trips.txt" (the table header + '|' separated
// lines).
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

    static void save_trips_binary(const TaxiPark& park, const std::string& path = "trips.dat");
    static void load_trips_binary(TaxiPark& park, const std::string& path = "trips.dat");
    static void save_trips_text(const TaxiPark& park, const std::string& path = "trips.txt");
    static void load_trips_text(TaxiPark& park, const std::string& path = "trips.txt");

    static bool data_file_exists(const std::string& dataPath = "taxi.dat");
    static bool trips_file_exists(const std::string& dataPath = "trips.dat");
};
