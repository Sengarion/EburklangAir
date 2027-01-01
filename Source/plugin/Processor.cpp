// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#include "Editor.h"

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

EburklangAirProcessor::EburklangAirProcessor()
    : AudioProcessor (BusesProperties().withInput ("Input", juce::AudioChannelSet::stereo()).withOutput ("Output", juce::AudioChannelSet::stereo())),
      parameters (*this, nullptr, "EburklangAirState", layout()),
      mode (parameters.getRawParameterValue ("mode")), model (parameters.getRawParameterValue ("model")),
      calibration (parameters.getRawParameterValue ("calibration")), amount (parameters.getRawParameterValue ("amount")),
      output (parameters.getRawParameterValue ("output")), channels (parameters.getRawParameterValue ("channels")), side (parameters.getRawParameterValue ("side")), autoGain (parameters.getRawParameterValue ("autogain")), difference (parameters.getRawParameterValue ("difference")), bypass (parameters.getRawParameterValue ("bypass"))
{
    show (2);
}

eburklangair::air::Engine::Controls EburklangAirProcessor::controls() const noexcept
{
    // 0 dB comes back from the host's 0-to-1 scale as a few millionths of a dB: make that exactly 1.
    const auto gain = [] (float decibels) { return std::abs (decibels) < 1e-4f ? 1.0 : std::pow (10.0, double (decibels) / 20); };
    using E = eburklangair::air::Engine; const auto choice = [] (const std::atomic<float>* p, int last) { return std::clamp (juce::roundToInt (p->load()), 0, last); };
    return { .mode = E::Mode (choice (mode, 4)), .channels = E::Channels (choice (channels, 3)), .model = model->load() > 0.5f ? 1 : 0, .amount = double (amount->load()) / 100, .side = double (side->load()) / 100,
             .calibration = gain (calibration->load()), .output = gain (output->load()), .autoGain = autoGain->load() > 0.5f, .difference = difference->load() > 0.5f, .bypass = bypass->load() > 0.5f };
}

void EburklangAirProcessor::prepareToPlay (double sampleRate, int)
{
    engine.set (controls()); engine.prepare (sampleRate); setLatencySamples (engine.latency()); show (2);
}

bool EburklangAirProcessor::isBusesLayoutSupported (const BusesLayout& l) const
{
    const auto in = l.getMainInputChannelSet(); return in == l.getMainOutputChannelSet() && (in == juce::AudioChannelSet::mono() || in == juce::AudioChannelSet::stereo());
}

void EburklangAirProcessor::processBlock (juce::AudioBuffer<float>& audio, juce::MidiBuffer&)
{
    const juce::ScopedNoDenormals noDenormals;
    const int count = std::min ({ audio.getNumChannels(), getTotalNumInputChannels(), 2 });
    engine.set (controls());
    if (count > 0) { engine.process (audio.getArrayOfWritePointers(), count, audio.getNumSamples()); show (count); ++blockCount; }
}

void EburklangAirProcessor::show (int channelCount) noexcept
{
    const auto v = engine.view(); seenModel = v.model;
    for (size_t c = 0; c < 2; ++c) for (size_t b = 0; b < 4; ++b) seen[c][b].store (float (v.gains[channelCount == 2 ? c : 0][b]), std::memory_order_relaxed);
}

eburklangair::air::Engine::View EburklangAirProcessor::shown() const noexcept
{
    eburklangair::air::Engine::View v; v.model = seenModel;
    for (size_t c = 0; c < 2; ++c) for (size_t b = 0; b < 4; ++b) v.gains[c][b] = double (seen[c][b].load (std::memory_order_relaxed));
    return v;
}

juce::AudioProcessorEditor* EburklangAirProcessor::createEditor() { return new EburklangAirEditor (*this); }

void EburklangAirProcessor::getStateInformation (juce::MemoryBlock& data)
{
    if (const auto xml = parameters.copyState().createXml()) { xml->setAttribute ("editorWidth", editorWidth.load()); copyXmlToBinary (*xml, data); }
}

bool EburklangAirProcessor::restoreState (const void* data, int size)
{
    // JUCE keeps the text's length in the second word, and would read a shorter piece if the data ends early.
    constexpr int header = 8;
    if (data == nullptr || size <= header || juce::ByteOrder::littleEndianInt (static_cast<const char*> (data) + 4) > juce::uint32 (size - header)) return false;
    const auto xml = getXmlFromBinary (data, size);
    if (xml == nullptr || ! xml->hasTagName (parameters.state.getType())) return false;
    for (const auto* p : xml->getChildWithTagNameIterator ("PARAM")) if (! std::isfinite (p->getDoubleAttribute ("value"))) return false;

    editorWidth = std::clamp (xml->getIntAttribute ("editorWidth", editorWidth), narrowest, widest);
    parameters.replaceState (juce::ValueTree::fromXml (*xml));
    updateHostDisplay (ChangeDetails().withParameterInfoChanged (true)); // CLAP hosts read the new values only when told
    return true;
}

juce::AudioProcessor* JUCE_CALLTYPE createPluginFilter() { return new EburklangAirProcessor(); }
