#!/bin/bash
# Compile and test Rust-dialect .rt crates with rustc, in seconds:
#   rustc-check.sh OUT [-l LIB]... NAME=ROOT.rt...      dependencies first, the program last
# Catches most mistakes before the slow Rattle compiler runs. It is no proof that Rattle accepts the
# code: its library lacks some of Rust's, and its borrow checker differs in places.
set -euo pipefail
out=$1; shift
mkdir -p "$out"; out=$(realpath "$out")
libs=() externs=() failed=0
while [ "${1:-}" = -l ]; do libs+=(-C "link-arg=-l$2"); shift 2; done
for crate; do
    name=${crate%%=*} root=$(realpath "${crate#*=}")
    source=$out/$name.src
    mkdir -p "$source"
    (cd "$(dirname "$root")" && find . -name '*.rt') | while read -r file; do
        mkdir -p "$(dirname "$source/$file")"
        # rustc doesn't know the attribute. The line stays, so that line numbers match.
        sed 's/^#!\[dialect(Rust)\]//' "$(dirname "$root")/$file" > "$source/${file%.rt}.rs"
    done
    main=$source/$(basename "${root%.rt}").rs
    kind=lib to=$out/lib$name.rlib
    if grep -q '^fn main' "$main"; then kind=bin to=$out/$name; fi
    options=(--edition 2024 --crate-name "$name" -C debug-assertions=on -C overflow-checks=on "${externs[@]}")
    rustc "${options[@]}" -O --crate-type $kind "$main" -o "$to" "${libs[@]}"
    rustc "${options[@]}" --test "$main" -o "$out/$name.test" "${libs[@]}"
    "$out/$name.test" -q || failed=1
    externs+=(--extern "$name=$to")
done
exit $failed
