#pragma once

#include <cstddef>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

#include "core/runtime/json.hpp"

// The crash report's Track diagnosis section, which test/track_diagnosis_test.cpp pins: the crashes that a broken
// added track is known to cause, told by the game function they fault in (the KB or binding set name, which follows
// every build, where a raw offset differs between Steam and the EA app), and the track the core last loaded a session
// on, from its `[apply] facts: ... track <addon>/<code>` line. A crash none of the causes match writes no section, so
// the report reads as before.
namespace crash::track_diagnosis {

// One known track crash. The fault is in `function`: the nearest frame in the exe when `top`, else any exe frame of
// the walked stack. `caller`, when set, has to be on the walked stack as well.
struct Cause {
    const char *id;
    const char *function;
    const char *caller;
    bool top;
    const char *where;
    const char *cause;
    const char *check;
    const char *evidence;
};

inline constexpr const char *MARKERS_CAUSE =
    "one of the track's AI channels holds more than 256 route markers; the game compiles each channel into fixed "
    "arrays of 256 entries without a bounds check";
inline constexpr const char *MARKERS_CHECK =
    "keep every AI channel of the track's AISplineData at or below 256 markers (Swofty's AI marker cap guard caps "
    "them while it is on)";
inline constexpr const char *MARKERS_EVIDENCE =
    "confirmed on an added track with A/B packages and the game's code (F1_25.exe+0x677b1c, +0x67fa7c)";

// The causes, first match wins. Only crashes confirmed in game with an A/B package of an added track are listed.
inline constexpr Cause CAUSES[] = {
    {"track_ai_outside_tsd", "Game_ZoneVolume_SignedDistance", "Game_GameModule_OnSessionEnter", true,
     "as the session started, while the game placed the AI route in the track's legal zones",
     "a point of the track's AI route (racing line or pit lane) lies in no legal quad of its track space data (TSD: "
     "point2/point3 of the main and pit volumes)",
     "every AI route sample inside a legal quad of the TSD; the TSD rebuilt after the racing line changed",
     "confirmed on two added tracks with A/B packages and the game's code (F1_25.exe+0x45f3daa, reading 0x60)"},
    {"track_ai_corner_spans", "Ai_Job_UpdateCarsParallel", nullptr, true,
     "while the AI cars drove, when a car reached a corner of the track's AI data",
     "the track's AI data (AISplineData) has a corner span without a brake line, an empty, duplicate or overlapping "
     "corner span, or two brake lines on one gate",
     "one brake line per corner span, in the order corner start < brake line < corner end, no two lines at the same "
     "distance, and only gate ids the track has",
     "confirmed on three added tracks with A/B packages (F1_25.exe+0x64069e, reading 0xb8)"},
    {"track_ai_markers", "Game_AiRoute_CompileMarkerChannel", nullptr, true,
     "as the session loaded, while the game compiled the track's AI route markers", MARKERS_CAUSE, MARKERS_CHECK,
     MARKERS_EVIDENCE},
    {"track_ai_markers", "Game_AiRoute_BuildGraph", nullptr, true,
     "as the session loaded, while the game built the track's AI route graph", MARKERS_CAUSE, MARKERS_CHECK, MARKERS_EVIDENCE},
    {"track_load_memory", "Game_EgoErpLoader_TryAllocTempSection", nullptr, false,
     "while the game loaded an archive and could not get memory for it",
     "Windows ran out of memory to commit (other programs held it), not a fault of the track package",
     "close other programs or restart the PC, then load the same package again before changing it",
     "confirmed: the same package loaded after a restart"},
};

// The function name of a frame as where_into writes it ("F1_25.exe+0x64069e .text Ai_Job_UpdateCarsParallel+0x232e"),
// or empty when the frame has none ("fn base+0x...+0x..." or no function at all).
inline std::string function_of(const char *where)
{
    if (!where)
        return {};
    const char *last = strrchr(where, ' ');
    const char *token = last ? last + 1 : where;
    const char *plus = strstr(token, "+0x");
    if (!plus || plus == token || strchr(plus + 1, '+') || token[0] == '(')
        return {};
    for (const char *p = plus + 3; *p; p++)
        if (!strchr("0123456789abcdefABCDEF", *p))
            return {};
    std::string name(token, size_t(plus - token));
    return name == "base" ? std::string() : name;
}

// The first cause the exe frames (nearest first, by function name, empty for a frame without one) match, or null.
inline const Cause *match(const std::vector<std::string> &frames)
{
    auto on_stack = [&](const char *fn) {
        for (auto &f : frames)
            if (f == fn)
                return true;
        return false;
    };
    for (auto &c : CAUSES) {
        bool fault = c.top ? !frames.empty() && frames[0] == c.function : on_stack(c.function);
        if (fault && (!c.caller || on_stack(c.caller)))
            return &c;
    }
    return nullptr;
}

// The track of a facts line's text after "[apply] facts: " ("mode grand_prix, session race, track ashton.lbcgp/lbeach"):
// an addon's track is its addon id and track code, a stock one "game/<code>".
struct Track {
    bool known = false, stock = false;
    std::string addon, code, version;
    double secs = 0;
};

inline Track track_of(const char *facts)
{
    Track t;
    const char *at = facts ? strstr(facts, ", track ") : nullptr;
    if (!at)
        return t;
    std::string id(at + 8);
    while (!id.empty() && (id.back() == ' ' || id.back() == '\n' || id.back() == '\r'))
        id.pop_back();
    if (id.empty() || id == "none")
        return t;
    t.known = true;
    size_t slash = id.rfind('/');
    if (slash == std::string::npos) {
        t.code = id;
        return t;
    }
    t.addon = id.substr(0, slash);
    t.code = id.substr(slash + 1);
    t.stock = t.addon == "game";
    if (t.stock)
        t.addon.clear();
    return t;
}

// The version settings.json's addon list gives the addon id, or empty.
inline std::string addon_version(const std::string &settings, const std::string &id)
{
    json::Value doc;
    if (id.empty() || settings.empty() || !json::parse(settings, doc))
        return {};
    for (auto &a : doc.field("addons", "mods").a)
        if (a["id"].str() == id)
            return a["version"].str();
    return {};
}

// The section's text for a matched cause; fmt is printf-like and returns a std::string.
template <class Fmt> std::string section(const Cause &c, const Track &t, Fmt fmt)
{
    std::string out = "\n== Track diagnosis (a known crash of added tracks, matched by function name)\n";
    out += fmt("  crash in     %s, %s\n", c.function, c.where);
    out += fmt("  likely cause %s\n", c.cause);
    out += fmt("  check        %s\n", c.check);
    out += fmt("  evidence     %s\n", c.evidence);
    if (!t.known)
        out += "  track        not recorded (no session load with a track before this report)\n";
    else if (t.stock)
        out += fmt("  track        stock track %s (%.1f s before this report); an addon may change its data\n", t.code.c_str(),
                   t.secs);
    else if (t.addon.empty())
        out += fmt("  track        %s (%.1f s before this report)\n", t.code.c_str(), t.secs);
    else
        out += fmt("  track        %s from addon %s %s (%.1f s before this report)\n", t.code.c_str(), t.addon.c_str(),
                   t.version.empty() ? "(version unknown)" : t.version.c_str(), t.secs);
    return out;
}

}
