// SPDX-FileCopyrightText: 2026 Holtackers
// SPDX-License-Identifier: AGPL-3.0-only
// A small CLAP host around the finished plugin file. It checks what only the wrapper decides: when a control's change is heard, and what
// becomes of a saved state.
#include <catch2/catch_test_macros.hpp>
#include <catch2/generators/catch_generators.hpp>
#include <clap/clap.h>
#include <algorithm>
#include <cmath>
#include <cstring>
#include <map>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>
#if defined(_WIN32)
 #define NOMINMAX
 #include <windows.h>
#else
 #include <dlfcn.h>
#endif

namespace
{
const clap_plugin_entry_t& entry()
{
    static const clap_plugin_entry_t* const loaded = []
    {
        const std::string path = EBURKLANGAIR_CLAP;
#if defined(_WIN32)
        void* symbol = reinterpret_cast<void*> (GetProcAddress (LoadLibraryA (path.c_str()), "clap_entry"));
#else
        void* library = dlopen (EBURKLANGAIR_CLAP_BINARY, RTLD_NOW | RTLD_LOCAL); if (library == nullptr) throw std::runtime_error (dlerror());
        void* symbol = dlsym (library, "clap_entry");
#endif
        const auto* e = static_cast<const clap_plugin_entry_t*> (symbol);
        if (e == nullptr || ! e->init (path.c_str())) throw std::runtime_error ("the plugin file doesn't load");
        return e;
    }();
    return *loaded;
}
const clap_host_t host { CLAP_VERSION_INIT, nullptr, "Test host", "", "", "1", [] (const clap_host_t*, const char*) -> const void* { return nullptr; },
                         [] (const clap_host_t*) {}, [] (const clap_host_t*) {}, [] (const clap_host_t*) {} };

struct Event { uint32_t at; std::string control; double value; }; // value: 0 to 1 of the control's range
constexpr uint32_t blockSize = 512;
using Sound = std::vector<float>; // left, then right

struct Plugin
{
    Plugin()
    {
        const auto* factory = static_cast<const clap_plugin_factory_t*> (entry().get_factory (CLAP_PLUGIN_FACTORY_ID));
        p = factory->create_plugin (factory, &host, factory->get_plugin_descriptor (factory, 0)->id); REQUIRE (p != nullptr); REQUIRE (p->init (p));
        params = static_cast<const clap_plugin_params_t*> (p->get_extension (p, CLAP_EXT_PARAMS)); state = static_cast<const clap_plugin_state_t*> (p->get_extension (p, CLAP_EXT_STATE));
        for (uint32_t i = 0; i < params->count (p); ++i) { clap_param_info_t info {}; params->get_info (p, i, &info); controls[info.name] = info; }
        REQUIRE (p->activate (p, 48000, 1, blockSize)); REQUIRE (p->start_processing (p));
    }
    ~Plugin() { p->stop_processing (p); p->deactivate (p); p->destroy (p); }
    Plugin (const Plugin&) = delete; Plugin& operator= (const Plugin&) = delete;

    Sound process (uint32_t length, const std::vector<Event>& events)
    {
        std::vector<clap_event_param_value_t> list;
        for (const auto& e : events)
        {
            const auto& info = controls.at (e.control); clap_event_param_value_t v {}; v.header = { sizeof v, e.at, CLAP_CORE_EVENT_SPACE_ID, CLAP_EVENT_PARAM_VALUE, 0 };
            v.param_id = info.id; v.cookie = info.cookie; v.note_id = -1; v.port_index = v.channel = v.key = -1; v.value = info.min_value + e.value * (info.max_value - info.min_value); list.push_back (v);
        }
        const clap_input_events_t in { &list, [] (const clap_input_events_t* l) { return uint32_t (static_cast<decltype (list)*> (l->ctx)->size()); },
                                       [] (const clap_input_events_t* l, uint32_t i) -> const clap_event_header_t* { return &(*static_cast<decltype (list)*> (l->ctx))[i].header; } };
        const clap_output_events_t out { nullptr, [] (const clap_output_events_t*, const clap_event_header_t*) { return true; } };
        Sound sound (2 * length), result (2 * length); for (uint32_t i = 0; i < length; ++i) { sound[i] = float (0.05 * std::cos (0.17 * double (time + i))); sound[length + i] = float (0.03 * std::cos (0.61 * double (time + i))); }
        float *from[] { sound.data(), sound.data() + length }, *into[] { result.data(), result.data() + length };
        clap_audio_buffer_t source {}, target {}; source.data32 = from; target.data32 = into; source.channel_count = target.channel_count = 2;
        clap_process_t work {}; work.steady_time = int64_t (time); work.frames_count = length; work.audio_inputs = &source; work.audio_outputs = &target; work.audio_inputs_count = work.audio_outputs_count = 1; work.in_events = &in; work.out_events = &out;
        REQUIRE (p->process (p, &work) != CLAP_PROCESS_ERROR); time += length; return result;
    }
    double value (const std::string& control) const { double v = 0; REQUIRE (params->get_value (p, controls.at (control).id, &v)); return v; }

