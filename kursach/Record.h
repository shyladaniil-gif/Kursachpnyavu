#pragma once

#include <cstdint>

// Kursach. Fixed-size on-disk records of the binary file organization.
//
// The data file "taxi.dat" is: FileHeader + a sequence of RawRecord slots.
// Deleted slots are chained into a free list: header.freeHead -> slot.nextFree.
// The index file "taxi.idx" links sorted keys to record offsets in taxi.dat
// (IndexEntry.offset is the byte offset of the record inside taxi.dat).
// Both files are therefore linked in a defined way: the index points into the
// data file, and free slots inside the data file form a linked list.

struct RawRecord
{
    int32_t inUse;          // 1 = active record, 0 = free slot
    int64_t nextFree;       // offset of the next free slot, -1 = end of free list
    int32_t typeCode;       // 1 = SedanTaxi, 2 = MinivanTaxi, 3 = ElectricTaxi
    char stateNumber[16];   // key of the record
    char vin[24];
    char brand[32];
    char model[32];
    char color[24];
    int32_t year;
    double mileage;
    int32_t fuelType;
    double fuelConsumption;
    int32_t insDay;
    int32_t insMonth;
    int32_t insYear;
    int32_t status;
    double tariff;
    double extra1;          // trunk volume (l) | seats | battery capacity (kWh)
};

struct FileHeader
{
    char magic[8];          // "TAXIPARK"
    int32_t version;        // 1
    int32_t count;          // number of active records
    int64_t freeHead;       // offset of the first free slot, -1 = none
};

struct IndexHeader
{
    char magic[8];          // "TAXIIDX1"
    int32_t count;          // number of entries
};

struct IndexEntry
{
    char stateNumber[16];   // key
    int64_t offset;         // byte offset of the record in taxi.dat
};
