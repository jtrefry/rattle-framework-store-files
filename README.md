<p align="center">
  <img src="docs/brand/banner.jpg" width="100%" alt="rattle-store-files: Records in plain files. Built to survive a power cut. The picture is of Sunmeadow, a golden rattlesnake in a meadow of yellow flowers.">
</p>

<h1 align="center">rattle-store-files</h1>

<p align="center">
  <b>Records in plain files for <a href="https://github.com/anthropics/rattle">Rattle</a>, built to survive a crash and a power cut.</b>
</p>

<p align="center">
  <a href="https://github.com/jtrefry/rattle-store-files/actions/workflows/test.yml"><img src="https://github.com/jtrefry/rattle-store-files/actions/workflows/test.yml/badge.svg?branch=main" alt="Tests"></a>
  <img src="https://img.shields.io/badge/never_panics-proved-12a071" alt="Never panics: proved">
  <img src="https://img.shields.io/badge/status-research_preview-orange" alt="Status: research preview">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="#an-example">Example</a> · <a href="#what-is-in-it">What is in it</a> · <a href="#what-a-crash-does">What a crash does</a> · <a href="#use-it-in-your-app">Use it</a> · <a href="https://github.com/jtrefry/rattle-framework">The whole family</a>
</p>

For an app on one machine, with no database to run. Each record is a file that you can read. The app uses it through [rattle-store](https://github.com/jtrefry/rattle-store).

**Building an app?** Start one level up, where more is done for you: [rattle-web](https://github.com/jtrefry/rattle-web) for websites and web apps, or [rattle-tiny-api](https://github.com/jtrefry/rattle-tiny-api) for JSON APIs. They are frameworks for building with AI, where the compiler checks the work, and this library is one of the parts that you can add.

## An example

```rust
#![dialect(Rust)]
#![never_panics]

use std::io;
use std::path::Path;
use std::process::ExitCode;

use store::{Folder, Store};
use store_files::Files;

fn run() -> io::Result<i64> {
    let store = Store::new(Files::open(Path::new("data"))?);
    let runs = Folder::root().folder("counts")?.key("runs")?;
    store.change(|change| {
        let next = change.get::<i64>(&runs)?.unwrap_or(0).saturating_add(1);
        change.put(&runs, &next)?;
        Ok(next)
    })
}

fn main() -> ExitCode {
    match run() {
        Ok(count) => {
            base::print(&format!("run {count}\n"));
            ExitCode::SUCCESS
        }
        Err(error) => {
            base::log(&format!("{error}"));
            ExitCode::FAILURE
        }
    }
}
```

Run it twice and it says `run 1`, then `run 2`. CI builds this program on every change, and the compiler proves that it cannot panic.

## What is in it

| Part | What for |
|---|---|
| `Files::open(folder)` | Your records in a folder, which it makes if needed. It finishes what a crash cut short, before anybody reads |
| `Disk`, `Files::on` | What it asks of a disk, so that a test can pretend one that fails |

What you do with the records is in [rattle-store](https://github.com/jtrefry/rattle-store). Each record is one file of JSON that you can read: `notes/ana/1` is the file `notes+/ana+/1`. To make a backup, stop the program and copy the folder.

## What a crash does

- **Every answered save is on the disk**, so a power cut cannot take it back.
- **Several records are saved together or not at all.** A plan of the whole save is written first, and the next start completes it.
- **One program at a time.** A second one that opens the same folder gets an error. The lock ends with the program, however it ends.

The tests stop a pretend program at every single step and cut its power, with every mix of what the disk had not yet kept: 320 cases in all. CI also kills a real one 100 times while it saves. None lost an answered save or left half of one.

## Use it in your app

In an app that [rattle-framework](https://github.com/jtrefry/rattle-framework/blob/main/docs/start.md) started, this is all:

```sh
python3 libs/rattle-framework/scripts/app.py add store-files
```

In any other, add this to `MODULE.bazel`, and `@rattle_store_files//:store_files` to the `deps` in `BUILD.bazel`:

```
bazel_dep(name = "rattle_store_files")
local_path_override(
    module_name = "rattle_store_files",
    path = "../rattle-store-files",
)
```

Rattle has no package registry, so an app names the folder of each library it uses. It needs `rattle-base`, `rattle-json` and `rattle-store` the same way.

## See the family in a live game

[![A hiker on a forest path at a coiled golden rattlesnake, with a red ring that shows how far it can bite.](https://raw.githubusercontent.com/jtrefry/rattle-trail/main/docs/images/trail.jpg)](https://rattletrail.com)

**[Play Rattle Trail now](https://rattletrail.com)**, free in your browser. It is a multiplayer 3D game, and the showcase for the whole family. The game keeps its records in files today, with the code that this library will replace. The [game's code](https://github.com/jtrefry/rattle-trail) is open too.

## Read this before you ship

- **Rattle is a research preview.** Anthropic says it is not security audited and should not be used in production. The same goes for this library.
- **What is proved:** memory safety, and that no function here can panic, whatever it is given. The rest is tested, not proved. Rattle's [threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md) says what its proofs rest on.
- **Running out of memory** still ends the process.
- **It trusts the disk.** If a disk says that it has written something and has not, no program can tell.
- **One save at a time**, and each waits for the disk. For many saves each second, or for several servers, use [rattle-store-postgres](https://github.com/jtrefry/rattle-store-postgres).

## The family

This library is one of many small ones, each with one job, so that an app carries only what it uses. It is built on [rattle-store](https://github.com/jtrefry/rattle-store), [rattle-json](https://github.com/jtrefry/rattle-json) and [rattle-base](https://github.com/jtrefry/rattle-base). [rattle-framework](https://github.com/jtrefry/rattle-framework) has [the goals](https://github.com/jtrefry/rattle-framework/blob/main/docs/goals.md), and [how the libraries fit together](https://github.com/jtrefry/rattle-framework/blob/main/docs/dependencies.md).

To work on this library, start with [AGENTS.md](AGENTS.md), and test with `bazel test //...` on x86-64 Linux.

The snake at the top is Sunmeadow. It was drawn with the tools of [Rattle Trail](https://github.com/jtrefry/rattle-trail), and is not in the game yet.

MIT License. See [LICENSE](LICENSE). An independent project, not affiliated with Anthropic.
