#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Добавить классы исключений из лр 5 в «Лр 6.vcxproj» и перегенерировать filters (CRLF)."""
import pathlib

d = pathlib.Path('google_drive')

HEADERS = ['BinaryTree.h', 'Clock.h', 'ElectronicClock.h', 'ErrorCode.h',
           'Exc_Input.h', 'Exc_container.h', 'Exc_file.h', 'File.h',
           'File_bin.h', 'File_txt.h', 'MechanicalClock.h', 'MyException.h',
           'SafeFunc.h', 'SmartWatch.h', 'WallClock.h', 'WristWatch.h']
SOURCES = ['Clock.cpp', 'ElectronicClock.cpp', 'File.cpp', 'File_bin.cpp',
           'File_txt.cpp', 'main.cpp', 'MechanicalClock.cpp', 'SafeFunc.cpp',
           'SmartWatch.cpp', 'WallClock.cpp', 'WristWatch.cpp']


def crlf(text: str) -> bytes:
    return text.replace('\n', '\r\n').encode('utf-8')


# ---- vcxproj: заменить блоки ItemGroup со списками файлов ----
p = d / 'Лр 6.vcxproj'
data = p.read_bytes().decode('utf-8')

start = data.find('  <ItemGroup>\r\n    <ClInclude')
end = data.find('  <ItemGroup>\r\n    <None Include="BinaryTree.tpp" />\r\n  </ItemGroup>\r\n')
assert start != -1 and end != -1, 'ItemGroup blocks not found'
end += len('  <ItemGroup>\r\n    <None Include="BinaryTree.tpp" />\r\n  </ItemGroup>\r\n')

lines = ['  <ItemGroup>']
lines += [f'    <ClInclude Include="{h}" />' for h in HEADERS]
lines += ['  </ItemGroup>', '  <ItemGroup>']
lines += [f'    <ClCompile Include="{c}" />' for c in SOURCES]
lines += ['  </ItemGroup>', '  <ItemGroup>',
          '    <None Include="BinaryTree.tpp" />', '  </ItemGroup>']

data = data[:start] + '\r\n'.join(lines) + '\r\n' + data[end:]
p.write_bytes(data.encode('utf-8'))
print('vcxproj updated:', len(HEADERS), 'headers,', len(SOURCES), 'sources')

# ---- filters: полная перегенерация ----
def filter_entries(tag, names, filt):
    out = [f'  <ItemGroup>']
    for n in names:
        out.append(f'    <{tag} Include="{n}">')
        out.append(f'      <Filter>{filt}</Filter>')
        out.append(f'    </{tag}>')
    out.append('  </ItemGroup>')
    return '\n'.join(out)

filters = f'''<?xml version="1.0" encoding="utf-8"?>
<Project ToolsVersion="4.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <ItemGroup>
    <Filter Include="Исходные файлы">
      <UniqueIdentifier>{{4FC737F1-C7A5-4376-A066-2A32D752A2FF}}</UniqueIdentifier>
      <Extensions>cpp;c;cc;cxx</Extensions>
    </Filter>
    <Filter Include="Файлы заголовков">
      <UniqueIdentifier>{{93995380-89BD-4b04-88EB-625FBE52EBFB}}</UniqueIdentifier>
      <Extensions>h;hh;hpp;hxx</Extensions>
    </Filter>
  </ItemGroup>
{filter_entries('ClCompile', SOURCES, 'Исходные файлы')}
{filter_entries('ClInclude', HEADERS, 'Файлы заголовков')}
  <ItemGroup>
    <None Include="BinaryTree.tpp">
      <Filter>Исходные файлы</Filter>
    </None>
  </ItemGroup>
</Project>
'''
(d / 'Лр 6.vcxproj.filters').write_bytes(crlf(filters))
print('filters regenerated')
