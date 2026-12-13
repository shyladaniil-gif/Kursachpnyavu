#pragma once

enum ErrorCode : int
{
    INPUT_ERR_INVALID_LETTERS = 1,
    INPUT_ERR_NOT_INTEGER = 2,
    INPUT_ERR_NOT_REAL = 3,
    INPUT_ERR_OUT_OF_RANGE = 4,
    INPUT_ERR_DATE_FORMAT = 5,
    INPUT_ERR_DATE_VALUE = 6,
    INPUT_ERR_EMPTY = 7,
    INPUT_ERR_EOF = 8,
    INPUT_ERR_NOT_BOOL = 9,


    FileOpen = 101,
    FileRead = 102,
    FileWrite = 103,
    FileFormat = 105,

    ContainerEmpty = 201,
    ContainerIndex = 202
};