// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
#include "Editor.h"

namespace eburklangair::air::panel
{
using juce::Colour, juce::Graphics, juce::Path, juce::Point, juce::String;
using Box = juce::Rectangle<float>;
static const Colour ink (0xff17211c), sun (0xffffb27d), red (0xffe06a48), cream (0xfffbf6e9), dark (0xff141a17), white (juce::Colours::white);
static const Box glass (236, 50, 480, 240); // the window, on the panel
static constexpr float zero = 178, perDb = 8.6f; // the 0 dB line and the scale, within the window
static const char* const modes[] { "Full", "Air", "Air Smooth", "Presence", "Silk" };
static const char* const channelNames[] { "Stereo", "Dual Mono", "Mono", "Mid/Side" };
static constexpr float channelAngles[] { -66, -22, 22, 66 };

//==============================================================================
static Point<float> around (Point<float> c, float r, float degrees) { const float a = juce::degreesToRadians (degrees); return { c.x + r * std::sin (a), c.y - r * std::cos (a) }; }
static float place (double hz) { return float (std::log (hz / 30) / std::log (600.0)); } // 30 Hz to 18 kHz across the window, 0 to 1
static double frequency (double p) { return 30 * std::pow (600.0, p); }

// The gradient of a box, given in fractions of its size; the lines of equal colour are skewed with the box.
static juce::ColourGradient blend (Box b, float x1, float y1, float x2, float y2, std::initializer_list<std::pair<double, Colour>> stops)
{
    const float dx = x2 - x1, dy = y2 - y1, w = b.getWidth(), h = b.getHeight(); const Point<float> from (b.getX() + x1 * w, b.getY() + y1 * h), normal (dx * h, dy * w);
    juce::ColourGradient g; g.isRadial = false; g.point1 = from; g.point2 = from + normal * (w * h * (dx * dx + dy * dy) / (normal.x * normal.x + normal.y * normal.y));
    for (const auto& [at, colour] : stops) g.addColour (at, colour);
    return g;
}
static juce::ColourGradient skirt (Box b) { return blend (b, 0.2f, 0, 0.8f, 1, { { 0, Colour (0xff474d49) }, { 0.5, Colour (0xff1f2421) }, { 1, Colour (0xff0d100e) } }); }
static juce::ColourGradient metal (Box b) { return blend (b, 0, 0, 1, 1, { { 0, Colour (0xfff4f6f3) }, { 1, Colour (0xff7d8780) } }); }
static void shadow (Graphics& g, Point<float> c, float r, float strength)
{
    juce::ColourGradient s (juce::Colours::black.withAlpha (strength), c, juce::Colours::transparentBlack, c.translated (r + 10, 0), true); const double edge = double (r / (r + 10));
    s.addColour (std::max (0.0, 2 * edge - 1), juce::Colours::black.withAlpha (strength)); s.addColour (edge, juce::Colours::black.withAlpha (strength / 2));
    g.setGradientFill (s); g.fillEllipse (Box (2 * r + 20, 2 * r + 20).withCentre (c));
}
static void line (Graphics& g, Point<float> a, Point<float> b, Colour c, float thickness, bool rounded = false)
{
    Path p; p.startNewSubPath (a); p.lineTo (b); g.setColour (c); g.strokePath (p, juce::PathStrokeType (thickness, juce::PathStrokeType::curved, rounded ? juce::PathStrokeType::rounded : juce::PathStrokeType::butt));
}
static void ring (Graphics& g, Box b, float corner) { g.setColour (sun.darker (0.25f)); g.drawRoundedRectangle (b, corner, 2); }

// A narrow engraving face that the system has. size is the size of the letters' square, as in the sketch.
static juce::Font lettering (float size, float spacing)
{
    static const String name = []
    {
        const auto all = juce::Font::findAllTypefaceNames();
        for (const char* n : { "DIN Alternate", "Bahnschrift", "Avenir Next Condensed", "Liberation Sans Narrow", "DejaVu Sans Condensed", "Arial" }) if (all.contains (n)) return String (n);
        return juce::Font::getDefaultSansSerifFontName();
    }();
    juce::Font f (juce::FontOptions (name, 12.0f, name == "DIN Alternate" ? juce::Font::plain : juce::Font::bold).withPointHeight (size));
    f.setExtraKerningFactor (spacing * size / f.getHeight()); return f;
}
enum class Side { left, middle, right };
static Path letters (const String& t, float x, float y, float size, Side side, float spacing, float most) // y: the line the letters stand on
{
    juce::GlyphArrangement a; a.addLineOfText (lettering (size, spacing), t, 0, 0); Path p; a.createPath (p); const auto b = p.getBounds();
    const float squeeze = std::min (1.0f, most / std::max (1.0f, b.getWidth())), w = b.getWidth() * squeeze, left = side == Side::left ? x : side == Side::middle ? x - w / 2 : x - w;
    p.applyTransform (juce::AffineTransform::scale (squeeze, 1).translated (left - b.getX() * squeeze, y)); return p;
}
static void text (Graphics& g, const String& t, float x, float y, float size, Side side = Side::middle, float spacing = 0.07f, float most = 1000) { g.fillPath (letters (t, x, y, size, side, spacing, most)); }

//==============================================================================
Dial::Dial (juce::RangedAudioParameter& p, const String& title)
    : Slider (RotaryVerticalDrag, NoTextBox), percent (p.getLabel() == "%"), attachment (p, *this)
{
    setTitle (title); setComponentID (p.paramID); setRepaintsOnMouseActivity (true); setMouseCursor (juce::MouseCursor::PointingHandCursor);
    setWantsKeyboardFocus (true); setMouseClickGrabsKeyboardFocus (false); // the space bar stays with the host
    textFromValueFunction = [this] (double v) { return getTextFromValue (v); }; updateText();
}
String Dial::getTextFromValue (double v)
{
    if (percent) return String (v, std::abs (v - std::round (v)) < 0.05 ? 0 : 1) + " %";
    return (v > 0.049 ? "+" : v < -0.049 ? String (juce::CharPointer_UTF8 ("\xe2\x88\x92")) : String()) + String (std::abs (v), 1) + " dB";
}
void Dial::mouseDown (const juce::MouseEvent& e) { lastY = e.position.y; wanted = getValue(); }
void Dial::mouseDrag (const juce::MouseEvent& e)
{
    if (e.mods.isPopupMenu()) return;
    if (! drag) { if (e.getDistanceFromDragStart() < 1) return; drag.emplace (*this); } // JUCE's unbounded movement moves the pointer itself, which makes the value jump with a tablet or over remote desktop
    wanted = juce::jlimit (getMinimum(), getMaximum(), wanted + double (lastY - e.position.y) * (getMaximum() - getMinimum()) / 200 * (e.mods.isShiftDown() ? 0.2 : 1));
    lastY = e.position.y; setValue (wanted, juce::sendNotificationSync);
}
void Dial::mouseUp (const juce::MouseEvent&) { drag.reset(); repaint(); }
bool Dial::keyPressed (const juce::KeyPress& k)
{
    const int up = k.isKeyCode (juce::KeyPress::upKey) || k.isKeyCode (juce::KeyPress::rightKey) ? 1 : k.isKeyCode (juce::KeyPress::downKey) || k.isKeyCode (juce::KeyPress::leftKey) ? -1 : 0;
    if (up == 0) return false;
    ScopedDragNotification step (*this); setValue (getValue() + up * (k.getModifiers().isShiftDown() ? 0.1 : 1), juce::sendNotificationSync); return true;
}
void Dial::focusGained (FocusChangeType c) { ringed = c == focusChangedByTabKey; repaint(); }
void Dial::focusLost (FocusChangeType) { ringed = false; repaint(); }

//==============================================================================
Knob::Knob (juce::RangedAudioParameter& p, const String& title, float x, float y, float radius) : Dial (p, title), r (radius), centre (radius + 27, radius + 40)
{
    setBounds (juce::roundToInt (x - centre.x), juce::roundToInt (y - centre.y), juce::roundToInt (2 * centre.x), juce::roundToInt (centre.y + r + 20));
}
bool Knob::hitTest (int x, int y) { return Point<float> (float (x), float (y)).getDistanceFrom (centre) < r + 17; }
void Knob::paint (Graphics& g)
{
    for (int i = 0; i <= 20; ++i) { const float a = -140 + 14 * float (i); line (g, around (centre, r + 7, a), around (centre, r + (i % 5 ? 11 : 16), a), ink, i % 5 ? 1 : 2); }
    shadow (g, centre.translated (3, r * 0.16f), r, 0.28f);
    Path teeth; for (int i = 0; i < 72; ++i) { const auto p = around (centre, i % 3 ? r : r * 0.945f, 5 * float (i)); if (i) teeth.lineTo (p); else teeth.startNewSubPath (p); }
    teeth.closeSubPath(); g.setGradientFill (skirt (teeth.getBounds())); g.fillPath (teeth);
    const auto cap = Box (1.48f * r, 1.48f * r).withCentre (centre); g.setGradientFill (blend (cap, 0.15f, 0, 0.85f, 1, { { 0, red }, { 1, Colour (0xffa83a22) } })); g.fillEllipse (cap);
    g.setColour (Colour (0xff8b2d1c).withAlpha (0.6f)); g.drawEllipse (cap, 1);
    const float a = -140 + 280 * float (valueToProportionOfLength (getValue())); line (g, around (centre, 0.96f * r, a), around (centre, 0.42f * r, a), cream, std::max (2.4f, 0.07f * r), true);
    if (ringed) { g.setColour (sun.darker (0.25f)); g.drawEllipse (Box (2 * r + 4, 2 * r + 4).withCentre (centre), 2); }
    const bool tell = isMouseOverOrDragging() || ringed || (partner != nullptr && partner->isDragged()); // the name turns into the value
    g.setColour (ink); text (g, tell ? getTextFromValue (getValue()) : getTitle().toUpperCase(), centre.x, centre.y - r - 25, 13, Side::middle, 0.07f, float (getWidth()));
}

//==============================================================================
Window::Window (EburklangAirProcessor& p) : Dial (*p.parameters.getParameter ("amount"), "Amount, in the curve"), processor (p), view (p.shown())
{
    setComponentID ("curve"); setOpaque (true); setBounds (glass.toNearestInt()); setMouseCursor (juce::MouseCursor::UpDownResizeCursor); setWantsKeyboardFocus (false); tick (0);
}
void Window::tick (double seconds)
{
    auto c = processor.controls(); const auto block = processor.blocks(); idle = block == lastBlock ? idle + seconds : 0; lastBlock = block;
    const bool one = processor.getMainBusNumInputChannels() < 2; if (one && c.channels == Engine::Channels::midSide) c.channels = Engine::Channels::dualMono;
    // Without sound for a moment the gains are at rest, also when the host has stopped calling the plugin.
    const auto quiet = Engine::quiet (c.model), goal = idle > 0.25 ? quiet : processor.shown(); const double pace = goal.model == view.model ? 1 - std::exp (-seconds / 0.04) : 1; view.model = goal.model;
    for (size_t ch = 0; ch < 2; ++ch) for (size_t b = 0; b < 4; ++b) view.gains[ch][b] += pace * (goal.gains[ch][b] - view.gains[ch][b]);

    Curves n; n.bypassed = c.bypass; n.sidesToo = c.channels == Engine::Channels::midSide && ! c.bypass;
    // Left and right share one line, the mean of both; Stereo and Mono give both the same gains anyway.
    const auto lift = [&] (const Engine::View& v, double hz) { return float (n.sidesToo ? Engine::lift (c, v, hz, 0) : 0.5 * (Engine::lift (c, v, hz, 0) + Engine::lift (c, v, hz, 1))); };
    if (! c.bypass)
    {
        for (int i = 0; i < points; ++i)
        {
            const double hz = frequency (double (i) / (points - 1)); const auto k = size_t (i);
            n.main[k] = lift (view, hz); n.quiet[k] = lift (quiet, hz); if (n.sidesToo) n.sides[k] = float (Engine::lift (c, view, hz, 1));
        }
        n.at12k = lift (view, 12000);
    }
    const auto far = [] (const auto& a, const auto& b) { for (size_t i = 0; i < a.size(); ++i) if (std::abs (a[i] - b[i]) > 0.02f) return true; return false; };
    // The number changes at most eight times a second, or nobody could read it. Drawing it is also half of the work.
    const float v = std::round (n.at12k * 10) / 10; sinceSaid += seconds;
    if (const auto say = n.bypassed ? String ("Bypassed") : (v < 0 ? String (juce::CharPointer_UTF8 ("\xe2\x88\x92")) : String ("+")) + String (std::abs (v), 1) + " dB at 12 kHz"; say != said && (sinceSaid > 0.12 || isDragged() || n.bypassed != now.bypassed)) { said = say; sinceSaid = 0; repaint(); }
    if (n.sidesToo != now.sidesToo || n.bypassed != now.bypassed || far (n.main, now.main) || far (n.quiet, now.quiet) || far (n.sides, now.sides)) { now = n; repaint(); }
}
static constexpr float labels = 40; // room for the scale at the left
static float level (float db) { return zero - perDb * db; }
static void edged (Graphics& g, const Path& p) { g.setColour (Colour (0xff123646).withAlpha (0.75f)); g.strokePath (p, juce::PathStrokeType (3, juce::PathStrokeType::curved)); g.setColour (white.withAlpha (0.88f)); g.fillPath (p); }
void Window::drawStill (float scale)
{
    const auto all = getLocalBounds().toFloat(); const float w = all.getWidth(), h = all.getHeight(); drawnAt = scale;
    behind = juce::Image (juce::Image::RGB, juce::roundToInt (w * scale), juce::roundToInt (h * scale), true); front = juce::Image (juce::Image::ARGB, juce::roundToInt (labels * scale), behind.getHeight(), true);
    Path shape; shape.addRoundedRectangle (all, 5);
    {
        Graphics g (behind); g.fillAll (dark); g.addTransform (juce::AffineTransform::scale (scale)); // the corners show the frame
        g.setGradientFill (blend (all, 0, 0, 0, 1, { { 0, Colour (0xff0d2c3d) }, { 0.74, Colour (0xff4d8a99) }, { 0.741, Colour (0xff163f4d) }, { 1, Colour (0xff0a212c) } })); g.fillPath (shape);
        g.setColour (white.withAlpha (0.13f)); for (int v : { 6, 12, 18 }) g.fillRect (Box (30, level (float (v)) - 0.5f, w - 30, 1));
        g.setColour (white.withAlpha (0.88f)); for (const auto& [hz, name] : std::initializer_list<std::pair<double, const char*>> { { 100, "100 Hz" }, { 300, "300" }, { 1000, "1 kHz" }, { 3000, "3" }, { 5000, "5" }, { 9000, "9" }, { 15000, "15" } }) text (g, name, w * place (hz), h - 9, 11, Side::middle, 0);
        g.setGradientFill (blend (all, 0, 0, 1, 0.7f, { { 0, white.withAlpha (0.16f) }, { 0.34, white.withAlpha (0.03f) }, { 0.345, white.withAlpha (0.0f) }, { 1, white.withAlpha (0.0f) } })); g.fillPath (shape);
    }
    Graphics g (front); g.addTransform (juce::AffineTransform::scale (scale)); for (int v : { 6, 12, 18 }) edged (g, letters ("+" + String (v), 10, level (float (v)) + 4, 11, Side::left, 0, 40));
    edged (g, letters ("0 dB", 10, zero - 5, 11, Side::left, 0, 40));
}
void Window::paint (Graphics& g)
{
    const float w = float (getWidth()); const auto all = getLocalBounds().toFloat(); const float scale = g.getInternalContext().getPhysicalPixelScaleFactor(); if (! juce::approximatelyEqual (scale, drawnAt)) { drawStill (scale); written.clear(); }
    if (said != written) { written = said; number = juce::Image (juce::Image::ARGB, juce::roundToInt (240 * scale), juce::roundToInt (48 * scale), true); Graphics n (number); n.addTransform (juce::AffineTransform::scale (scale)); edged (n, letters (said, 46, 34, 19, Side::left, 0, 190)); }
    g.drawImage (behind, all);
    const auto path = [&] (const std::array<float, points>& c) { Path p; for (int i = 0; i < points; ++i) { const Point<float> q (w * float (i) / (points - 1), std::clamp (level (c[size_t (i)]), -4.0f, all.getHeight() + 4)); if (i) p.lineTo (q); else p.startNewSubPath (q); } return p; };
    const auto main = path (now.main); Path area (main); area.lineTo (w, zero); area.lineTo (0, zero); area.closeSubPath();
    g.setGradientFill (juce::ColourGradient (Colour (0xf2f1fbf6), 0, 20, Colour (0x1ff1fbf6), 0, zero, false)); g.fillPath (area);
    if (! now.bypassed)
    {
        const float dots[] { 2, 4 }; Path dotted; juce::PathStrokeType (1).createDashedStroke (dotted, path (now.quiet), dots, 2); g.setColour (white.withAlpha (0.5f)); g.fillPath (dotted);
    }
    if (now.sidesToo) { g.setColour (sun); g.strokePath (path (now.sides), juce::PathStrokeType (2, juce::PathStrokeType::curved)); }
    g.setColour (white); g.strokePath (main, juce::PathStrokeType (2.4f, juce::PathStrokeType::curved));
    if (now.sidesToo) { g.setColour (sun); text (g, "Sides", w - 8, std::max (14.0f, std::min (level (now.sides.back()), level (now.main.back())) - 9), 12, Side::right, 0); }
    const auto dot = Box (16, 16).withCentre ({ w * place (12000), std::clamp (level (now.at12k), 8.0f, all.getHeight() - 8) }); g.setColour (red); g.fillEllipse (dot); g.setColour (white); g.drawEllipse (dot, isMouseOverOrDragging() ? 3.0f : 2.0f);
    g.drawImage (number, all.withWidth (240).withHeight (48));
    g.drawImage (front, all.withWidth (labels));
}

//==============================================================================
Key::Key (const String& title, juce::Rectangle<int> bounds, Draw d) : Button (title), draw (std::move (d))
{
    setTitle (title); setBounds (bounds); setMouseCursor (juce::MouseCursor::PointingHandCursor); setMouseClickGrabsKeyboardFocus (false);
}
void Key::paintButton (Graphics& g, bool, bool) { draw (g, *this); if (ringed) ring (g, getLocalBounds().toFloat().reduced (1), 5); }
void Key::focusGained (FocusChangeType c) { ringed = c == focusChangedByTabKey; repaint(); }
void Key::focusLost (FocusChangeType) { ringed = false; repaint(); }

//==============================================================================
Plate::Plate() { setBounds (0, 0, width, height); setOpaque (true); setInterceptsMouseClicks (false, false); setBufferedToImage (true); }
void Plate::paint (Graphics& g)
{
    const auto all = getLocalBounds().toFloat(); g.setGradientFill (blend (all, 0, 0, 0.25f, 1, { { 0, Colour (0xffc6d5c8) }, { 0.55, Colour (0xffb1c4b5) }, { 1, Colour (0xff9bb0a1) } })); g.fillAll();
    juce::Image grain (juce::Image::ARGB, 256, 256, true); juce::Random random (4); // enamel isn't perfectly even
    for (int y = 0; y < 256; ++y) for (int x = 0; x < 256; ++x) grain.setPixelAt (x, y, Colour (0xff1a291f).withAlpha (0.055f * random.nextFloat()));
    g.setFillType (juce::FillType (grain, juce::AffineTransform::scale (0.5f))); g.fillAll();
    g.setColour (Colour (0xffeef5ee)); g.fillRect (0, 0, width, 2); g.setColour (Colour (0xff5f7165)); g.fillRect (0, height - 2, width, 2);
    for (float x : { 46.0f, 954.0f }) { g.setColour (Colour (0xff5b6b60)); g.fillRect (Box (x - 0.5f, 0, 1, height)); g.setColour (Colour (0xffdbe6dc).withAlpha (0.7f)); g.fillRect (Box (x + 0.5f, 0, 1, height)); }
    for (float x : { 23.0f, 977.0f }) for (float y : { 54.0f, 346.0f })
    {
        g.setColour (Colour (0xff0c100e)); g.fillRoundedRectangle (x - 7, y - 14, 14, 28, 7); const auto screw = Box (13, 13).withCentre ({ x, y + 2 }); g.setGradientFill (metal (screw)); g.fillEllipse (screw);
        line (g, { x - 4, y + 2 }, { x + 4, y + 2 }, Colour (0xff4d5650), 1.4f); line (g, { x, y - 2 }, { x, y + 6 }, Colour (0xff4d5650), 1.4f);
    }
    const auto frame = glass.expanded (9); g.setColour (dark); g.fillRoundedRectangle (frame, 9); g.setColour (Colour (0xffe8f0e8).withAlpha (0.4f)); g.drawRoundedRectangle (frame.reduced (0.5f), 9, 1);

    g.setColour (ink); text (g, "EBURKLANG AIR", 140, 44, 18, Side::middle, 0.1f, 156); // over the Amount knob, clear of the window's frame at 227
    const auto ends = [&] (float x, float y, float r, const char* a, const char* b) { text (g, String (juce::CharPointer_UTF8 (a)), x - 0.92f * r, y + r + 20, 10); text (g, b, x + 0.92f * r, y + r + 20, 10); };
    ends (140, 172, 52, "0", "100"); ends (140, 330, 22, "0", "100"); ends (784, 96, 26, "\xe2\x88\x92" "24", "+24"); ends (892, 96, 26, "\xe2\x88\x92" "24", "+24");
    text (g, "CHANNELS", 838, 168, 13);
    for (float a : channelAngles) line (g, around ({ 838, 234 }, 29, a), around ({ 838, 234 }, 34, a), ink, 2);
    g.setColour (ink); const auto lever = [&] (float x, const char* name, const char* up, const char* down) { text (g, name, x, 299, 11, Side::middle, 0.07f, 64); text (g, up, x, 314, 9.5f); text (g, down, x, 375, 9.5f); };
    lever (772, "MODEL", "VINTAGE", "MODERN"); lever (838, "AUTO GAIN", "ON", "OFF"); lever (904, "BYPASS", "ON", "OFF");
}

//==============================================================================
static Key::Draw cap (String name)
{
    return [name] (Graphics& g, const Key& k)
    {
        const bool in = k.getToggleState(); const auto b = k.getLocalBounds().toFloat(), top = b.reduced (2); g.setColour (dark); g.fillRoundedRectangle (b, 6);
        g.setGradientFill (in ? blend (top, 0, 0, 0, 1, { { 0, Colour (0xffb9b299) }, { 1, Colour (0xffddd6bf) } }) : blend (top, 0, 0, 0, 1, { { 0, Colour (0xfff3efdf) }, { 1, Colour (0xffcdc6ae) } })); g.fillRoundedRectangle (top, 4);
        if (k.isDown()) { g.setColour (juce::Colours::black.withAlpha (0.08f)); g.fillRoundedRectangle (top, 4); }
        const Point<float> led (46, 11); if (in) { g.setGradientFill (juce::ColourGradient (Colour (0xffff8a4c).withAlpha (0.8f), led, Colour (0xffff8a4c).withAlpha (0.0f), led.translated (10, 0), true)); g.fillEllipse (Box (20, 20).withCentre (led)); }
        g.setColour (Colour (in ? 0xffff8a4c : 0xff6d6550)); g.fillEllipse (Box (6.8f, 6.8f).withCentre (led)); g.setColour (ink); text (g, name.toUpperCase(), 46, 32, 11.5f, Side::middle, 0.07f, 82);
    };
}
static void difference (Graphics& g, const Key& k)
{
    const bool on = k.getToggleState(); const auto b = k.getLocalBounds().toFloat().reduced (0.5f);
    g.setColour (on ? red : Colour (0xff0d2c3d).withAlpha (k.isOver() ? 0.8f : 0.55f)); g.fillRoundedRectangle (b, 4); g.setColour (white.withAlpha (on ? 0.9f : 0.5f)); g.drawRoundedRectangle (b, 4, 1);
    g.setColour (white.withAlpha (on ? 1.0f : 0.88f)); text (g, "Difference", b.getCentreX(), 16.5f, 12.5f, Side::middle, 0, 78);
}
static void lever (Graphics& g, const Key& k) // up when on
{
    const Point<float> c (32, 48); const auto nut = Box (26, 26).withCentre (c); g.setGradientFill (metal (nut)); g.fillEllipse (nut); g.setColour (Colour (0xff59615c)); g.drawEllipse (nut, 1);
    g.setColour (Colour (0xff1a1f1c)); g.fillEllipse (Box (12, 12).withCentre (c)); const auto end = c.translated (0, k.getToggleState() ? -19.0f : 19.0f), left = Point<float> (-1.4f, 0);
    line (g, c, end, Colour (0xff6d7771), 7, true); line (g, c + left, end + left, Colour (0xfff6f8f5), 2.4f, true);
    const auto tip = Box (11.2f, 11.2f).withCentre (end); g.setGradientFill (metal (tip)); g.fillEllipse (tip); g.setColour (Colour (0xff6d7771)); g.drawEllipse (tip, 0.7f);
}
}

