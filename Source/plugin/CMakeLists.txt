juce_add_plugin(LustreAir
    PRODUCT_NAME "Lustre Air"
    COMPANY_NAME "Holtackers"
    PLUGIN_MANUFACTURER_CODE Hltk
    PLUGIN_CODE Lair
    BUNDLE_ID com.holtackers.lustreair
    FORMATS VST3
    VST3_CATEGORIES Fx Dynamics
    COPY_PLUGIN_AFTER_BUILD FALSE)
clap_juce_extensions_plugin(TARGET LustreAir
    CLAP_ID "com.holtackers.lustreair"
    CLAP_FEATURES audio-effect compressor stereo mono
    CLAP_PROCESS_EVENTS_RESOLUTION_SAMPLES 16
    CLAP_USE_JUCE_PARAMETER_RANGES DISCRETE
    DO_COPY FALSE)
target_sources(LustreAir PRIVATE Processor.cpp Editor.cpp)
target_include_directories(LustreAir PUBLIC ..)
target_compile_definitions(LustreAir PUBLIC JUCE_WEB_BROWSER=0 JUCE_USE_CURL=0 JUCE_VST3_CAN_REPLACE_VST2=0)
target_link_libraries(LustreAir
    PRIVATE juce::juce_audio_utils
    PUBLIC juce::juce_recommended_config_flags juce::juce_recommended_warning_flags)

if (APPLE)
    foreach (format VST3 CLAP)
        string(TOLOWER ${format} ending)
        add_custom_command(TARGET LustreAir_${format} POST_BUILD
            COMMAND xcrun codesign --force --sign - "$<TARGET_BUNDLE_DIR:LustreAir_${format}>" VERBATIM)
        if (LUSTREAIR_INSTALL)
            set(installed "$ENV{HOME}/Library/Audio/Plug-Ins/${format}/Lustre Air.${ending}")
            add_custom_command(TARGET LustreAir_${format} POST_BUILD
                COMMAND ${CMAKE_COMMAND} -E rm -rf "${installed}"
                COMMAND ${CMAKE_COMMAND} -E copy_directory "$<TARGET_BUNDLE_DIR:LustreAir_${format}>" "${installed}" VERBATIM)
        endif()
    endforeach()
endif()
