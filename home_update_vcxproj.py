#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Update Лр 6.vcxproj item list and generate Лр 6.vcxproj.filters (CRLF)."""
import pathlib

d = pathlib.Path('google_drive')

# ---- vcxproj: replace the single File.h ItemGroup with full lists ----
p = d / 'Лр 6.vcxproj'
b = p.read_bytes()
old = '''  <ItemGroup>
    <ClInclude Include="File.h" />
  </ItemGroup>
'''.replace('\n', '\r\n').encode('utf-8')
new = '''  <ItemGroup>
    <ClInclude Include="BinaryTree.h" />
    <ClInclude Include="Clock.h" />
    <ClInclude Include="ElectronicClock.h" />
    <ClInclude Include="File.h" />
    <ClInclude Include="File_bin.h" />
    <ClInclude Include="File_txt.h" />
    <ClInclude Include="MechanicalClock.h" />
    <ClInclude Include="SmartWatch.h" />
    <ClInclude Include="WallClock.h" />
    <ClInclude Include="WristWatch.h" />
  </ItemGroup>
  <ItemGroup>
    <ClCompile Include="Clock.cpp" />
    <ClCompile Include="ElectronicClock.cpp" />
    <ClCompile Include="File.cpp" />
    <ClCompile Include="File_bin.cpp" />
    <ClCompile Include="File_txt.cpp" />
    <ClCompile Include="main.cpp" />
    <ClCompile Include="MechanicalClock.cpp" />
    <ClCompile Include="SmartWatch.cpp" />
    <ClCompile Include="WallClock.cpp" />
    <ClCompile Include="WristWatch.cpp" />
  </ItemGroup>
  <ItemGroup>
    <None Include="BinaryTree.tpp" />
  </ItemGroup>
'''.replace('\n', '\r\n').encode('utf-8')
assert b.count(old) == 1, f"ItemGroup not found: {b.count(old)}"
p.write_bytes(b.replace(old, new))
print('vcxproj updated')

# ---- filters ----
filters = '''<?xml version="1.0" encoding="utf-8"?>
<Project ToolsVersion="4.0" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <ItemGroup>
    <Filter Include="Исходные файлы">
      <UniqueIdentifier>{4FC737F1-C7A5-4376-A066-2A32D752A2FF}</UniqueIdentifier>
      <Extensions>cpp;c;cc;cxx</Extensions>
    </Filter>
    <Filter Include="Файлы заголовков">
      <UniqueIdentifier>{93995380-89BD-4b04-88EB-625FBE52EBFB}</UniqueIdentifier>
      <Extensions>h;hh;hpp;hxx</Extensions>
    </Filter>
  </ItemGroup>
  <ItemGroup>
    <ClCompile Include="Clock.cpp">
      <Filter>Исходные файлы</Filter>
    </ClCompile>
    <ClCompile Include="ElectronicClock.cpp">
      <Filter>Исходные файлы</Filter>
    </ClCompile>
    <ClCompile Include="File.cpp">
      <Filter>Исходные файлы</Filter>
    </ClCompile>
    <ClCompile Include="File_bin.cpp">
      <Filter>Исходные файлы</Filter>
    </ClCompile>
    <ClCompile Include="File_txt.cpp">
      <Filter>Исходные файлы</Filter>
    </ClCompile>
    <ClCompile Include="main.cpp">
      <Filter>Исходные файлы</Filter>
    </ClCompile>
    <ClCompile Include="MechanicalClock.cpp">
      <Filter>Исходные файлы</Filter>
    </ClCompile>
    <ClCompile Include="SmartWatch.cpp">
      <Filter>Исходные файлы</Filter>
    </ClCompile>
    <ClCompile Include="WallClock.cpp">
      <Filter>Исходные файлы</Filter>
    </ClCompile>
    <ClCompile Include="WristWatch.cpp">
      <Filter>Исходные файлы</Filter>
    </ClCompile>
  </ItemGroup>
  <ItemGroup>
    <ClInclude Include="BinaryTree.h">
      <Filter>Файлы заголовков</Filter>
    </ClInclude>
    <ClInclude Include="Clock.h">
      <Filter>Файлы заголовков</Filter>
    </ClInclude>
    <ClInclude Include="ElectronicClock.h">
      <Filter>Файлы заголовков</Filter>
    </ClInclude>
    <ClInclude Include="File.h">
      <Filter>Файлы заголовков</Filter>
    </ClInclude>
    <ClInclude Include="File_bin.h">
      <Filter>Файлы заголовков</Filter>
    </ClInclude>
    <ClInclude Include="File_txt.h">
      <Filter>Файлы заголовков</Filter>
    </ClInclude>
    <ClInclude Include="MechanicalClock.h">
      <Filter>Файлы заголовков</Filter>
    </ClInclude>
    <ClInclude Include="SmartWatch.h">
      <Filter>Файлы заголовков</Filter>
    </ClInclude>
    <ClInclude Include="WallClock.h">
      <Filter>Файлы заголовков</Filter>
    </ClInclude>
    <ClInclude Include="WristWatch.h">
      <Filter>Файлы заголовков</Filter>
    </ClInclude>
    <None Include="BinaryTree.tpp">
      <Filter>Файлы заголовков</Filter>
    </None>
  </ItemGroup>
</Project>'''
(d / 'Лр 6.vcxproj.filters').write_bytes(filters.replace('\n', '\r\n').encode('utf-8'))
print('filters written')
