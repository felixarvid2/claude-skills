#!/bin/bash
# Build Rattle crates with no Bazel and no proofs:
#   rattle-build.sh [--test] COMPILER OUT [-l LIB]... NAME=ROOT.rt...
# COMPILER is the folder that toolchain.sh made. Dependencies come first, and the last crate may use all
# of those before it. With a `fn main` in the last crate, OUT/NAME is the program.
# With --test, it runs the #[test] functions of the last crate, each in a process of its own.
set -euo pipefail
export LC_ALL=C
here=$(realpath "$(dirname "$0")")
testing=() ; if [ "$1" = --test ]; then testing=(--tests); shift; fi
rattle=$(realpath "$1") out=$2; shift 2
mkdir -p "$out"; out=$(realpath "$out")
libs=(); while [ "${1:-}" = -l ]; do libs+=("-l$2"); shift 2; done

below=() objects=()
for crate in core os access heap global alloc std; do
    below+=(--interface "$rattle/library/$crate.interface" --codegen-interface "$rattle/library/$crate.codegen-interface")
    objects+=("$rattle/library/$crate.object")
done

# step STEP CRATE ARGUMENT..
step() {
    "$rattle/rattle" "$1" --library-crates core,os,access,heap,global,alloc,std \
        --crate-name "$2" --output "$out/$2.$1" "${@:3}"
}

# compile NAME ROOT OPTION..
compile() {
    step interface "$1" "${@:3}" "${below[@]}" "$2"
    step codegen-interface "$1" "${@:3}" "${below[@]}" "$2"
    step object "$1" "${@:3}" --baseline "${below[@]}" "$2"
    below+=(--interface "$out/$1.interface" --codegen-interface "$out/$1.codegen-interface")
    objects+=("$out/$1.object")
}

# program NAME: links it. C libraries go in a program of their own, the image, that ours is added to.
program() {
    local image=()
    if grep -q '^ *\(unsafe \)\?extern "C" {' -r "${folders[@]}" --include='*.rt'; then
        step imports "$1" "${objects[@]}"
        cp "$out/$1.imports" "$out/$1.imports.o" # cc goes by the extension
        cc -o "$out/$1.image" "$out/$1.imports.o" "${libs[@]}"
        image=(--image "$out/$1.image")
    fi
    step link "$1" --unproved "${image[@]}" "${objects[@]}"
    install -m 755 "$out/$1.link" "$out/$1"
}

folders=()
while [ $# != 0 ]; do
    name=${1%%=*} root=${1#*=}
    folders+=("$(dirname "$root")")
    shift
    if [ $# = 0 ]; then compile "$name" "$root" "${testing[@]}"; else compile "$name" "$root"; fi
done

if [ ${#testing[@]} = 0 ]; then
    if grep -qE '^(pub )?fn main' "$root"; then program "$name"; echo "$out/$name"; fi
    exit
fi

compile tests "$here/tests.rt"
program tests
passed=0 failed=0
for test in $("$out/tests" | tr -d ' '); do
    if timeout 60 "$out/tests" "$test"; then passed=$((passed + 1)); else echo "FAILED  $test"; failed=$((failed + 1)); fi
done
echo "$name: $passed passed, $failed failed"
[ $failed = 0 ] && [ $passed != 0 ]
