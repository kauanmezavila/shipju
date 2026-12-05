<div align="center">
  <h1>ShipJu</h1>
  <p>The Release Assistent</p>
  <p><b>v0.2.4: The releaser assistant</b></p>
</div>

# What it is

Tired of EVERY time needing to write ALL the changes on the changelog and it still a mess?
Still trying to see what the best next semantic version?
An old repo without a decent CHANGELOG.md and THOUSANDS of commits?

**ShipJu CAN SOLVE IT!**

The project is born to make a simple thing: your releases more easier.

> Hey! Checkout this version [performance report](#performance)

# What it can do NOW

- Inspect Git Repos
- Create changelogs with the commits
- Suggest the next semantic version
- Make CHANGELOG.md's of the entire Git history

# What it WILL do

- Better semantic versioning sugestion
- Automate releases binaries creations
- Automate Git releases
- Abstracted Git commands

# Install it

You NEED:

- Python >= 3.12
- Pipx (Don't have it? [Install Pipx](https://github.com/kauanmezavila/install/blob/main/pipx/README.md))
- Optionals:
  - Make
  - Git

## One command install

```bash
git clone https://github.com/kauanmezavila/shipju && cd shipju && make install || pipx install .
```

## Quick install

Install the code

- If you have git, clone the repo

  ```bash
  git clone https://github.com/kauanmezavila/shipju
  ```

- If you don't have git, install the source:

  [_Install the .zip_](https://github.com/kauanmezavila/shipju/archive/refs/heads/main.zip)

Go to the folder

```bash
cd shipju
```

Install the global command

- If you have Make

  ```bash
  make install
  ```

- If you don't have Make

  ```bash
  pipx install .
  ```

# Performance

So, the code was quite >SLOW<, so i was looking into it and i found some thing...
The things that were most holding it were a LOT of regex recompiles, dict declarations
and redundant functions and thing on EVERY iteration of the code loops (a lot).

So i gentle asked ChatGPT to refactor those things on the code and take off the redundancies.

And here the results

| Comamand                     | v0.2.2   | v0.2.3 - Now | Diff  | Cause                                                                                             |
| ---------------------------- | -------- | ------------ | ----- | ------------------------------------------------------------------------------------------------- |
| backfill --folders --dry-run | 0,172 s  | 0,159 s      | 7,6%  | A invalid command on purpose, don't really know the cause, maybe the compilation is fast?         |
| backfill --folder --dry-run  | 12,072 s | 5,737 s      | 52,5% | `backfill` has a lot of loops iterations, don't needing to recompile regex on everyone is good    |
| backfill --dry-run           | 11,935 s | 5,695 s      | 52,3% | Same of the above, shows that the reading is equals but the writing is different and more complex |
| inspect                      | 1,658 s  | 1,632 s      | 1,6%  | Don't really changed a lot                                                                        |
| write                        | 1,614 s  | 1,742 s      | -7,9% | Irrelevant change                                                                                 |
| backfill                     | 9,991 s  | 9,614 s      | 3,8%  | The dry-run being more SLOWER than writing was strange, now is faster                             |
| backfill --folder            | 45,229 s | 40,929 s     | 9,5%  | Same of the above                                                                                 |

Summaryzing everything, everything is faster, but `backfill --dry-run` shows something cool:
constant caching + constant redundancie + constant recompiling can mess A LOT on your code.
