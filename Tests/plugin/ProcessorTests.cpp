// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// What the sound should be is tested in Tests/dsp. This is about the shell: parameters, state, buses, delay, memory.
#include "plugin/Processor.h"
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <cstdlib>
#include <new>
#include <random>

static std::atomic<bool> counting { false };
static std::atomic<int> allocations { 0 };
void* operator new (std::size_t n) { if (counting) ++allocations; if (void* p = std::malloc (n ? n : 1)) return p; throw std::bad_alloc(); }
void* operator new[] (std::size_t n) { return operator new (n); }
void operator delete (void* p) noexcept { if (counting) ++allocations; std::free (p); }
void operator delete[] (void* p) noexcept { operator delete (p); }
void operator delete (void* p, std::size_t) noexcept { operator delete (p); }
void operator delete[] (void* p, std::size_t) noexcept { operator delete (p); }

namespace
{
using Audio = juce::AudioBuffer<float>;
Audio noise (int channels, int length)
{
    std::mt19937 random (1); std::normal_distribution<float> d (0, 0.03f); Audio a (channels, length);
    for (int c = 0; c < channels; ++c) for (int i = 0; i < length; ++i) a.setSample (c, i, d (random));
    return a;
}
void set (EburklangAirProcessor& p, const char* id, float value) { auto* q = p.parameters.getParameter (id); q->setValueNotifyingHost (q->convertTo0to1 (value)); }
void process (EburklangAirProcessor& p, Audio& a, int block)
{
    juce::MidiBuffer midi;
    for (int i = 0; i < a.getNumSamples(); i += block)
    {
        Audio part (a.getArrayOfWritePointers(), a.getNumChannels(), i, std::min (block, a.getNumSamples() - i)); p.processBlock (part, midi);
    }
}
void start (EburklangAirProcessor& p, int channels, double fs, int block)
{
    p.setPlayConfigDetails (channels, channels, fs, block); p.prepareToPlay (fs, block);
}
bool same (const Audio& a, const Audio& b)
{
    for (int c = 0; c < a.getNumChannels(); ++c) for (int i = 0; i < a.getNumSamples(); ++i) if (! juce::exactlyEqual (a.getSample (c, i), b.getSample (c, i))) return false;
    return true;
}
}

TEST_CASE ("Every control reaches the engine")
{
    eburklangair::air::Engine::Controls c; const char* id = GENERATE ("defaults", "mode 1", "mode 2", "mode 3", "mode 4", "model", "amount", "calibration", "output", "channels 1", "channels 2", "channels 3", "side", "autogain", "difference", "bypass");
    EburklangAirProcessor p; const juce::String name (id); CAPTURE (id);
    if (name.startsWith ("mode ")) { using M = eburklangair::air::Engine::Mode; const int n = name.getTrailingIntValue(); set (p, "mode", float (n)); c.mode = std::array { M::full, M::air, M::airSmooth, M::presence, M::silk }[size_t (n)]; }
    if (name == "model") { set (p, id, 1); c.model = 1; }
    if (name == "amount") { set (p, id, 50); c.amount = 0.5; }
    if (name == "calibration") { set (p, id, -24); c.calibration = std::pow (10.0, -24 / 20.0); }
    if (name == "output") { set (p, id, 24); c.output = std::pow (10.0, 24 / 20.0); }
    if (name.startsWith ("channels ")) { using C = eburklangair::air::Engine::Channels; const int n = name.getTrailingIntValue(); set (p, "channels", float (n)); c.channels = std::array { C::stereo, C::dualMono, C::mono, C::midSide }[size_t (n)]; }
    if (name == "side") { set (p, "channels", 3); set (p, id, 25); c.channels = eburklangair::air::Engine::Channels::midSide; c.side = 0.25; }
    if (name == "autogain") { set (p, id, 1); c.autoGain = true; }
    if (name == "difference") { set (p, id, 1); c.difference = true; }
    if (name == "bypass") { set (p, id, 1); c.bypass = true; }
    auto a = noise (2, 5000), b = a; start (p, 2, 48000, 128); process (p, a, 128);
    eburklangair::air::Engine e; e.set (c); e.prepare (48000); e.process (b.getArrayOfWritePointers(), 2, 5000);
    CHECK (same (a, b));
}

TEST_CASE ("The host gets the delay and the bypass switch")
{
    EburklangAirProcessor p; start (p, 2, 48000, 512); CHECK (p.getLatencySamples() == 72); start (p, 2, 96000, 512); CHECK (p.getLatencySamples() == 64);
    start (p, 2, 192000, 512); CHECK (p.getLatencySamples() == 0); CHECK (p.getBypassParameter() == p.parameters.getParameter ("bypass"));
}

