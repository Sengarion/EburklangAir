include(Catch)
# No JUCE here, so an include of it in Source/dsp fails.
add_executable(LustreAirDSPTests dsp/EncoderTests.cpp dsp/EngineTests.cpp dsp/OversamplerTests.cpp)
target_include_directories(LustreAirDSPTests PRIVATE ../Source)
target_link_libraries(LustreAirDSPTests PRIVATE Catch2::Catch2WithMain LustreAirWarnings)
catch_discover_tests(LustreAirDSPTests)

if (LUSTREAIR_BUILD_PLUGIN)
    add_executable(LustreAirPluginTests plugin/ProcessorTests.cpp plugin/EditorTests.cpp)
    target_link_libraries(LustreAirPluginTests PRIVATE LustreAir Catch2::Catch2WithMain)
    target_compile_definitions(LustreAirPluginTests PRIVATE $<TARGET_PROPERTY:LustreAir,COMPILE_DEFINITIONS>)
    target_include_directories(LustreAirPluginTests PRIVATE $<TARGET_PROPERTY:LustreAir,INCLUDE_DIRECTORIES>)
    catch_discover_tests(LustreAirPluginTests)
endif()
