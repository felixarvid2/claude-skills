---
name: rattle-linux-apps
description: Build ordinary Linux programs (GUI apps, CLIs) in Rattle, Anthropic's Rust-like language (.rt files), without Bazel and without proofs - building the compiler from source, the Rust dialect and what it refuses, calling C libraries such as Cairo and Wayland, checking the code with rustc first, running #[test]s, packaging. Use when writing, porting, building or packaging a program in Rattle, when its bootstrap is slow or gets killed, or when Rattle refuses code that rustc accepts. For contracts and proofs, use the skills in Rattle's own repo.
---

# Linux programs in Rattle, without proofs

Learned on the calendar in [LFS-programs](https://github.com/felixarvid2/LFS-programs) (`rattle/`, about
6,700 lines: its own Wayland client, Cairo, Pango, a WebSocket), with
[anthropics/rattle](https://github.com/anthropics/rattle) at commit `3237c14` (December 2026). Rattle is a
research preview, so check paths and options against the commit you use.

To write contracts, invariants or proofs, read `skills/rattle/SKILL.md` and `skills/antt/SKILL.md` in
Rattle's repo instead.

## Tell the user first

- The compiler has no official binaries. Building it takes hours (below).
- Nobody maintains or audits Rattle.
- **An unproved build has no guarantees.** Numbers and indices are checked as it runs, but Rattle's threat
  model lists cases where even safe code corrupts memory. Don't call such a program verified, or as safe as
  Rust.

## Order of work

1. Start the compiler's build in the background at once: `scripts/toolchain.sh`.
2. Meanwhile, write the code in the Rust dialect, and test it with rustc in seconds:
   `scripts/rustc-check.sh`. Drive the real program too.
3. When the compiler is ready, build with `scripts/rattle-build.sh`.
4. **Test everything again in that build:** `rattle-build.sh --test`, the command line, and the window.
   Until then, say that it was only tested with rustc.

The calendar compiled unchanged in step 3, in 19 seconds, because the dialect's limits were read first.

## The compiler

```sh
rustup toolchain install nightly-2026-08-15 --profile minimal --target x86_64-unknown-linux-musl
git clone https://github.com/anthropics/rattle && git -C rattle checkout 3237c1496bb7566637d2bacf51c67d8c984d4e56
scripts/toolchain.sh rattle ~/rattle-compiler     # in the background, with a log
```

`antt/rust-toolchain.toml` names the nightly. The script stops after the first of the compiler's five
stages, which is enough for unproved programs. It leaves out the prover and the optimizer. All five stages
want 32 GB of memory.

- **Time:** about five hours on 4 cores with 15 GB of memory. `build/` takes 5 GB, and the result 133 MB.
- **Progress** in the log: `syntax`, then `names: CRATE` (76 crates, over an hour), `MIR: 2679 batches` (the
  longest), `survey`, `code: 418 pieces`, then the library (under 4 minutes). Count the files `Mir[0-9]*`
  and `Piece[0-9]*` in `rattle/build/stage1/bootstrap.work` to see how far it is.
- **If it is killed,** for instance by a two-hour limit on background commands, run it again. It keeps
  finished crates and batches. Only `survey` and `code` start over, which takes about 70 minutes, so give
  that part a fresh time limit.
- `N functions aren't compiled, and overflow if they are called` is normal.
- This compiler lacks some steps. `test-list` is one: `the bootstrap compiler doesn't have this step`.
- **Don't use its reference front end to find mistakes early.** That one lacks `cfg(test)`, foreign blocks
  and some method lookups, so it refused twelve functions that the compiler takes.

## The scripts

```sh
libs="-l pangocairo-1.0 -l cairo"      # leave out if there is no extern "C"
scripts/rustc-check.sh  OUT $libs dates=dates/src/lib.rt app=app/src/main.rt
scripts/rattle-build.sh ~/rattle-compiler OUT $libs dates=dates/src/lib.rt app=app/src/main.rt
scripts/rattle-build.sh --test ~/rattle-compiler OUT $libs dates=dates/src/lib.rt app=app/src/main.rt
```

Dependencies come first. `--test` runs only the last crate's tests, so run it once for each crate. Use
another `OUT` for tests, since the crate is built differently. A failed test has a number for a name, but
its panic prints the file and line. A panic ends the process with SIGILL, hence `Illegal instruction`.

## The dialect

Start each crate's root with `#![dialect(Rust)]`. Its submodules inherit that. Overflow and bad indices
panic, and a panic aborts: `catch_unwind` compiles but catches nothing. Read the "Limits" in
`rattle/tests/dialect/README.md` before you write much. These come up first:

| Rust | In a `.rt` file |
|---|---|
| `ptr::null_mut() as *mut u8` | Refused. Write `ptr::null_mut::<u8>()`. |
| `static mut` | Missing. Use a `Mutex` in a static, or pass the state along. |
| `#[cfg(..)]` | Only `cfg(test)`. A `.rs` file has the others. |
| `#[link(name = "..")]` | Unknown attribute. Name the library when you link. |
| `fn printf(f: *const c_char, ...)` | Missing. Declare it once for each list of arguments, with a `link_name`. |
| `const M: usize = N - 1` for a generic `N` | Refused. Make it a function. |
| `include_bytes!` | Missing. `include_str!` works. |
| `std::process::Command` | Missing. Declare `posix_spawnp` and `waitpid` from libc. A child inherits an ignored `SIGPIPE`. |
| `union`, `repr(packed)`, `asm!` | Missing. |
| A crate from crates.io, a build script, a procedural macro | None. Write it, or call C. |

These do work, among others: `format!` with widths and precision, `HashMap`, threads, `mpsc`, `Mutex`,
`TcpStream`, `UnixStream`, `std::fs`, `Path`, `std::env`, `u128`, floats and closures.

## Calling C

```rattle
use std::ffi::{c_char, c_int};

unsafe extern "C" {
    pub fn setenv(name: *const c_char, value: *const c_char, replace: c_int) -> c_int;
}
```

- Keep every foreign function in one module, `ffi.rt`, and let few modules call it.
- Numbers, raw pointers, references, `extern "C" fn` and `#[repr(C)]` structs can cross. A slice counts as
  two of C's arguments, its address and length.
- With no foreign function, the program is static. With one, the C code goes in an *image*: `rattle imports`
  writes an object that names the functions, `cc` links it with the libraries, and
  `rattle link --image` adds the Rattle code. `rattle-build.sh` does this.
- `cc` goes by the file's extension, so the imports need a name that ends in `.o`.

A desktop program needs no toolkit. The calendar speaks Wayland's protocol over a `UnixStream`
(with `sendmsg` from libc to pass file descriptors), draws with Cairo and Pango in shared memory, and reads
keys with libxkbcommon. Copy from its `wire.rt`, `window.rt`, `paint.rt` and `keys.rt`.

## Packaging

Make the compiler and the program two packages, where only the build needs the first. Pin Rattle's commit,
and the nightly's tarballs with checksums from static.rust-lang.org. `rattle/recipes/` in LFS-programs has
both for lpkg.
