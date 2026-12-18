#!/usr/bin/env bash
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
src=${1:?Informe a pasta do artefato extraído}
for suffix in loader.js framework.js data wasm; do
  test -s "$src/Web/Build/Web.$suffix" || { echo "Build incompleto: $suffix" >&2; exit 1; }
done
out=$(mktemp -d)
cp -R "$src/Web/Build" "$out/"
cp "$root/lab/round.js" "$out/"
cp "$root/lab/index.html" "$out/"
cp "$root/assets/king-rico/violet-v3/master.webp" "$out/king.webp"
echo "$out"
