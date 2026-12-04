<div align="center">
  <h1>ShipJu</h1>
  <p>The Release Assistent</p>
  <p><b>v0.2.2: The differ classifier releaser</b></p>
</div>

# What it is

Tired of EVERY time needing to write ALL the changes on the changelog and it still a mess?
Still trying to see what the best next semantic version?
An old repo without a decent CHANGELOG.md and THOUSANDS of commits?

**ShipJu CAN SOLVE IT!**

The project is born to make a simple thing: your releases more easier.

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
