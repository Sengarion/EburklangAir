#!/bin/bash
# SPDX-FileCopyrightText: 2026 Holtackers
# SPDX-License-Identifier: AGPL-3.0-only

# Unpacks a package made by package.sh and runs clap-validator and pluginval on its plugins.
#
#   tools/release/validate.sh <folder with validator.zip and pluginval.zip> <folder with the package>
set -euo pipefail

here=$(cd "$(dirname "$0")" && pwd)
package=$(cd "$2" && pwd)
cd "$1"
for file in validator.zip pluginval.zip "$package"/EburklangAir-*; do cmake -E tar xf "$file"; done
# clap-validator's zips for macOS and Linux hold another archive.
for file in clap-validator*.tar.gz; do
    if [ -f "$file" ]; then cmake -E tar xf "$file"; fi
done

tool() {
    local found
    found=$(find . -type f \( -name "$1" -o -name "$1.exe" \) | head -1)
    [ -n "$found" ] || { echo "$1 is not in its download:"; find . -maxdepth 2; exit 1; } >&2
    chmod +x "$found"
    echo "$found"
}
clap=$(tool clap-validator)
vst3=$(tool pluginval)
plugins=$(echo "$PWD"/EburklangAir-*/)
display=()
case $(uname -s) in
    Linux) display=(xvfb-run -a) ;;
    MINGW*|MSYS*) plugins=$(cygpath -m "$plugins")/ ;;
esac

check() {
    local name=$1
    shift
    if ${display[@]+"${display[@]}"} "$@" > "$name.txt" 2>&1; then
        echo "$name: $(tail -1 "$name.txt")"
    else
        "$here/ci_error.sh" "$name failed" "$name.txt"
        return 1
    fi
}
failed=0
check clap-validator "$clap" validate "${plugins}Eburklang Air.clap" || failed=1
# A state that isn't one must be refused. That is only a warning to the validator, which then still ends well, so look for the word.
if "$clap" validate --json -t '^state-invalid-random$' "${plugins}Eburklang Air.clap" 2>/dev/null | tee state.txt | grep -Eq '"code"[ ]*:[ ]*"success"'; then echo "damaged state: refused"
else "$here/ci_error.sh" "A damaged state was accepted" state.txt || true; failed=1; fi
check pluginval "$vst3" --strictness-level 10 --validate-in-process --validate "${plugins}Eburklang Air.vst3" || failed=1
exit $failed
