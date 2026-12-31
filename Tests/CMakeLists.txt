include(Catch)
# No JUCE here, so an include of it in Source/dsp fails.
add_executable(OrlumeAirDSPTests dsp/EncoderTests.cpp dsp/EngineTests.cpp dsp/OversamplerTests.cpp)
target_include_directories(OrlumeAirDSPTests PRIVATE ../Source)
target_link_libraries(OrlumeAirDSPTests PRIVATE Catch2::Catch2WithMain OrlumeAirWarnings)
catch_discover_tests(OrlumeAirDSPTests)

if (ORLUMEAIR_BUILD_PLUGIN)
    add_executable(OrlumeAirPluginTests plugin/ProcessorTests.cpp plugin/EditorTests.cpp)
    target_link_libraries(OrlumeAirPluginTests PRIVATE OrlumeAir Catch2::Catch2WithMain)
    target_compile_definitions(OrlumeAirPluginTests PRIVATE $<TARGET_PROPERTY:OrlumeAir,COMPILE_DEFINITIONS>)
    target_include_directories(OrlumeAirPluginTests PRIVATE $<TARGET_PROPERTY:OrlumeAir,INCLUDE_DIRECTORIES>)
    catch_discover_tests(OrlumeAirPluginTests)
endif()
