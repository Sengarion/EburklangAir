// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// The interface: every control reaches its parameter and shows it, and the curve is the engine's.
#include "plugin/Editor.h"
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <cstdlib>

namespace
{
struct Open
{
    juce::ScopedJuceInitialiser_GUI gui; EburklangAirProcessor p; std::unique_ptr<EburklangAirEditor> e;
    Open() { p.setPlayConfigDetails (2, 2, 48000, 512); p.prepareToPlay (48000, 512); e.reset (dynamic_cast<EburklangAirEditor*> (p.createEditor())); REQUIRE (e != nullptr); }
    template <typename T = juce::Component> T& find (const juce::String& id)
    {
        juce::Component* found = nullptr; const std::function<void (juce::Component&)> look = [&] (juce::Component& c) { if (c.getComponentID() == id) found = &c; for (auto* k : c.getChildren()) look (*k); };
        look (*e); auto* t = dynamic_cast<T*> (found); INFO (id.toStdString()); REQUIRE (t != nullptr); return *t;
    }
    float value (const char* id) { return p.parameters.getRawParameterValue (id)->load(); }
    void set (const char* id, float v) { auto* q = p.parameters.getParameter (id); q->setValueNotifyingHost (q->convertTo0to1 (v)); }
    void mouse (juce::Component& c, float y, void (juce::Component::*what) (const juce::MouseEvent&), int mods = juce::ModifierKeys::leftButtonModifier)
    {
        const juce::Point<float> from (float (c.getWidth()) / 2, 100), at (from.x, y); const auto t = juce::Time::getCurrentTime();
        (c.*what) (juce::MouseEvent (juce::Desktop::getInstance().getMainMouseSource(), at, mods, 1, 0, 0, 0, 0, &c, &c, t, from, t, 1, true));
    }
    void drag (juce::Component& c, float up, int mods = juce::ModifierKeys::leftButtonModifier) { mouse (c, 100, &juce::Component::mouseDown, mods); for (int i = 1; i <= 10; ++i) mouse (c, 100 - up * float (i) / 10, &juce::Component::mouseDrag, mods); mouse (c, 100 - up, &juce::Component::mouseUp, mods); }
    void play (float peak, int length = 24000) // 9 kHz
    {
        juce::AudioBuffer<float> a (2, 512); juce::MidiBuffer m; int n = 0;
        for (; n < length;) { for (int i = 0; i < 512; ++i, ++n) for (int c = 0; c < 2; ++c) a.setSample (c, i, peak * std::sin (juce::MathConstants<float>::twoPi * 9000.0f / 48000.0f * float (n % 48000))); p.processBlock (a, m); e->window().tick (512.0 / 48000); }
    }
};
struct Gestures : juce::AudioProcessorListener
{
    int began = 0, ended = 0, changes = 0;
    void clear() { began = ended = changes = 0; }
    void audioProcessorParameterChanged (juce::AudioProcessor*, int, float) override { ++changes; }
    void audioProcessorChanged (juce::AudioProcessor*, const ChangeDetails&) override {}
    void audioProcessorParameterChangeGestureBegin (juce::AudioProcessor*, int) override { ++began; }
    void audioProcessorParameterChangeGestureEnd (juce::AudioProcessor*, int) override { ++ended; }
};
}

TEST_CASE ("Every switch sets its parameter in one step, and shows what the host sets")
{
    Open o; Gestures g; o.p.addListener (&g);
    const auto press = [&] (const char* key, const char* id, float expected, bool lit) { INFO (key); g.clear(); auto& b = o.find<juce::Button> (key); b.onClick(); CHECK (juce::approximatelyEqual (o.value (id), expected)); CHECK (b.getToggleState() == lit); CHECK (g.began == 1); CHECK (g.ended == 1); CHECK (g.changes == 1); };
    press ("mode 3", "mode", 3, true); press ("mode 1", "mode", 1, true); CHECK_FALSE (o.find<juce::Button> ("mode 3").getToggleState());
    press ("channels 3", "channels", 3, true); press ("channels", "channels", 0, false); press ("channels", "channels", 1, false); CHECK (o.find<juce::Button> ("channels 1").getToggleState());
    press ("difference", "difference", 1, true); press ("difference", "difference", 0, false); press ("autogain", "autogain", 1, true);
    press ("model", "model", 1, false); // points down when set
    CHECK_FALSE (o.find<juce::Button> ("bypass").getToggleState()); press ("bypass", "bypass", 1, true); CHECK (o.find<juce::Button> ("bypass").getTitle() == "Bypass: on"); press ("bypass", "bypass", 0, false);
    g.clear(); o.find<juce::Button> ("mode 1").onClick(); CHECK (g.changes == 0); // already there
    o.set ("mode", 4); CHECK (o.find<juce::Button> ("mode 4").getToggleState()); o.set ("model", 0); CHECK (o.find<juce::Button> ("model").getTitle() == "Model: Vintage");
    o.p.removeListener (&g);
}

