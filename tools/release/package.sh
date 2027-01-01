#!/bin/bash
# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only

# Builds the plugins of this folder, tests them, and packs them with their licence. Runs on macOS (one
# download for Apple Silicon and Intel), Linux x86-64 and Windows (Git Bash inside a Visual Studio x64
# environment); see .github/workflows/build.yml. The build runs in a temporary folder.
#
#   tools/release/package.sh <output folder> [<more CMake options>...]
set -euo pipefail

[ $# -ge 1 ] || { echo "usage: $0 <output folder> [<CMake options>...]"; exit 2; }
root=$(cd "$(dirname "$0")/../.." && pwd)
mkdir -p "$1"
output=$(cd "$1" && pwd)
shift
temporary=${RUNNER_TEMP:-${TMPDIR:-/tmp}}
options=(-G Ninja -DCMAKE_BUILD_TYPE=Release -DEBURKLANGAIR_INSTALL=OFF)
display=()

case $(uname -s) in
    Darwin)
        platform=macOS-universal needs="macOS 15 or later" vst3="~/Library/Audio/Plug-Ins/VST3" clap="~/Library/Audio/Plug-Ins/CLAP"
        options+=("-DCMAKE_OSX_ARCHITECTURES=arm64;x86_64") ;;
    Linux)
        platform=Linux-x86_64 needs="64-bit Linux with glibc 2.35 or later" vst3="~/.vst3" clap="~/.clap"
        options+=(-DCMAKE_C_COMPILER="${CC:-clang}" -DCMAKE_CXX_COMPILER="${CXX:-clang++}")
        if [ -z "${DISPLAY:-}" ]; then display=(xvfb-run -a); fi ;;
    MINGW*|MSYS*)
        platform=Windows-x64 needs="64-bit Windows 10 or later" vst3='C:\Program Files\Common Files\VST3' clap='C:\Program Files\Common Files\CLAP'
        temporary=$(cygpath -m "$temporary")
        options+=(-DCMAKE_C_COMPILER=clang-cl -DCMAKE_CXX_COMPILER=clang-cl) ;;
    *) echo "unknown system"; exit 2 ;;
esac

work=$(mktemp -d "$temporary/eburklangair.XXXXXX")
trap 'rm -rf "$work"' EXIT
version=$(sed -nE 's/^project\(EburklangAir VERSION ([0-9.]+).*/\1/p' "$root/CMakeLists.txt")
commit=$(git -C "$root" rev-parse --short HEAD)
name="EburklangAir-$version-$platform"

{ cmake -S "$root" -B "$work/build" "${options[@]}" "$@" && cmake --build "$work/build" -- -k 0; } > "$work/log" 2>&1 \
    || { "$root/tools/release/ci_error.sh" "Build failed" "$work/log"; exit 1; }
# ${display[@]+...}: macOS's bash 3.2 calls an empty array unset.
${display[@]+"${display[@]}"} ctest --test-dir "$work/build" -j4 --output-on-failure > "$work/tests" 2>&1 \
    || { "$root/tools/release/ci_error.sh" "Tests failed" "$work/tests"; exit 1; }
grep "tests passed" "$work/tests"
if [ $platform = macOS-universal ] && [ "$(uname -m)" = arm64 ] && arch -x86_64 /usr/bin/true 2>/dev/null; then
    for suite in DSP Plugin Clap; do
        arch -x86_64 "$work/build/Tests/EburklangAir${suite}Tests" > "$work/intel" 2>&1 \
            || { "$root/tools/release/ci_error.sh" "Intel $suite tests failed" "$work/intel"; exit 1; }
        echo "Intel, $suite: $(grep "All tests passed" "$work/intel")"
    done
fi

blocked=""
if [ $platform = macOS-universal ]; then blocked="
If macOS blocks it: the plugins are not notarized by Apple. Open System Settings > Privacy & Security, click
Open Anyway next to Eburklang Air, and scan again.
"; fi

folder="$work/$name"
mkdir "$folder"
for format in VST3 CLAP; do cp -R "$work/build/Source/plugin/EburklangAir_artefacts/Release/$format/Eburklang Air".* "$folder/"; done
[ -e "$folder/Eburklang Air.vst3" ] && [ -e "$folder/Eburklang Air.clap" ] || { echo "a plugin is missing"; exit 1; }
juce=$(sed -nE 's/.*JUCE\.git GIT_TAG ([0-9.]+).*/\1/p' "$root/CMakeLists.txt")
grep -qF "built with JUCE $juce," "$root/THIRD_PARTY_NOTICES.txt" || { echo "run tools/release/notices.py: the notices are for another JUCE than $juce"; exit 1; }
cp "$root"/{LICENSE,CREDITS}.md "$root/THIRD_PARTY_NOTICES.txt" "$folder/"
cat > "$folder/INSTALL.txt" <<TEXT
Eburklang Air $version, built from commit $commit. VST3 and CLAP. Needs $needs.

Copy "Eburklang Air.vst3" to $vst3
or "Eburklang Air.clap" to $clap
and let your host scan for new plugins. To uninstall, delete it there.
$blocked
Free software under the GNU Affero General Public License, version 3 (LICENSE.md), without any warranty.
Software by others in the plugins: THIRD_PARTY_NOTICES.txt.
TEXT

cd "$work"
if [ $platform = macOS-universal ]; then
    for bundle in "$folder/Eburklang Air".{vst3,clap}; do
        codesign --verify --deep --strict "$bundle"
        [ "$(lipo -archs "$bundle/Contents/MacOS/Eburklang Air" | tr " " "\n" | sort | xargs)" = "arm64 x86_64" ] || { echo "not a universal build"; exit 1; }
    done
    ditto -c -k --norsrc --noextattr --keepParent "$folder" "$output/$name.zip"
elif [ $platform = Windows-x64 ]; then
    cmake -E tar cf "$name.zip" --format=zip "$name"
    cp "$name.zip" "$output/"
else
    tar czf "$output/$name.tar.gz" "$name"
fi
echo "$name, built from commit $commit"