TEST_CASE ("Mono and stereo only, with as many channels out as in")
{
    EburklangAirProcessor p; using Set = juce::AudioChannelSet; const auto ok = [&] (Set in, Set out) { juce::AudioProcessor::BusesLayout l; l.inputBuses.add (in); l.outputBuses.add (out); return p.checkBusesLayoutSupported (l); };
    CHECK (ok (Set::mono(), Set::mono())); CHECK (ok (Set::stereo(), Set::stereo())); CHECK_FALSE (ok (Set::mono(), Set::stereo())); CHECK_FALSE (ok (Set::create5point1(), Set::create5point1()));
    auto a = noise (1, 2000); start (p, 1, 48000, 64); process (p, a, 64); CHECK (a.getMagnitude (0, 2000) > 0.01f);
}

TEST_CASE ("The display gets the gains of the last block, in mono for both channels")
{
    const int channels = GENERATE (1, 2); EburklangAirProcessor p; set (p, "channels", 1); set (p, "model", 1); start (p, channels, 48000, 512);
    eburklangair::air::Engine e; e.set (p.controls()); e.prepare (48000);
    const auto close = [&] (const eburklangair::air::Engine::View& a, const eburklangair::air::Engine::View& b, size_t c, size_t d) { for (size_t k = 0; k < 4; ++k) CHECK (std::abs (a.gains[c][k] - b.gains[d][k]) < 1e-6); };
    close (p.shown(), eburklangair::air::Engine::quiet (1), 0, 0); // before any sound
    auto a = noise (channels, 9600); if (channels == 2) a.applyGain (1, 0, 9600, 8.0f);
    auto b = a; process (p, a, 512); e.process (b.getArrayOfWritePointers(), channels, 9600);
    CHECK (p.shown().model == 1); CHECK (p.blocks() == 19);
    close (p.shown(), e.view(), 0, 0); close (p.shown(), e.view(), 1, channels == 2 ? 1 : 0);
}

TEST_CASE ("Saved settings come back, and foreign data changes nothing")
{
    EburklangAirProcessor a, b; const std::pair<const char*, float> values[] { { "mode", 4 }, { "model", 1 }, { "amount", 37.5f }, { "calibration", 6 }, { "output", -3 }, { "channels", 3 }, { "side", 12.5f }, { "autogain", 1 }, { "difference", 1 }, { "bypass", 1 } };
    for (const auto& [id, v] : values) set (a, id, v);
    a.editorWidth = 1400; juce::MemoryBlock data; a.getStateInformation (data); b.setStateInformation (data.getData(), int (data.getSize()));
    const auto check = [&] { for (const auto& [id, v] : values) { CAPTURE (id); CHECK (std::abs (b.parameters.getRawParameterValue (id)->load() - v) < 1e-3f); } CHECK (b.editorWidth == 1400); };
    check(); const char junk[] = "not a saved state"; b.setStateInformation (junk, sizeof junk); b.setStateInformation (nullptr, 0); check();
}

TEST_CASE ("A state is taken whole or not at all")
{
    EburklangAirProcessor p; set (p, "amount", 40); p.editorWidth = 900; const auto kept = [&] { return std::abs (p.parameters.getRawParameterValue ("amount")->load() - 40) < 1e-3f && p.editorWidth == 900; };
    const auto load = [&] (const juce::String& text) { juce::MemoryBlock data; const auto xml = juce::parseXML (text); REQUIRE (xml != nullptr); juce::AudioProcessor::copyXmlToBinary (*xml, data); return p.restoreState (data.getData(), int (data.getSize())); };
    juce::MemoryBlock good; p.getStateInformation (good); for (int n = 0; n < int (good.getSize()) - 1; ++n) if (p.restoreState (good.getData(), n)) FAIL (n);
    CHECK_FALSE (load ("<SomethingElse><PARAM id='amount' value='10'/></SomethingElse>")); CHECK_FALSE (load ("<EburklangAirState editorWidth='700'><PARAM id='amount' value='nan'/></EburklangAirState>")); CHECK (kept());
    CHECK (load ("<EburklangAirState editorWidth='999999'><PARAM id='amount' value='1000'/></EburklangAirState>")); CHECK (p.editorWidth == 2000); CHECK (std::abs (p.parameters.getRawParameterValue ("amount")->load() - 100) < 1e-3f);
    CHECK (load ("<EburklangAirState editorWidth='-5'/>")); CHECK (p.editorWidth == 650);
}

TEST_CASE ("Processing asks for no memory, whatever the block size and while controls move")
{
    const int block = GENERATE (1, 63, 512, 5000); EburklangAirProcessor p; start (p, 2, 48000, 512); juce::MidiBuffer midi; auto a = noise (2, block);
    for (int i = 0; i < 40; ++i)
    {
        set (p, "mode", float (i / 3 % 5)); set (p, "model", float (i / 10 % 2)); set (p, "amount", float (i)); set (p, "calibration", float (i % 24)); set (p, "channels", float (i / 2 % 4)); set (p, "autogain", float (i / 9 % 2)); set (p, "difference", float (i / 5 % 2)); set (p, "bypass", float (i / 7 % 2));
        counting = true; p.processBlock (a, midi); counting = false;
    }
    CHECK (allocations == 0);
}
