// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#include "Processor.h"

static juce::AudioProcessorValueTreeState::ParameterLayout layout()
{
    using namespace juce;
    const auto id = [] (const char* name) { return ParameterID { name, 1 }; };
    const auto decibels = [] { return AudioParameterFloatAttributes().withLabel ("dB").withStringFromValueFunction ([] (float v, int) { return String (v, 1); }); };
    const auto percent = [] { return AudioParameterFloatAttributes().withLabel ("%").withStringFromValueFunction ([] (float v, int) { return String (v, 1); }); };
    AudioProcessorValueTreeState::ParameterLayout l;
    l.add (std::make_unique<AudioParameterChoice> (id ("mode"), "Mode", StringArray { "Full", "Air", "Air Smooth", "Presence", "Silk" }, 0),
           std::make_unique<AudioParameterChoice> (id ("model"), "Model", StringArray { "Vintage", "Modern" }, 0),
           std::make_unique<AudioParameterFloat> (id ("amount"), "Amount", NormalisableRange<float> (0, 100, 0.1f), 100.0f, percent()),
           std::make_unique<AudioParameterFloat> (id ("calibration"), "Calibration", NormalisableRange<float> (-24, 24, 0.1f), 0.0f, decibels()),
           std::make_unique<AudioParameterChoice> (id ("channels"), "Channels", StringArray { "Stereo", "Dual Mono", "Mono", "Mid/Side" }, 0),
           std::make_unique<AudioParameterFloat> (id ("side"), "Side Amount", NormalisableRange<float> (0, 100, 0.1f), 100.0f, percent()),
           std::make_unique<AudioParameterBool> (id ("autogain"), "Auto Gain", false),
           std::make_unique<AudioParameterFloat> (id ("output"), "Output", NormalisableRange<float> (-24, 24, 0.1f), 0.0f, decibels()),
           std::make_unique<AudioParameterBool> (id ("difference"), "Difference", false),
           std::make_unique<AudioParameterBool> (id ("bypass"), "Bypass", false));
    return l;
}

LustreAirProcessor::LustreAirProcessor()
    : AudioProcessor (BusesProperties().withInput ("Input", juce::AudioChannelSet::stereo()).withOutput ("Output", juce::AudioChannelSet::stereo())),
      parameters (*this, nullptr, "LustreAirState", layout()),
      mode (parameters.getRawParameterValue ("mode")), model (parameters.getRawParameterValue ("model")),
      calibration (parameters.getRawParameterValue ("calibration")), amount (parameters.getRawParameterValue ("amount")),
      output (parameters.getRawParameterValue ("output")), channels (parameters.getRawParameterValue ("channels")), side (parameters.getRawParameterValue ("side")), autoGain (parameters.getRawParameterValue ("autogain")), difference (parameters.getRawParameterValue ("difference")), bypass (parameters.getRawParameterValue ("bypass"))
{
}

lustre::air::Engine::Controls LustreAirProcessor::controls() const noexcept
{
    // 0 dB comes back from the host's 0-to-1 scale as a few millionths of a dB: make that exactly 1.
    const auto gain = [] (float decibels) { return std::abs (decibels) < 1e-4f ? 1.0 : std::pow (10.0, double (decibels) / 20); };
    using E = lustre::air::Engine; const auto choice = [] (const std::atomic<float>* p, int last) { return std::clamp (juce::roundToInt (p->load()), 0, last); };
    return { .mode = E::Mode (choice (mode, 4)), .channels = E::Channels (choice (channels, 3)), .model = model->load() > 0.5f ? 1 : 0, .amount = double (amount->load()) / 100, .side = double (side->load()) / 100,
             .calibration = gain (calibration->load()), .output = gain (output->load()), .autoGain = autoGain->load() > 0.5f, .difference = difference->load() > 0.5f, .bypass = bypass->load() > 0.5f };
}

void LustreAirProcessor::prepareToPlay (double sampleRate, int)
{
    engine.set (controls()); engine.prepare (sampleRate); setLatencySamples (engine.latency());
}

bool LustreAirProcessor::isBusesLayoutSupported (const BusesLayout& l) const
{
    const auto in = l.getMainInputChannelSet(); return in == l.getMainOutputChannelSet() && (in == juce::AudioChannelSet::mono() || in == juce::AudioChannelSet::stereo());
}

void LustreAirProcessor::processBlock (juce::AudioBuffer<float>& audio, juce::MidiBuffer&)
{
    const juce::ScopedNoDenormals noDenormals;
    const int count = std::min ({ audio.getNumChannels(), getTotalNumInputChannels(), 2 });
    engine.set (controls());
    if (count > 0) engine.process (audio.getArrayOfWritePointers(), count, audio.getNumSamples());
}

juce::AudioProcessorEditor* LustreAirProcessor::createEditor() { return new juce::GenericAudioProcessorEditor (*this); }

void LustreAirProcessor::getStateInformation (juce::MemoryBlock& data)
{
    if (const auto xml = parameters.copyState().createXml()) copyXmlToBinary (*xml, data);
}

void LustreAirProcessor::setStateInformation (const void* data, int size)
{
    if (const auto xml = getXmlFromBinary (data, size); xml != nullptr && xml->hasTagName (parameters.state.getType()))
    {
        parameters.replaceState (juce::ValueTree::fromXml (*xml));
        updateHostDisplay (ChangeDetails().withParameterInfoChanged (true)); // CLAP hosts read the new values only when told
    }
}

juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter() { return new LustreAirProcessor(); }
