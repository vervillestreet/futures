#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="$HOME/.local/bin:$HOME/.blood/bin:$PATH"
if [[ -x "$PWD/.tools/llvm/usr/bin/wasm-ld" ]]; then
    export BLOOD_WASM_LD=$PWD/.tools/llvm/usr/bin/wasm-ld
    export LD_LIBRARY_PATH="$PWD/.tools/llvm/usr/lib:${LD_LIBRARY_PATH:-}"
fi
root="$PWD/.tools/blood"
bash "$root/tools/ui-preview/build.sh" "$PWD/src/atlas.blood" "$PWD/.tools/build"
cp .tools/build/surface.wasm web/atlas.wasm
cp "$root/LICENSE" web/Blood-LICENSE.txt
# Expose this app's three pure projection functions alongside the stock host's frame API.
sed '/get dead() { return dead },/a\    forecast: e,' .tools/build/window.js > .tools/build/atlas-window.js
if [[ ${1:-} == verify ]]; then
    (cd "$root/.blood/ui-preview"
    export BLOOD_STD_STORE=0
    blood --db db test pkg/preview
    blood --db db check pkg/preview
    blood --db db lint pkg/preview)
fi
