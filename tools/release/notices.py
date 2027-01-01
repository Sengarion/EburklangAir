# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only
"""notices.py FOLDER : writes THIRD_PARTY_NOTICES.txt for the plugin. FOLDER holds juce-src and clap-juce-extensions-src (build/_deps).
Which software JUCE contains comes from its own inventory, JUCE.spdx.json. Run it again after changing the version of JUCE or of the CLAP wrapper."""
import json, pathlib, sys
deps = pathlib.Path(sys.argv[1]); juce = deps / "juce-src"; clap = deps / "clap-juce-extensions-src"; root = pathlib.Path(__file__).resolve().parents[2]
bom = json.loads((juce / "JUCE.spdx.json").read_text()); packages = {p["SPDXID"]: p for p in bom["packages"]}
uses = {}
for r in bom["relationships"]:
    if r["relationshipType"] in ("DEPENDS_ON", "CONTAINS") and packages.get(r["spdxElementId"], {}).get("name") != "JUCE": uses.setdefault(r["spdxElementId"], []).append(r["relatedSpdxElement"])
wanted, todo = [], ["SPDXRef-juce-audio-utils", "SPDXRef-juce-audio-plugin-client"] # what Source/plugin/CMakeLists.txt links
while todo:
    if (i := todo.pop(0)) not in wanted: wanted.append(i); todo += uses.get(i, [])
# In the source of these modules, but not compiled into a VST3 or CLAP plugin with this project's options
LEFT_OUT = {"Oboe", "ASIO SDK", "AAX SDK", "AudioUnitSDK", "LV2", "lilv", "serd", "sord", "sratom", "@juce-framework/webview", "pslextensions"}
found = [packages[i] for i in wanted if "AGPL" not in packages[i]["licenseDeclared"]]
unknown = LEFT_OUT - {p["name"] for p in packages.values()}
if unknown: sys.exit(f"left out, but not there: {unknown}")
def text(folder):
    files = [f for f in sorted(folder.iterdir()) if f.is_file() and any(w in f.name.lower() for w in ("licen", "copying", "patents"))] or [f for f in sorted(folder.iterdir()) if f.name.lower().startswith("readme")]
    if not files: sys.exit(f"no licence found in {folder}")
    return "\n\n".join(f.read_text("utf-8", "replace").strip().replace("\r", "") for f in files)
parts = [(p["name"], p["versionInfo"], p["licenseDeclared"], text(juce / p["sourceInfo"].split(" at ")[1].split(" in the JUCE")[0])) for p in sorted(found, key=lambda p: p["name"].lower()) if p["name"] not in LEFT_OUT]
parts = [("Barlow SemiBold (font)", "1.408", "OFL-1.1", (root / "Source/plugin/font/OFL.txt").read_text("utf-8").strip()), ("clap-juce-extensions", "", "MIT", text(clap)), ("CLAP", "", "MIT", text(clap / "clap-libs/clap")), ("clap-helpers", "", "MIT", text(clap / "clap-libs/clap-helpers"))] + parts
line = "=" * 100
out = f"""Eburklang Air: software by others in the plugin

Eburklang Air itself is free software under the GNU Affero General Public License, version 3 (LICENSE.md).
It is built with JUCE {packages["SPDXRef-JUCE"]["versionInfo"]}, copyright (c) Raw Material Software Limited, used under the same licence: https://juce.com

It also contains the software below, most of it as part of JUCE. Some of it may be left out of a
particular build because the plugin doesn't use it. This software is based in part on the work of the
Independent JPEG Group.

""" + "".join(f"  {n} {v}".rstrip() + f" ({l})\n" for n, v, l, _ in parts) + "".join(f"\n{line}\n{n} {v}".rstrip() + f"\n{line}\n\n{t}\n" for n, v, _, t in parts)
(root / "THIRD_PARTY_NOTICES.txt").write_text(out, "utf-8"); print(len(parts), "entries,", len(out) // 1024, "KB; left out:", ", ".join(sorted(p["name"] for p in found if p["name"] in LEFT_OUT)))
