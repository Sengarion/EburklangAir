# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
cmake_minimum_required(VERSION 3.22)
set(CMAKE_OSX_DEPLOYMENT_TARGET "15.0" CACHE STRING "Minimum macOS version") # before project(), or the CLAP wrapper picks one
project(EburklangAir VERSION 0.0.9 LANGUAGES C CXX)
set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)
set(CMAKE_POSITION_INDEPENDENT_CODE ON)
if (NOT CMAKE_BUILD_TYPE)
    set(CMAKE_BUILD_TYPE Release)
endif()
option(EBURKLANGAIR_BUILD_PLUGIN "Build the VST3 and CLAP plugin" ON)
option(EBURKLANGAIR_INSTALL "Copy the plugins to ~/Library/Audio/Plug-Ins after building (macOS)" OFF)

add_library(EburklangAirWarnings INTERFACE)
target_compile_options(EburklangAirWarnings INTERFACE -Wall -Wextra -Wpedantic)

add_library(air SHARED tools/fit/capi.cpp) # the model, for the Python tools
set_target_properties(air PROPERTIES WINDOWS_EXPORT_ALL_SYMBOLS ON)
add_library(airengine SHARED tools/listening/engine.cpp) # the plugin's whole engine, for the listening tests
set_target_properties(airengine PROPERTIES WINDOWS_EXPORT_ALL_SYMBOLS ON)
target_include_directories(airengine PRIVATE Source)
target_link_libraries(airengine PRIVATE EburklangAirWarnings)
add_executable(EburklangAirBench tools/bench/bench.cpp) # how much of a processor core it takes
target_include_directories(EburklangAirBench PRIVATE Source)
target_link_libraries(air PRIVATE EburklangAirWarnings)
target_link_libraries(EburklangAirBench PRIVATE EburklangAirWarnings)

# To build without downloads: -DFETCHCONTENT_SOURCE_DIR_<NAME>=<a local copy>
include(FetchContent)
FetchContent_Declare(Catch2 GIT_REPOSITORY https://github.com/catchorg/Catch2.git GIT_TAG v3.16.1 GIT_SHALLOW TRUE)
FetchContent_MakeAvailable(Catch2)
if (EBURKLANGAIR_BUILD_PLUGIN)
    FetchContent_Declare(JUCE GIT_REPOSITORY https://github.com/juce-framework/JUCE.git GIT_TAG 9.0.5 GIT_SHALLOW TRUE)
    FetchContent_Declare(clap-juce-extensions GIT_REPOSITORY https://github.com/free-audio/clap-juce-extensions.git
        GIT_TAG 7adee3a1bd4684d4caa5601100e364abccff4b4d GIT_SUBMODULES_RECURSE TRUE)
    FetchContent_MakeAvailable(JUCE clap-juce-extensions)
    add_subdirectory(Source/plugin)
endif()
enable_testing()
add_subdirectory(Tests)
