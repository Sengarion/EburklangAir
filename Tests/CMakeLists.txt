include(Catch)
# No JUCE here, so an include of it in Source/dsp fails.
add_executable(EburklangAirDSPTests dsp/EncoderTests.cpp dsp/EngineTests.cpp dsp/OversamplerTests.cpp)
target_include_directories(EburklangAirDSPTests PRIVATE ../Source)
target_link_libraries(EburklangAirDSPTests PRIVATE Catch2::Catch2WithMain EburklangAirWarnings)
catch_discover_tests(EburklangAirDSPTests)

if (EBURKLANGAIR_BUILD_PLUGIN)
    add_executable(EburklangAirPluginTests plugin/ProcessorTests.cpp plugin/EditorTests.cpp)
    target_link_libraries(EburklangAirPluginTests PRIVATE EburklangAir Catch2::Catch2WithMain)
    target_compile_definitions(EburklangAirPluginTests PRIVATE $<TARGET_PROPERTY:EburklangAir,COMPILE_DEFINITIONS>)
    target_include_directories(EburklangAirPluginTests PRIVATE $<TARGET_PROPERTY:EburklangAir,INCLUDE_DIRECTORIES>)
    catch_discover_tests(EburklangAirPluginTests)
endif()
