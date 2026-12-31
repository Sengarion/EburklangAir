// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#pragma once
#include "Processor.h"
#include <juce_gui_basics/juce_gui_basics.h>
#include <optional>

// The interface: a rack panel with the live curve in its window, after the first sketch in docs/design/interface_sketches.html.
// Everything is laid out on 1000 x 400 points; the whole panel is scaled to the size of the window.
namespace eburklangair::air::panel
{
constexpr int width = 1000, height = 400;
struct Face { Face(); const juce::Typeface::Ptr typeface; }; // Barlow SemiBold, from the plugin itself. Every open panel shares it
juce::Font lettering (float size, float spacing); // size is the size of the letters' square, as in the sketch

// A parameter that is dragged up or down (Shift: finer), turned with the wheel or the arrow keys, and reset by a double click.
class Dial : public juce::Slider
{
public:
    Dial (juce::RangedAudioParameter&, const juce::String& title);
    juce::String getTextFromValue (double) override;
    void mouseDown (const juce::MouseEvent&) override;
    void mouseDrag (const juce::MouseEvent&) override;
    void mouseUp (const juce::MouseEvent&) override;
    bool keyPressed (const juce::KeyPress&) override;
    void focusGained (FocusChangeType) override;
    void focusLost (FocusChangeType) override;
    bool isDragged() const noexcept { return drag.has_value(); }
protected:
    bool ringed = false; // reached with the Tab key
private:
    const bool percent; double wanted = 0; float lastY = 0;
    std::optional<ScopedDragNotification> drag;
    juce::SliderParameterAttachment attachment;
};

class Knob : public Dial
{
public:
    Knob (juce::RangedAudioParameter&, const juce::String& title, float x, float y, float radius);
    void paint (juce::Graphics&) override;
    bool hitTest (int, int) override;
    const Dial* partner = nullptr; // another control of the same parameter; the knob shows the value while that one is dragged
private:
    const float r; const juce::Point<float> centre; // within this component
};

// The window: what the plugin adds at each frequency right now, and dotted what it would add to very quiet sounds. Dragging sets Amount.
class Window : public Dial
{
public:
    static constexpr int points = 121;
    struct Curves { std::array<float, points> main {}, sides {}, quiet {}; float at12k = 0; bool sidesToo = false, bypassed = false; };
    explicit Window (EburklangAirProcessor&);
    void paint (juce::Graphics&) override;
    void drawStill (float scale);
    void tick (double seconds); // moves on to the present
    const Curves& curves() const noexcept { return now; }
    const juce::String& readout() const noexcept { return said; }
private:
    EburklangAirProcessor& processor; Curves now; Engine::View view; juce::uint32 lastBlock = 0; double idle = 1; juce::String said, written; double sinceSaid = 1; juce::Image number;
    juce::Image behind, front; float drawnAt = 0; // what never changes, at the size of the screen's pixels
};

// Anything that is pressed. draw() paints it; it may use the state of the button.
class Key : public juce::Button
{
public:
    using Draw = std::function<void (juce::Graphics&, const Key&)>;
    Key (const juce::String& title, juce::Rectangle<int> bounds, Draw);
    void paintButton (juce::Graphics& g, bool, bool) override;
    void focusGained (FocusChangeType) override;
    void focusLost (FocusChangeType) override;
private:
    Draw draw; bool ringed = false;
};

class Plate : public juce::Component // all that never changes; kept as a picture
{
public:
    Plate();
    void paint (juce::Graphics&) override;
};
}

class EburklangAirEditor : public juce::AudioProcessorEditor
{
public:
    explicit EburklangAirEditor (EburklangAirProcessor&);
    void resized() override;
    void paint (juce::Graphics& g) override { g.fillAll (juce::Colour (0xffb1c4b5)); }
    eburklangair::air::panel::Window& window() noexcept { return curve; }

private:
    using Key = eburklangair::air::panel::Key;
    Key& key (const juce::String& id, const juce::String& title, juce::Rectangle<int> bounds, Key::Draw, std::function<void()> pressed);
    void choose (const char* id, int value); // as one step for the host
    void next (const char* id, int count);
    void follow (const char* id, std::function<void (int)>);

    EburklangAirProcessor& air; const juce::SharedResourcePointer<eburklangair::air::panel::Face> lettering; // kept while the panel is open
    juce::Component face; eburklangair::air::panel::Plate plate;
    eburklangair::air::panel::Window curve; eburklangair::air::panel::Knob amount, side, calibration, output;
    std::vector<std::unique_ptr<Key>> keys;
    std::vector<std::unique_ptr<juce::ParameterAttachment>> attachments;
    juce::VBlankAttachment screen; double lastTime = 0;
    JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR (EburklangAirEditor)
};
