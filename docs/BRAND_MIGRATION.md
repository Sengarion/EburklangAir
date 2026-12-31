# From Lustre Air to Orlume Air

On 31 December 2026 the Lustre plugins were renamed to **Orlume**, by Holtackers Audio. Orlume Air had not been released yet, so it got new,
permanent identifiers instead of keeping the old ones.

| | Before (test builds only) | Now |
|---|---|---|
| Name | Lustre Air | Orlume Air |
| Repository | Sengarion/LustreAir | [Sengarion/OrlumeAir](https://github.com/Sengarion/OrlumeAir) |
| Maker | Holtackers | Holtackers Audio |
| Manufacturer and plugin code | `Hltk`, `Lair` | `Hlta`, `Oair` |
| VST3 processor ID | `ABCDEF01 9182FAEB 486C746B 4C616972` | `ABCDEF01 9182FAEB 486C7461 4F616972` |
| CLAP and bundle ID | `com.holtackers.lustreair` | `ch.holtackers.orlumeair` |
| Root tag of the saved state | `LustreAirState` | `OrlumeAirState` |
| Files | `Lustre Air.vst3`, `Lustre Air.clap` | `Orlume Air.vst3`, `Orlume Air.clap` |

The new identifiers are final: the first release, 0.0.2, uses them, and hosts find the plugin in saved projects by them. Nothing in Orlume Air
keeps the former name.

**Test builds.** Hosts see Orlume Air as a different plugin than a Lustre Air test build. Both can be installed side by side, and a
project saved with a test build still needs that test build. Note its settings before you remove it.

The parameters and the sound are unchanged. The plugin keeps nothing outside the project, so there are no settings or presets to move.
The CMake options are now `ORLUMEAIR_...` instead of `LUSTREAIR_...`.

## What was checked (macOS, Apple silicon, 31 December 2026)

| Check | Result |
|---|---|
| Unit tests | 58 of 58 passed |
| pluginval, strictness 10 | passed |
| clap-validator | 32 passed, 0 failed, 1 warning (`state-invalid-random`, the same as before the rename) |
| Compiled identifiers | the new ones above, in both formats |
| Sound, before and after the rename | bit-identical in 96 renders (44.1 to 192 kHz, mono and stereo, automation, bypass) |
| Panel | the only pixels that changed are the name |

Windows and Linux builds are compiled, tested and validated by GitHub Actions; they were not opened in a DAW.
