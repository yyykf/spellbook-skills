#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
pkg="$repo_root/package.json"

[[ -f "$pkg" ]] || { echo "expected file to exist: $pkg" >&2; exit 1; }

skills_dir="$(jq -r '.pi.skills[0]' "$pkg")"
ext_file="$(jq -r '.pi.extensions[0]' "$pkg")"

[[ "$skills_dir" == "./skills" ]] || { echo "unexpected pi.skills[0]: $skills_dir" >&2; exit 1; }
[[ "$ext_file" == "./extensions/pi/project-context.ts" ]] || { echo "unexpected pi.extensions[0]: $ext_file" >&2; exit 1; }
[[ -d "$repo_root/$skills_dir" ]] || { echo "pi.skills path missing: $repo_root/$skills_dir" >&2; exit 1; }
[[ -f "$repo_root/$ext_file" ]] || { echo "pi.extensions path missing: $repo_root/$ext_file" >&2; exit 1; }

echo "pi manifest tests passed"