TEST_CASE ("Knobs and the window follow the mouse and the keys")
{
    Open o; Gestures g; const char* id = GENERATE ("amount", "side", "calibration", "output", "curve"); INFO (id); auto& k = o.find<eburklangair::air::panel::Dial> (id); const char* q = juce::String (id) == "curve" ? "amount" : id;
    const float range = float (k.getMaximum() - k.getMinimum()), first = float (k.getMinimum()) + range / 2; o.set (q, first); CHECK (std::abs (k.getValue() - double (first)) < 0.051);
    o.p.addListener (&g); o.drag (k, 40); CHECK (std::abs (o.value (q) - (first + range / 5)) < 0.11f); CHECK (g.began == 1); CHECK (g.ended == 1);
    o.drag (k, -40, juce::ModifierKeys::leftButtonModifier | juce::ModifierKeys::shiftModifier); CHECK (std::abs (o.value (q) - (first + range / 5 - range / 25)) < 0.11f);
    const float before = o.value (q); o.drag (k, 40, juce::ModifierKeys::rightButtonModifier); CHECK (juce::approximatelyEqual (o.value (q), before)); CHECK (g.began == 2);
    k.keyPressed (juce::KeyPress (juce::KeyPress::upKey)); CHECK (std::abs (o.value (q) - before - 1) < 0.051f); CHECK (g.began == 3); CHECK (g.ended == 3);
    o.drag (k, 1000); CHECK (std::abs (o.value (q) - float (k.getMaximum())) < 1e-3f); o.drag (k, -1000); CHECK (std::abs (o.value (q) - float (k.getMinimum())) < 1e-3f);
    o.mouse (k, 100, &juce::Component::mouseDoubleClick); CHECK (std::abs (o.value (q) - (range > 60 ? 100.0f : 0.0f)) < 1e-3f);
    CHECK_FALSE (k.keyPressed (juce::KeyPress (juce::KeyPress::spaceKey))); // the host's
    o.p.removeListener (&g);
}

TEST_CASE ("The curve is the engine's, rests without sound, and is flat in bypass")
{
    Open o; o.set ("mode", float (GENERATE (0, 1, 2))); auto& w = o.e->window(); const auto mean = [] (const auto& a) { float s = 0; for (float v : a) s += v; return s / float (a.size()); };
    w.tick (1); CHECK (std::abs (mean (w.curves().main) - mean (w.curves().quiet)) < 0.05f);
    o.play (0.25f); const auto c = o.p.controls(); CHECK (std::abs (w.curves().at12k - float (eburklangair::air::Engine::lift (c, o.p.shown(), 12000))) < 0.1f); CHECK (w.curves().at12k < w.curves().quiet[111] - 3);
    for (int i = 0; i < 60; ++i) w.tick (1 / 60.0);
    CHECK (std::abs (w.curves().at12k - float (eburklangair::air::Engine::quietLift (c, 12000))) < 0.1f); CHECK (std::abs (w.readout().getFloatValue() - w.curves().at12k) < 0.11f); // the host has stopped
    o.set ("bypass", 1); w.tick (1 / 60.0); CHECK (w.curves().bypassed); CHECK (w.readout() == "Bypassed"); CHECK (std::abs (mean (w.curves().main)) < 1e-6f);
    o.set ("bypass", 0); o.set ("channels", 3); w.tick (1 / 60.0); CHECK (w.curves().sidesToo); o.set ("side", 0); w.tick (1 / 60.0); CHECK (std::abs (mean (w.curves().sides)) < 0.01f);
}

