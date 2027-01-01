# Permanent since the rename of 2026-12-31, before any release: hosts find the plugin by these codes and IDs.
# The plugin code must differ from the other Eburklang plugins' (Lopt, Lstx, LtxD, Llev).
juce_add_plugin(EburklangAir
    PRODUCT_NAME "Eburklang Air"
    COMPANY_NAME "Holtackers Audio"
    PLUGIN_MANUFACTURER_CODE Hlta
    PLUGIN_CODE Eair
    BUNDLE_ID ch.holtackers.eburklangair
    FORMATS VST3
    VST3_CATEGORIES Fx Dynamics
    COPY_PLUGIN_AFTER_BUILD FALSE)
include(${PROJECT_SOURCE_DIR}/cmake/EburklangClapState.cmake) # before the next command, which takes the wrapper's files
# Changes are heard at their own sample. With 16 the wrapper rounds the distance to the next change up, and applies that change at the block's start.
clap_juce_extensions_plugin(TARGET EburklangAir
    CLAP_ID "ch.holtackers.eburklangair"
    CLAP_FEATURES audio-effect compressor stereo mono
    CLAP_PROCESS_EVENTS_RESOLUTION_SAMPLES 1
    CLAP_USE_JUCE_PARAMETER_RANGES DISCRETE
    DO_COPY FALSE)
juce_add_binary_data(EburklangAirLettering HEADER_NAME Lettering.h NAMESPACE Lettering SOURCES font/Barlow-SemiBold.ttf)
set_target_properties(EburklangAirLettering PROPERTIES POSITION_INDEPENDENT_CODE ON)
target_sources(EburklangAir PRIVATE Processor.cpp Editor.cpp)
target_include_directories(EburklangAir PUBLIC ..)
target_compile_definitions(EburklangAir PUBLIC JUCE_WEB_BROWSER=0 JUCE_USE_CURL=0 JUCE_VST3_CAN_REPLACE_VST2=0)
target_link_libraries(EburklangAir
    PRIVATE juce::juce_audio_utils EburklangAirLettering
    PUBLIC juce::juce_recommended_config_flags juce::juce_recommended_warning_flags)

if (APPLE)
    foreach (format VST3 CLAP)
        string(TOLOWER ${format} ending)
        add_custom_command(TARGET EburklangAir_${format} POST_BUILD
            COMMAND xcrun codesign --force --sign - "$<TARGET_BUNDLE_DIR:EburklangAir_${format}>" VERBATIM)
        if (EBURKLANGAIR_INSTALL)
            set(installed "$ENV{HOME}/Library/Audio/Plug-Ins/${format}/Eburklang Air.${ending}")
            add_custom_command(TARGET EburklangAir_${format} POST_BUILD
                COMMAND ${CMAKE_COMMAND} -E rm -rf "${installed}"
                COMMAND ${CMAKE_COMMAND} -E copy_directory "$<TARGET_BUNDLE_DIR:EburklangAir_${format}>" "${installed}" VERBATIM)
        endif()
    endforeach()
endif()
