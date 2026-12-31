# From Lustre Air to Eburklang Air

The plugin is called **Eburklang Air**, by Holtackers Audio. It was never released under an earlier name: "Lustre Air" and "Orlume Air"
were only test builds. So it has new, permanent identifiers instead of keeping those of a test build.

| | Lustre Air (test builds only) | Orlume Air (test builds only) | Now |
|---|---|---|---|
| Name | Lustre Air | Orlume Air | Eburklang Air |
| Repository | Sengarion/LustreAir | Sengarion/OrlumeAir | [Sengarion/EburklangAir](https://github.com/Sengarion/EburklangAir) |
| Maker | Holtackers | Holtackers Audio | Holtackers Audio |
| Manufacturer and plugin code | `Hltk`, `Lair` | `Hlta`, `Oair` | `Hlta`, `Eair` |
| VST3 processor ID | `ABCDEF01 9182FAEB 486C746B 4C616972` | `ABCDEF01 9182FAEB 486C7461 4F616972` | `ABCDEF01 9182FAEB 486C7461 45616972` |
| CLAP and bundle ID | `com.holtackers.lustreair` | `ch.holtackers.orlumeair` | `ch.holtackers.eburklangair` |
| Root tag of the saved state | `LustreAirState` | `OrlumeAirState` | `EburklangAirState` |
| Files | `Lustre Air.vst3`, `Lustre Air.clap` | `Orlume Air.vst3`, `Orlume Air.clap` | `Eburklang Air.vst3`, `Eburklang Air.clap` |

The new identifiers are final: the first public release, 0.0.3, uses them, and hosts find the plugin in saved projects by them. Nothing in
Eburklang Air keeps a former name.

**Test builds.** Hosts see them as different plugins than Eburklang Air, and they can be deleted. A project saved with a test build still
needs that build, so note its settings first.

The parameters and the sound are unchanged. The plugin keeps nothing outside the project, so there are no settings or presets to move.
The CMake options are now `EBURKLANGAIR_...`.

## What was checked (macOS, Apple silicon, 31 December 2026)

| Check | Result |
|---|---|
| Unit tests | 58 of 58 passed |
| pluginval, strictness 10 | passed |
| clap-validator | 32 passed, 0 failed, 1 warning (`state-invalid-random`, the same as before the rename) |
| Compiled identifiers | the new ones above, in both formats |
| Sound, before and after the rename | bit-identical in 96 renders (44.1 to 192 kHz, mono and stereo, automation, bypass), compared with the last test build |
| Panel | only the name changed: slightly smaller, and centred over Amount |

Windows and Linux builds are compiled, tested and validated by GitHub Actions; they were not opened in a DAW.
