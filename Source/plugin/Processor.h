// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include "dsp/Engine.h"
#include <juce_audio_processors/juce_audio_processors.h>

// The plugin around eburklangair::air::Engine: parameters, saved state, and what the interface (Editor.h) needs to know.
class EburklangAirProcessor : public juce::AudioProcessor
{
public:
    EburklangAirProcessor();
    void prepareToPlay (double sampleRate, int) override;
    void releaseResources() override {}
    void reset() override { engine.reset(); }
    bool isBusesLayoutSupported (const BusesLayout&) const override;
    void processBlock (juce::AudioBuffer<float>&, juce::MidiBuffer&) override;
    using AudioProcessor::processBlock;
    juce::AudioProcessorParameter* getBypassParameter() const override { return parameters.getParameter ("bypass"); }

    juce::AudioProcessorEditor* createEditor() override;
    bool hasEditor() const override { return true; }
    const juce::String getName() const override { return JucePlugin_Name; }
    bool acceptsMidi() const override { return false; }
    bool producesMidi() const override { return false; }
    double getTailLengthSeconds() const override { return 0; }
    int getNumPrograms() override { return 1; }
    int getCurrentProgram() override { return 0; }
    void setCurrentProgram (int) override {}
    const juce::String getProgramName (int) override { return {}; }
    void changeProgramName (int, const juce::String&) override {}
    void getStateInformation (juce::MemoryBlock&) override;
    void setStateInformation (const void* data, int size) override { restoreState (data, size); }
    bool restoreState (const void*, int); // false, with everything left as it was, if this isn't a complete state of this plugin

    juce::AudioProcessorValueTreeState parameters;
    eburklangair::air::Engine::Controls controls() const noexcept;

    // For the interface, from any thread: the gains after the latest block, and how many blocks there have been. A read during a block may mix
    // two neighbouring blocks, which nobody can see.
    eburklangair::air::Engine::View shown() const noexcept;
    juce::uint32 blocks() const noexcept { return blockCount; }
    static constexpr int narrowest = 650, widest = 2000;
    std::atomic<int> editorWidth { 1000 }; // saved with the settings

private:
    void show (int channelCount) noexcept;
    eburklangair::air::Engine engine;
    std::array<std::array<std::atomic<float>, 4>, 2> seen {};
    std::atomic<int> seenModel { 0 };
    std::atomic<juce::uint32> blockCount { 0 };
    std::atomic<float> *mode, *model, *calibration, *amount, *output, *channels, *side, *autoGain, *difference, *bypass;
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (EburklangAirProcessor)
};
