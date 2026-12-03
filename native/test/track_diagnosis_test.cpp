// Host-native unit test for the crash report's Track diagnosis section
// (native/src/core/diagnostics/crash/track_diagnosis_logic.hpp): the function name of a frame, the known track crash
// a stack matches, the track of a facts line, the addon's version from settings.json and the section's text.
// Built and run by native/test/run_tests.sh track_diagnosis.

#include "core/diagnostics/crash/track_diagnosis_logic.hpp"

#include <cstdarg>
#include <cstdio>
#include <cstring>
#include <string>
#include <vector>

namespace td = crash::track_diagnosis;

static int g_fail;

#define CHECK(c)                                                                                                                 \
    do {                                                                                                                         \
        if (!(c)) {                                                                                                              \
            std::printf("FAIL %s:%d %s\n", __FILE__, __LINE__, #c);                                                              \
            g_fail++;                                                                                                            \
        }                                                                                                                        \
    } while (0)

static std::string fmt(const char *f, ...)
{
    char b[1024];
    va_list ap;
    va_start(ap, f);
    vsnprintf(b, sizeof b, f, ap);
    va_end(ap);
    return b;
}

static const char *id_of(const std::vector<std::string> &frames)
{
    const td::Cause *c = td::match(frames);
    return c ? c->id : "";
}

static void functions()
{
    CHECK(td::function_of("F1_25.exe+0x64069e .text Ai_Job_UpdateCarsParallel+0x232e") == "Ai_Job_UpdateCarsParallel");
    CHECK(td::function_of("F1_25.exe+0x80c549 .xtls Game_GameModule_OnSessionEnter+0x249") == "Game_GameModule_OnSessionEnter");
    CHECK(td::function_of("F1_25.exe+0x679e34 .tls$ fn base+0x679e10+0x24").empty());
    CHECK(td::function_of("F1_25.exe+0x679e34 .tls$").empty());
    CHECK(td::function_of("swofty_core.dll+0x1234 .text (track select guard+0x10)").empty());
    CHECK(td::function_of("0x7ff612340000 (no module)").empty());
    CHECK(td::function_of("F1_25.exe+0x1 .text Name+0xzz").empty());
    CHECK(td::function_of(nullptr).empty());
}

static void causes()
{
    // Each confirmed signature, as the KB names its frames.
    CHECK(!strcmp(id_of({"Game_ZoneVolume_SignedDistance", "Game_Unnamed", "Game_GameModule_OnSessionEnter"}),
                  "track_ai_outside_tsd"));
    CHECK(!strcmp(id_of({"Ai_Job_UpdateCarsParallel", "Job_Run"}), "track_ai_corner_spans"));
    CHECK(!strcmp(id_of({"Game_AiRoute_CompileMarkerChannel", "Game_AiRoute_BuildGraph"}), "track_ai_markers"));
    CHECK(!strcmp(id_of({"Game_AiRoute_BuildGraph"}), "track_ai_markers"));
    CHECK(!strcmp(id_of({"Ne_FatalAbort", "", "Game_EgoErpLoader_TryAllocTempSection", "Game_EgoErpLoader_Load"}),
                  "track_load_memory"));

    // The zone distance outside a session start, a fault below the AI job (the third car's line cache) and an
    // unnamed frame match nothing, so the report has no section.
    CHECK(!*id_of({"Game_ZoneVolume_SignedDistance", "Game_Physics_Step"}));
    CHECK(!*id_of({"Ai_LineCache_UpdateIfChanged", "Ai_Job_UpdateCarsParallel"}));
    CHECK(!*id_of({"", "Ai_Job_UpdateCarsParallel"}));
    CHECK(!*id_of({}));

    // Every cause is complete, and only the memory one is matched anywhere on the stack.
    for (auto &c : td::CAUSES) {
        CHECK(c.id && *c.id && c.function && *c.function && c.where && c.cause && c.check && c.evidence);
        CHECK(c.top == (strcmp(c.id, "track_load_memory") != 0));
    }
}

static void tracks()
{
    td::Track t = td::track_of("mode grand_prix, session race, track ashton.lbcgp/lbeach");
    CHECK(t.known && !t.stock && t.addon == "ashton.lbcgp" && t.code == "lbeach");
    t = td::track_of("mode grand_prix, session race (Race), track game/bahrain\n");
    CHECK(t.known && t.stock && t.addon.empty() && t.code == "bahrain");
    t = td::track_of("mode unknown, session none, track none");
    CHECK(!t.known);
    t = td::track_of("mode grand_prix, session qualifying, track singapore_sling");
    CHECK(t.known && !t.stock && t.addon.empty() && t.code == "singapore_sling");
    CHECK(!td::track_of("g_Game_Manager does not resolve on this build (logged once)").known);
    CHECK(!td::track_of(nullptr).known);

    std::string settings = R"({"profile": "Default", "addons": [
        {"id": "marcel.bahrain-outer", "version": "1.4.0", "dlls": []},
        {"id": "example.seasons", "version": "0.6.9", "dlls": ["cs.dll"]}
    ]})";
    CHECK(td::addon_version(settings, "marcel.bahrain-outer") == "1.4.0");
    CHECK(td::addon_version(settings, "missing").empty());
    CHECK(td::addon_version("{\"addons\": [", "marcel.bahrain-outer").empty());
    CHECK(td::addon_version(R"({"mods": [{"id": "a", "version": "2"}]})", "a") == "2");
}

static void sections()
{
    const td::Cause *c = td::match({"Ai_Job_UpdateCarsParallel"});
    td::Track t = td::track_of("mode grand_prix, session race, track marcel.bahrain-outer/bahrain_outer");
    t.version = "1.4.0";
    t.secs = 36.2;
    CHECK(td::section(*c, t, fmt) ==
          "\n== Track diagnosis (a known crash of added tracks, matched by function name)\n"
          "  crash in     Ai_Job_UpdateCarsParallel, while the AI cars drove, when a car reached a corner of the track's "
          "AI data\n"
          "  likely cause the track's AI data (AISplineData) has a corner span without a brake line, an empty, duplicate "
          "or overlapping corner span, or two brake lines on one gate\n"
          "  check        one brake line per corner span, in the order corner start < brake line < corner end, no two "
          "lines at the same distance, and only gate ids the track has\n"
          "  evidence     confirmed on three added tracks with A/B packages (F1_25.exe+0x64069e, reading 0xb8)\n"
          "  track        bahrain_outer from addon marcel.bahrain-outer 1.4.0 (36.2 s before this report)\n");

    t.version.clear();
    CHECK(td::section(*c, t, fmt).find("from addon marcel.bahrain-outer (version unknown) (36.2 s") != std::string::npos);
    CHECK(td::section(*c, td::Track{}, fmt).find("  track        not recorded (no session load with a track") !=
          std::string::npos);
    td::Track stock = td::track_of("mode time_trial, session time_trial, track game/monza");
    stock.secs = 4;
    CHECK(td::section(*c, stock, fmt).find("  track        stock track monza (4.0 s before this report); an addon") !=
          std::string::npos);
}

int main()
{
    functions();
    causes();
    tracks();
    sections();
    if (g_fail) {
        std::printf("%d check(s) failed\n", g_fail);
        return 1;
    }
    std::printf("track_diagnosis: all checks passed\n");
    return 0;
}
