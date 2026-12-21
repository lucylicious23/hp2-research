"""Build names.tsv (address, kind, name, comment) for Ghidra from manual findings + automatic patterns.

Usage: python make_names.py <NFSHP2_decompiled.c> <args_table.txt> <out names.tsv>
"""
import re, sys, collections

if len(sys.argv) < 4:
    sys.exit(__doc__)  # no arguments: print the usage
src, table, out = sys.argv[1:4]
names = {}      # addr -> (kind, name, comment)
conflicts = []


def add(addr, kind, name, comment="", force=False):
    name = re.sub(r"[^A-Za-z0-9_:]", "_", name)
    if addr in names and not force:
        if names[addr][1] != name:
            conflicts.append((addr, names[addr][1], name))
        return
    names[addr] = (kind, name, comment)


# ---- manual findings (verified in the decompilation / disassembly)
F = "func"
for a, n, c in [
    (0x533390, "Args::Args", "zeroes 77 flags (0x134 bytes) + 77 value slots of 24 bytes (0x738)"),
    (0x5333D0, "Args::GetSwitchName", "id -> name from switch table @0x6A5038"),
    (0x5333F0, "Args::ParseCommandLine", "-switch [value], +host, +connect <ip>, +gameport, +name, +password"),
    (0x533760, "Args::ParseArgsIni", "reads args.ini (unreferenced in retail build)"),
    (0x537770, "App::Startup", "parses command line, single-instance mutex, init"),
    (0x53784B, "App::ShowStartupError", ""),
    (0x526FF0, "TokenFile::Open", ""),
    (0x526E40, "TokenFile::NextToken", ""),
    (0x527030, "TokenFile::Close", ""),
    (0x527300, "IniFile::IniFile", "vtable 0x664DF4"),
    (0x527560, "IniFile::GetInt", "(section, key, int* out) -> found"),
    (0x527650, "IniFile::GetFloat", "(section, key, float* out) -> found"),
    (0x527460, "IniFile::GetString", "(section, key, char* out, size)"),
    (0x527960, "IniFile::GetShort", "(section, key, short* out)"),
    (0x527DD0, "IniFile::WriteString", ""),
    (0x527F20, "IniFile::WriteBool", ""),
    (0x528370, "IniFile::WriteShort", ""),
    (0x4ACBE0, "AIChase::LoadChaseDefs", "reads AI\\AIChaseDefs.ini: [chase] [roadblock] [helicopter] [cop stun]"),
    (0x4A8580, "AIChase::SetPursuitLevelDuration", "(level 0..5, seconds)"),
    (0x53B9E0, "Memory::InitClasses", "creates the CLASS_* memory pools"),
    (0x53BB30, "Memory::CreateClass", "(size, name, int* handle, align16); fills pool with 0xBEEFBEEF"),
    (0x53BD70, "Memory::Alloc", "(size, tag, class)"),
    (0x547C30, "Locale::GetLanguage", "6 = Korean (bigger UI/RENDER pools)"),
    (0x547C40, "Locale::SetLanguage", ""),
    (0x551E20, "EAGL::RegisterSymbol", "(name, address): exposes engine globals to the ELF .o DynamicLoader"),
]:
    add(a, F, n, c)