//==============================================================================
using namespace eburklangair::air::panel;

EburklangAirEditor::EburklangAirEditor (EburklangAirProcessor& p)
    : AudioProcessorEditor (p), air (p), curve (p),
      amount (*p.parameters.getParameter ("amount"), "Amount", 140, 172, 52), side (*p.parameters.getParameter ("side"), "Side Amount", 140, 330, 22),
      calibration (*p.parameters.getParameter ("calibration"), "Calibration", 784, 96, 26), output (*p.parameters.getParameter ("output"), "Output", 892, 96, 26),
      screen (this, [this] (double now) { if (now - lastTime < 0.03) return; curve.tick (juce::jlimit (0.0, 0.1, now - lastTime)); lastTime = now; if (curve.isDragged()) amount.repaint(); }) // about 30 pictures a second
{
    addAndMakeVisible (face); face.setBounds (0, 0, width, height); face.setInterceptsMouseClicks (false, true);
    for (auto* c : std::initializer_list<juce::Component*> { &plate, &amount, &side, &curve, &calibration, &output }) face.addAndMakeVisible (c);
    amount.partner = &curve; curve.onDragEnd = [this] { amount.repaint(); }; // its name comes back

    std::array<Key*, 5> caps {};
    for (int i = 0; i < 5; ++i) caps[size_t (i)] = &key ("mode " + juce::String (i), modes[i], { 234 + 98 * i, 318, 92, 42 }, cap (modes[i]), [this, i] { choose ("mode", i); });
    follow ("mode", [caps] (int v) { for (int i = 0; i < 5; ++i) caps[size_t (i)]->setToggleState (i == v, juce::dontSendNotification); });

    auto& diff = key ("difference", "Difference", { 480, 65, 86, 24 }, difference, [this] { next ("difference", 2); });
    follow ("difference", [&diff] (int v) { diff.setToggleState (v == 1, juce::dontSendNotification); });

    auto* turn = &key ("channels", "Channels", { 806, 202, 64, 64 }, [this] (juce::Graphics& g, const Key&)
    {
        const juce::Point<float> c (32, 32); const float a = channelAngles[std::clamp (juce::roundToInt (air.parameters.getRawParameterValue ("channels")->load()), 0, 3)];
        shadow (g, c.translated (2, 5), 22, 0.3f); const auto disc = Box (48, 48).withCentre (c); g.setGradientFill (skirt (disc)); g.fillEllipse (disc);
        Path bar; bar.addRoundedRectangle (c.x - 5.76f, c.y - 24.48f, 11.52f, 48.96f, 4.8f); bar.applyTransform (juce::AffineTransform::rotation (juce::degreesToRadians (a), c.x, c.y));
        g.setColour (juce::Colour (0xff353a37)); g.fillPath (bar); g.setColour (juce::Colour (0xff0b0e0c)); g.strokePath (bar, juce::PathStrokeType (1)); line (g, around (c, 21.6f, a), around (c, 8.4f, a), cream, 2.6f);
    }, [this] { next ("channels", 4); });
    std::array<Key*, 4> names {};
    for (int i = 0; i < 4; ++i)
    {
        const auto at = around ({ 838, 234 }, 43, channelAngles[i]); const bool left = i < 2; const juce::String name (channelNames[i]);
        names[size_t (i)] = &key ("channels " + juce::String (i), name, { juce::roundToInt (left ? at.x - 76 : at.x), juce::roundToInt (at.y) - 9, 76, 20 },
            [name, left] (juce::Graphics& g, const Key& k) { g.setColour (ink.withAlpha (k.getToggleState() || k.isOver() ? 1.0f : 0.85f)); text (g, name.toUpperCase(), left ? 76.0f : 0.0f, 13, 10.5f, left ? Side::right : Side::left, 0.07f, 74); }, [this, i] { choose ("channels", i); });
    }
    follow ("channels", [this, names, turn] (int v)
    {
        for (int i = 0; i < 4; ++i) names[size_t (i)]->setToggleState (i == v, juce::dontSendNotification);
        turn->setTitle ("Channels: " + juce::String (channelNames[std::clamp (v, 0, 3)])); turn->repaint(); side.setAlpha (v == 3 ? 1.0f : 0.45f);
    });

    struct Lever { const char *id, *name, *off, *on; int x; bool upWhen; };
    for (const auto& l : { Lever { "model", "Model", "Vintage", "Modern", 772, false }, Lever { "autogain", "Auto Gain", "off", "on", 838, true }, Lever { "bypass", "Bypass", "off", "on", 904, true } })
    {
        auto& k = key (l.id, l.name, { l.x - 32, 292, 64, 88 }, lever, [this, id = l.id] { next (id, 2); });
        follow (l.id, [&k, l] (int on) { k.setToggleState ((on == 1) == l.upWhen, juce::dontSendNotification); k.setTitle (juce::String (l.name) + ": " + (on == 1 ? l.on : l.off)); });
    }

    int place = 0; for (auto* c : std::initializer_list<juce::Component*> { &amount, &side, &diff }) c->setExplicitFocusOrder (++place); // the Tab key goes from left to right
    for (auto* c : caps) c->setExplicitFocusOrder (++place);
    for (auto* c : std::initializer_list<juce::Component*> { &calibration, &output, turn }) c->setExplicitFocusOrder (++place);
    for (auto* c : names) c->setExplicitFocusOrder (++place);
    for (auto* id : { "model", "autogain", "bypass" }) for (auto& k : keys) if (k->getComponentID() == id) k->setExplicitFocusOrder (++place);

    const int w = std::clamp (air.editorWidth.load(), 650, 2000); // before the limits below change the size
    setResizable (true, true); getConstrainer()->setFixedAspectRatio (double (width) / height); setResizeLimits (650, 260, 2000, 800);
    resizableCorner->setAlpha (0.45f);
    setSize (w, juce::roundToInt (w * double (height) / width));
}
void EburklangAirEditor::resized()
{
    face.setTransform (juce::AffineTransform::scale (float (getWidth()) / width, float (getHeight()) / height)); air.editorWidth = getWidth();
}
Key& EburklangAirEditor::key (const juce::String& id, const juce::String& title, juce::Rectangle<int> bounds, Key::Draw draw, std::function<void()> pressed)
{
    auto& k = *keys.emplace_back (std::make_unique<Key> (title, bounds, std::move (draw))); k.setComponentID (id); k.onClick = std::move (pressed); face.addAndMakeVisible (k); return k;
}
void EburklangAirEditor::choose (const char* id, int value)
{
    auto* p = air.parameters.getParameter (id); const float to = p->convertTo0to1 (float (value)); if (juce::approximatelyEqual (p->getValue(), to)) return;
    p->beginChangeGesture(); p->setValueNotifyingHost (to); p->endChangeGesture();
}
void EburklangAirEditor::next (const char* id, int count) { choose (id, (juce::roundToInt (air.parameters.getRawParameterValue (id)->load()) + 1) % count); }
void EburklangAirEditor::follow (const char* id, std::function<void (int)> show)
{
    auto& a = *attachments.emplace_back (std::make_unique<juce::ParameterAttachment> (*air.parameters.getParameter (id), [then = std::move (show)] (float v) { then (juce::roundToInt (v)); })); a.sendInitialUpdate();
}
