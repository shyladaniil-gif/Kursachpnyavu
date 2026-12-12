#pragma once

// Общие коды из таблицы 2.19, применимые к работе с часами.
enum ErrorCode : int
{
    InvalidNumber = 1,
    NumberOutOfRange = 2,
    InvalidText = 4,
    InvalidArgument = 7,
    InputCancelled = 8,
    InputReadFailed = 9, // В ЛР отличаем сбой потока от отмены пользователем.

    FileOpen = 101,
    FileRead = 102,
    FileFormat = 105,

    ContainerEmpty = 201,
    ContainerIndex = 202
};