D = "data"
for a, n, c in [
    (0x83A5C0, "g_Args", "Args object: int flag[77] @+0, char value[77][24] @+0x134"),
    (0x70319C, "g_chase_freezeCops", "[roadblock] freezeCops (hidden): cops never detect player, idle"),
    (0x699AC0, "g_chase_startPursuitLevel", "[roadblock] startPursuitLevel (hidden), default -1"),
    (0x699AC4, "g_chase_startPursuitStrategy", "[roadblock] startPursuitStrategy (hidden), default -1"),
    (0x699FE0, "g_chase_spikestripSize", "default 1.0"),
    (0x699FE4, "g_chase_fudgeSpacing", "default 0.2"),
    (0x703098, "g_chase_minBackupWaitTicks", "secondsMinBackupWait * 60"),
    (0x703094, "g_chase_maxBackupWaitTicks", "secondsMaxBackupWait * 60"),
    (0x703090, "g_chase_initialSpawnDelayTicks", "initialSpawnDelay * 60"),
    (0x69A134, "g_chase_playerBustResetCopDist", "default 10.0"),
    (0x69A138, "g_chase_playerBustResetSpikeDist", "default 30.0"),
    (0x7031A0, "g_chase_disablePerpPenalties", ""),
    (0x703064, "g_chase_copBoredomTicks", "copBoredomThreshold * 60"),
    (0x699928, "g_chase_copSpawnDistanceThreshold", "default 350.0"),
    (0x699930, "g_chase_SecondsImmunityBeforeFinish", "default 20"),
    (0x703270, "g_chase_copSecondsBetweenTacticCalls", ""),
    (0x699AB8, "g_chase_copMeterThreshold", "easy/medium/hard variant by difficulty"),
    (0x69A130, "g_chase_perpEvadeRoadblock", "percent * 0.01, by difficulty"),
    (0x699ABC, "g_chase_perpMinChaseSpeed", ""),
    (0x703054, "g_heli_activationDelay", ""),
    (0x703204, "g_heli_maxFlightTimeTicks", "helicopterMaxFlightTime * 60"),
    (0x84313C, "g_language", ""),
    (0x83C1B4, "g_memclass_AUDIO", "10 MB"), (0x83C1A8, "g_memclass_TRACK", "43 MB"),
    (0x83C1AC, "g_memclass_LEVEL", "1.6 MB"), (0x83C1C4, "g_memclass_UI", "4 MB (10 MB Korean)"),
    (0x83C1B0, "g_memclass_CARS", "7 MB"), (0x83C1A4, "g_memclass_RENDER", "7.2 MB (15.9 MB Korean)"),
    (0x83C1BC, "g_memclass_CHARACTER", "1.5 MB"), (0x83C1C0, "g_memclass_REPLAY", "400 KB"),
    (0x83C1B8, "g_memclass_DEBUG", "0"), (0x83C1C8, "g_memclass_INIFILE", "64 KB"),
    (0x83C1CC, "g_memclass_SCREENSHOT", "0"), (0x83C1D0, "g_memclass_SAVELOAD", "0"),
]:
    add(a, D, n, c)

# ---- dev switches
for m in re.finditer(r"([0-9A-F]{2})=(\S+)", open(table).read()):
    i, n = int(m.group(1), 16), m.group(2)
    add(0x83A5C0 + i * 4, D, "g_arg_" + n, "dev switch -%s (id 0x%02X)" % (n, i))
    add(0x83A6F4 + i * 0x18, D, "g_argval_" + n, "value string of -%s" % n)

# ---- automatic: ini readers / writers and EAGL symbol registration
readers = {"00527560", "00527650", "00527740", "00527960", "00527460"}
writers = {"00527f20", "00528370", "00527dd0"}
code = open(src, encoding="utf-8", errors="replace").read()
auto = collections.Counter()
for m in re.finditer(r"FUN_(00[0-9a-f]{6})\(([^;]*?)\);", code):
    fn, args = m.group(1), m.group(2)
    km = re.search(r"s_([A-Za-z_][A-Za-z0-9_]*?)_[0-9a-f]{8},\s*(&?)_?DAT_00([0-9a-f]{6})", args)
    if not km:
        continue
    key, amp, addr = km.group(1), km.group(2), int(km.group(3), 16)
    if fn in readers and amp:
        add(addr, D, "g_ini_" + key, "auto: IniFile read key '%s'" % key); auto["ini"] += 1
    elif fn in writers and not amp:
        add(addr, D, "g_ini_" + key, "auto: IniFile write key '%s'" % key); auto["ini_w"] += 1
    elif fn == "00551e20" and amp:
        add(addr, D, "eagl_" + key, "auto: EAGL::RegisterSymbol('%s')" % key); auto["eagl"] += 1

with open(out, "w", encoding="utf-8") as fh:
    for a in sorted(names):
        k, n, c = names[a]
        fh.write("%08x\t%s\t%s\t%s\n" % (a, k, n, c))
print("names:", len(names), dict(auto), "conflicts:", len(conflicts))
for c in conflicts[:15]:
    print("  conflict @%08x keep %s, skip %s" % c)
