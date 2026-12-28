<p align="center">
  <img src="docs/brand/banner.jpg" width="100%" alt="rattle-framework-store-files: Keep your data in plain files. Safe even if the power goes out. The picture is of Sunmeadow, a golden rattlesnake in a meadow of yellow flowers.">
</p>

<h1 align="center">rattle-framework-store-files</h1>

<p align="center">
  <b>This library keeps the data of your <a href="https://github.com/anthropics/rattle">Rattle</a> app in plain files, even through a crash or a power cut.</b>
</p>

<p align="center">
  <a href="https://github.com/jtrefry/rattle-framework-store-files/actions/workflows/test.yml"><img src="https://github.com/jtrefry/rattle-framework-store-files/actions/workflows/test.yml/badge.svg?branch=main" alt="Tests"></a>
  <img src="https://img.shields.io/badge/never_panics-proved-12a071" alt="Never panics: proved">
  <img src="https://img.shields.io/badge/status-research_preview-orange" alt="Status: research preview">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="#how-does-this-library-store-records">How records are stored</a> · <a href="#how-do-i-use-it-in-a-program">Example</a> · <a href="#what-can-my-app-call">What you can call</a> · <a href="#how-do-i-add-this-library-to-my-app">Add it to your app</a> · <a href="https://github.com/jtrefry/rattle-framework">All libraries</a>
</p>

## How does this library store records?

Each record is one JSON file in a folder on your server. Your app reads and writes those records through [rattle-framework-store](https://github.com/jtrefry/rattle-framework-store). This library makes sure that the files stay complete and up to date.

If you are building an app, start with a framework: [rattle-framework-web](https://github.com/jtrefry/rattle-framework-web) for websites, or [rattle-framework-api](https://github.com/jtrefry/rattle-framework-api) for JSON APIs. You can add this library to either one.

## Why keep records in files?

Many apps run on one server and do not need a database. Files are simpler. There is nothing to install, you can open a record in a text editor, and a backup is a copy of the folder.

The hard part is that a server can lose power at any moment, even in the middle of a save. This library is careful about that, so your app does not have to be.

## How do I use it in a program?

This program counts how many times it has run. It opens a folder named `data`, reads the current count, and writes the next count in one change. The first time it prints `run 1`, and the second time it prints `run 2`.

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

CI builds this program on every change, and the compiler proves that it cannot panic.

## What can my app call?

| Name | What it does |
|---|---|
| `Files::open(folder)` | Opens a folder of records, and creates the folder if it does not exist. |
| `Disk`, `Files::on` | Lets a test use a pretend disk that can fail. |

## What happens if the server crashes?

When a save succeeds, the data is already on the disk, so nothing that was saved is lost. When a save changes several records, the library first writes a plan of the whole save. If the server crashes, the next start reads the plan and completes the save. A save is never left half finished.

We test this in two ways. One test stops a pretend program at every step and removes whatever the disk had not finished writing, 320 cases in all. Another test kills a real program 100 times while it is saving. No saved data was lost in either test.

## What else should I know?

Only one program can use a folder at a time. A second program gets an error when it tries to open that folder.

To make a backup, stop the program and copy the folder.

The record `notes/ana/1` is stored as the file `notes+/ana+/1`.

## How do I add this library to my app?

### Why is there a script?

If you created your app with [rattle-framework](https://github.com/jtrefry/rattle-framework/blob/main/docs/start.md), the script adds this library and any other libraries that this one needs. Run this command in the app's folder:

```sh
python3 libs/rattle-framework/scripts/app.py add store-files
```

### How do I add it by hand?

If you set up your app by hand, add this to `MODULE.bazel`, and add `@rattle_framework_store_files//:store_files` to the `deps` in `BUILD.bazel`:

```
bazel_dep(name = "rattle_framework_store_files")
local_path_override(
    module_name = "rattle_framework_store_files",
    path = "../rattle-framework-store-files",
)
```

Rattle does not have a package registry yet, so your app has to list the folder of every library it uses. Add entries for `rattle-framework-base`, `rattle-framework-json`, and `rattle-framework-store` in the same way.

## See it in a real game

[![A hiker on a forest path at a coiled golden rattlesnake, with a red ring that shows how far it can bite.](https://raw.githubusercontent.com/jtrefry/rattle-trail/main/docs/images/trail.jpg)](https://rattletrail.com)

**[Play Rattle Trail now](https://rattletrail.com)**, free in your browser. It is a multiplayer 3D game, and the showcase for the whole family. The game keeps its records in files with this library. The [game's code](https://github.com/jtrefry/rattle-trail) is open too.

## Can I use this library in production?

Rattle is a research preview. Anthropic says that it has not been security audited and should not be used in production. The same is true of this library.

The compiler proves that this library is memory safe and can never panic. It does not prove that the library does the right thing. We use tests for that. [Rattle's threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md) explains what the proofs assume.

Running out of memory still stops the program.

## Where can I read more?

This is one of the small libraries that make up [rattle-framework](https://github.com/jtrefry/rattle-framework). Its documentation explains [the goals](https://github.com/jtrefry/rattle-framework/blob/main/docs/goals.md), [how the libraries fit together](https://github.com/jtrefry/rattle-framework/blob/main/docs/dependencies.md), and [every feature you can use today](https://github.com/jtrefry/rattle-framework/blob/main/docs/features.md).

To work on this library, start with [AGENTS.md](AGENTS.md). Run the tests with `bazel test //...` on x86-64 Linux.

The snake at the top is Sunmeadow. It was drawn with the tools of [Rattle Trail](https://github.com/jtrefry/rattle-trail), and it is not in the game yet.

This library uses the MIT License. See [LICENSE](LICENSE). It is an independent project, and it is not affiliated with Anthropic.
