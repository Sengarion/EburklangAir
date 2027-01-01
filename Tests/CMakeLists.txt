include(Catch)
# No JUCE here, so an include of it in Source/dsp fails.
add_executable(EburklangAirDSPTests dsp/EncoderTests.cpp dsp/EngineTests.cpp dsp/OversamplerTests.cpp
    dsp/VersionTests.cpp reference/Render008.cpp reference/Render009.cpp) # reference: released versions, to compare with
target_include_directories(EburklangAirDSPTests PRIVATE ../Source)
target_link_libraries(EburklangAirDSPTests PRIVATE Catch2::Catch2WithMain EburklangAirWarnings)
catch_discover_tests(EburklangAirDSPTests)

# The plugin's fitted numbers are those in tools/fit/params, and a broken file is refused.
find_package(Python3 3.8 COMPONENTS Interpreter)
if (Python3_FOUND)
    add_test(NAME "Fitted numbers" COMMAND Python3::Interpreter -B ${PROJECT_SOURCE_DIR}/tools/fit/test_parameters.py)
    foreach (option "" -O) # -O removes asserts; the safeguards have to hold without them
        add_test(NAME "Safeguards of the tests on unopened recordings${option}" COMMAND Python3::Interpreter -B ${option} ${PROJECT_SOURCE_DIR}/tools/validation/test_guards.py)
    endforeach()
elseif (DEFINED ENV{CI})
    message(FATAL_ERROR "Python is missing, so the fitted numbers can't be checked")
endif()

if (EBURKLANGAIR_BUILD_PLUGIN)
    add_executable(EburklangAirPluginTests plugin/ProcessorTests.cpp plugin/EditorTests.cpp)
    target_link_libraries(EburklangAirPluginTests PRIVATE EburklangAir Catch2::Catch2WithMain)
    target_compile_definitions(EburklangAirPluginTests PRIVATE $<TARGET_PROPERTY:EburklangAir,COMPILE_DEFINITIONS>)
    target_include_directories(EburklangAirPluginTests PRIVATE $<TARGET_PROPERTY:EburklangAir,INCLUDE_DIRECTORIES>)
    catch_discover_tests(EburklangAirPluginTests)

    # A CLAP host around the finished file, without JUCE
    add_executable(EburklangAirClapTests clap/HostTests.cpp)
    add_dependencies(EburklangAirClapTests EburklangAir_CLAP)
    target_include_directories(EburklangAirClapTests PRIVATE $<TARGET_PROPERTY:clap-core,INTERFACE_INCLUDE_DIRECTORIES>)
    target_link_libraries(EburklangAirClapTests PRIVATE Catch2::Catch2WithMain EburklangAirWarnings ${CMAKE_DL_LIBS})
    target_compile_definitions(EburklangAirClapTests PRIVATE EBURKLANGAIR_CLAP_BINARY="$<TARGET_FILE:EburklangAir_CLAP>"
        EBURKLANGAIR_CLAP="$<IF:$<PLATFORM_ID:Darwin>,$<TARGET_BUNDLE_DIR:EburklangAir_CLAP>,$<TARGET_FILE:EburklangAir_CLAP>>")
    catch_discover_tests(EburklangAirClapTests)
endif()
