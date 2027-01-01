# Agent notes

- **Before you change anything, read the [framework goals](https://github.com/jtrefry/rattle-framework/blob/main/docs/goals.md) and [how the libraries fit together](https://github.com/jtrefry/rattle-framework/blob/main/docs/dependencies.md).** If a change works against them, stop and raise it.
- Follow the [rules for every library](https://github.com/jtrefry/rattle-framework/blob/main/AGENTS.md).
- Its one job: records in files. Anything else belongs in another library.
- It may be built on `rattle-framework-store`, `rattle-framework-json`, `rattle-framework-base`, and nothing else.
- `src/pretend.rt` is a disk that forgets what was not made safe. A new step in a save must pass on it, with the program stopped before and after.
- **Finishing an interrupted save follows the same order as a save:** first make the names in the folder safe, then change the records. The power can also fail during a recovery, so a test stops there too.
- **A damaged file must never stop the work on the others, or pass for a good one.** A file that is not UTF-8 is read as text that shows its bytes and is never JSON.
- `scripts/test_crash.sh` kills a real program again and again. `scripts/check_sync.py` watches the same program with `strace`, and checks that each save is on the disk before it is answered. CI runs both.
- `place` is proved to put each record in the file that `specs/Lib.antt` says. Programs in use have files with these names, so do not change them.
- `README.md` shows `examples/notes.rt`. CI fails if they differ.
- A change is done when `bazel test //...` passes on Linux.
