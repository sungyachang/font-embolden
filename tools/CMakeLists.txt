cmake_minimum_required(VERSION 3.16)
project(reader_check LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 20)
get_filename_component(R "${READER}" ABSOLUTE)
get_filename_component(S "${SDK}/libs/font" ABSOLUTE)
set(E ${R}/lib/EpdFont)
set(T ${R}/test)
file(GLOB raster ${E}/ttf/*.cpp ${R}/lib/OtShaper/*.cpp)
add_executable(reader_check reader.cpp ${raster}
  ${E}/ttf/third_party/freetype/ftgrays.c
  ${S}/FreeInkFont/src/Gpos.cpp ${S}/FreeInkFont/src/Gsub.cpp ${S}/FreeInkFont/src/KernTable.cpp
  ${E}/EpdFont.cpp ${E}/EpdFontFamily.cpp ${E}/GlyphFallback.cpp ${E}/ShapingFace.cpp
  ${R}/lib/MiniBidi/minibidi.c ${R}/lib/MiniBidi/BidiUtils.cpp
  ${R}/lib/Utf8/Utf8.cpp ${T}/zip_entry_reader/LoggingStub.cpp)
target_include_directories(reader_check PRIVATE
  ${T}/glyph_store ${T}/zip_entry_reader ${T}/shims ${R}/lib/hal ${E} ${E}/ttf
  ${S}/FreeInkOpenType/include ${R}/lib/Logging ${R}/lib/Memory ${R}/lib/Utf8
  ${R}/lib/MiniBidi ${R}/lib/OtShaper ${R}/lib/GfxRenderer)