TEST_CASE ("The panel keeps its shape at any size, and the size is kept")
{
    Open o; const int width = GENERATE (650, 1000, 1500, 2000); o.e->setSize (width, width * 2 / 5); CHECK (o.p.editorWidth == width);
    const auto k = o.e->getLocalArea (&o.find ("output"), o.find ("output").getLocalBounds()).toFloat(); CHECK (std::abs (k.getCentreX() / float (width) - 0.892f) < 0.003f);
    const auto image = o.e->createComponentSnapshot (o.e->getLocalBounds()); CHECK (image.getWidth() == width); CHECK (image.getPixelAt (width / 4, width / 5).getBrightness() > 0.05f);
    o.e.reset(); o.e.reset (dynamic_cast<EburklangAirEditor*> (o.p.createEditor())); CHECK (o.e->getWidth() == width);
}

TEST_CASE ("The lettering is the plugin's own font, the same on every system")
{
    Open o; const auto f = eburklangair::air::panel::lettering (100, 0); CHECK (f.getTypefacePtr()->getName() == "Barlow"); CHECK (f.getTypefacePtr()->getStyle() == "SemiBold");
    juce::GlyphArrangement a; a.addLineOfText (f, "EBURKLANG AIR +18 dB", 0, 0); juce::Path p; a.createPath (p);
    INFO (p.getBounds().toString().toStdString()); CHECK (std::abs (p.getBounds().getWidth() - 1016.2f) < 1.0f); CHECK (std::abs (p.getBounds().getHeight() - 72.0f) < 1.0f);
}

TEST_CASE ("Everything has a name and can be reached with the Tab key")
{
    Open o; int reached = 0;
    const std::function<void (juce::Component&)> look = [&] (juce::Component& c) { if (dynamic_cast<juce::Button*> (&c) != nullptr || dynamic_cast<juce::Slider*> (&c) != nullptr) { INFO (c.getComponentID()); CHECK (c.getTitle().isNotEmpty()); reached += c.getWantsKeyboardFocus() ? 1 : 0; CHECK_FALSE (c.getMouseClickGrabsKeyboardFocus()); } for (auto* k : c.getChildren()) look (*k); };
    look (*o.e); CHECK (reached == 18);
    juce::StringArray order; for (auto* c : o.e->createKeyboardFocusTraverser()->getAllComponents (o.e.get())) if (c->getComponentID().isNotEmpty()) order.add (c->getComponentID()); // from left to right
    CHECK (order.joinIntoString (",") == "amount,side,difference,mode 0,mode 1,mode 2,mode 3,mode 4,calibration,output,channels,channels 0,channels 1,channels 2,channels 3,model,autogain,bypass");
}

TEST_CASE ("Pictures", "[.pictures]") // EburklangAirPluginTests "[.pictures]" with a folder in EBURKLANGAIR_PICTURES
{
    const juce::File folder (juce::String (std::getenv ("EBURKLANGAIR_PICTURES"))); REQUIRE (folder.isDirectory()); Open o;
    const auto save = [&] (const char* name, float scale) { const auto f = folder.getChildFile (name); f.deleteFile(); juce::FileOutputStream s (f); juce::PNGImageFormat().writeImageToStream (o.e->createComponentSnapshot (o.e->getLocalBounds(), true, scale), s); };
    o.set ("mode", 1); o.play (0.036f); save ("air.png", 2); save ("air_small.png", 0.65f);
    o.set ("mode", 0); o.set ("channels", 3); o.set ("side", 60); o.set ("amount", 72); o.set ("difference", 1); o.set ("model", 1); o.set ("autogain", 1); o.set ("calibration", 6); o.play (0.036f); save ("full_ms.png", 2);
    juce::Image image (juce::Image::RGB, 960, 480, true); const auto start = juce::Time::getMillisecondCounterHiRes();
    for (int i = 0; i < 200; ++i) { juce::Graphics g (image); g.addTransform (juce::AffineTransform::scale (2)); o.e->window().paint (g); }
    WARN ("ms per picture of the window at 2x: " << (juce::Time::getMillisecondCounterHiRes() - start) / 200);
    const auto t = juce::Time::getMillisecondCounterHiRes(); for (int i = 0; i < 1000; ++i) o.e->window().tick (1 / 60.0); WARN ("ms per step of the curve: " << (juce::Time::getMillisecondCounterHiRes() - t) / 1000);
    o.set ("bypass", 1); o.play (0.036f); save ("bypass.png", 2);
}