    std::string save() const
    {
        std::string data; const clap_ostream_t out { &data, [] (const clap_ostream_t* s, const void* from, uint64_t n) { static_cast<std::string*> (s->ctx)->append (static_cast<const char*> (from), size_t (n)); return int64_t (n); } };
        REQUIRE (state->save (p, &out)); return data;
    }
    bool load (const std::string& data)
    {
        struct Reader { const std::string& data; size_t at; } reader { data, 0 };
        const clap_istream_t in { &reader, [] (const clap_istream_t* s, void* to, uint64_t n) { auto& r = *static_cast<Reader*> (s->ctx); const size_t count = std::min ({ size_t (n), r.data.size() - r.at, size_t (100) }); std::memcpy (to, r.data.data() + r.at, count); r.at += count; return int64_t (count); } };
        return state->load (p, &in);
    }

    const clap_plugin_t* p = nullptr; const clap_plugin_params_t* params = nullptr; const clap_plugin_state_t* state = nullptr;
    std::map<std::string, clap_param_info_t> controls; uint64_t time = 0;
};
Sound afterWarmUp (Plugin& p, const std::vector<Event>& events) { for (int i = 0; i < 11; ++i) p.process (blockSize, {}); return p.process (blockSize, events); }
uint32_t firstDifference (const Sound& a, const Sound& b) { for (uint32_t i = 0; i < blockSize; ++i) if (a[i] < b[i] || a[i] > b[i] || a[blockSize + i] < b[blockSize + i] || a[blockSize + i] > b[blockSize + i]) return i; return blockSize; }
}

TEST_CASE ("CLAP: a change of Output is heard at its own sample")
{
    const uint32_t at = GENERATE (0u, 1u, 5u, 15u, 16u, 17u, 23u, 31u, 32u, 81u, 129u, 255u, 256u, 257u, 385u, 511u);
    Plugin a, b; CAPTURE (at); CHECK (firstDifference (afterWarmUp (a, {}), afterWarmUp (b, { { at, "Output", 1 } })) == at);
}

TEST_CASE ("CLAP: no control is heard before its change")
{
    const std::string control = GENERATE ("Mode", "Model", "Amount", "Calibration", "Channels", "Auto Gain", "Output", "Difference", "Bypass"); const uint32_t at = GENERATE (1u, 17u, 385u, 500u);
    Plugin a, b; CAPTURE (control, at); CHECK (firstDifference (afterWarmUp (a, {}), afterWarmUp (b, { { at, control, control == "Amount" ? 0.0 : 1.0 } })) >= at);
}

TEST_CASE ("CLAP: several changes in one block are each heard at their own sample")
{
    const uint32_t second = GENERATE (18u, 81u, 300u, 511u); CAPTURE (second); Plugin a, b, c;
    const auto one = afterWarmUp (a, { { 17, "Output", 0.7 } });
    CHECK (firstDifference (one, afterWarmUp (b, { { 17, "Output", 0.7 }, { second, "Output", 0.2 } })) == second);
    CHECK (firstDifference (one, afterWarmUp (c, { { 17, "Output", 0.7 }, { second, "Bypass", 1 } })) == second);
}

TEST_CASE ("CLAP: a block with many changes sounds like many blocks with one change each, bit for bit")
{
    std::mt19937 random (GENERATE (1u, 2u, 3u, 4u)); Plugin a, b; afterWarmUp (a, {}); afterWarmUp (b, {});
    const std::string names[] { "Mode", "Model", "Amount", "Calibration", "Channels", "Side Amount", "Auto Gain", "Output", "Difference", "Bypass" };
    for (int block = 0; block < 60; ++block)
    {
        std::vector<Event> events; for (uint32_t at = random() % 90; at < blockSize; at += random() % 90) events.push_back ({ at, names[random() % 10], double (random() % 101) / 100 });
        const auto whole = a.process (blockSize, events); Sound cut (2 * blockSize); uint32_t from = 0; size_t next = 0;
        while (from < blockSize)
        {
            std::vector<Event> now; while (next < events.size() && events[next].at == from) { now.push_back (events[next++]); now.back().at = 0; }
            const uint32_t end = next < events.size() ? events[next].at : blockSize; const auto part = b.process (end - from, now);
            for (uint32_t i = 0; i < end - from; ++i) { cut[from + i] = part[i]; cut[blockSize + from + i] = part[end - from + i]; }
            from = end;
        }
        REQUIRE (whole == cut);
    }
}

TEST_CASE ("CLAP: a saved state comes back; anything else is refused and changes nothing")
{
    Plugin a, b; a.process (blockSize, { { 0, "Amount", 0.3 }, { 0, "Mode", 1 }, { 0, "Output", 0.25 } }); const auto good = a.save(); REQUIRE (b.load (good));
    const auto kept = [&] { for (const auto& [name, info] : a.controls) { CAPTURE (name); CHECK (std::abs (a.value (name) - b.value (name)) < 1e-3); } }; kept();
    std::mt19937 random (1); std::string junk (5000, 0); for (auto& c : junk) c = char (random());
    CHECK_FALSE (b.load (junk)); CHECK_FALSE (b.load ("")); CHECK_FALSE (b.load ("x")); kept();
    for (const size_t n : { size_t (4), size_t (8), size_t (9), good.size() / 2, good.size() - 2 }) { CAPTURE (n); CHECK_FALSE (b.load (good.substr (0, n))); } kept();
    auto foreign = good; for (size_t i; (i = foreign.find ("EburklangAirState")) != std::string::npos;) foreign.replace (i, 17, "SomebodyElseState");
    CHECK_FALSE (b.load (foreign)); kept(); CHECK (b.load (good)); kept();
}
