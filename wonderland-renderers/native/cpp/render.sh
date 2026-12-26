#!/usr/bin/env bash
set -eu
src="$(cd "$(dirname "$0")" && pwd)"
public="$src/../../public"
if [ ! -d "$public/models/studio" ]; then public="$src/../../../docs/wonderland/models"; fi
model="${1:-$public/models/studio}"
if [ ! -f "$model/Alice.glb" ] && [ -z "${1:-}" ]; then
    model="$src/../../../wonderland-portrait/Portable"
fi
dest="${2:-$public/versions/cpp-$(date -u +%Y%m%d-%H%M%S)}"
if [ -e "$dest/cast.png" ] || [ -e "$dest/cast.webp" ] || [ -e "$dest/alice.png" ] || [ -e "$dest/rabbit.png" ]; then
    echo "Choose a new version directory to preserve the existing images." >&2
    exit 1
fi
temp="$(mktemp -d)"
trap 'rm -f -- "$temp/mesh.bin" "$temp/atelier"; rmdir -- "$temp"' EXIT
mkdir -p "$dest"
node "$src/prepare.cjs" "$model" "$temp/mesh.bin" "${5:-}"
g++ -std=c++17 -O3 -march=native -ffp-contract=off "$src/atelier.cpp" -lz -o "$temp/atelier"
"$temp/atelier" "$temp/mesh.bin" "$dest" "${3:-all}" "${4:-1.5}" "${@:5}"
