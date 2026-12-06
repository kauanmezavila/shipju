import argparse

from pathlib import Path

from .colors import *
from .engine import *
from .md import *

import subprocess, json

def pipx_metadata(package: str) -> dict:
    result = subprocess.run(
        ["pipx", "list", "--json"],
        capture_output=True, text=True, check=True
    )
    data = json.loads(result.stdout)
    return data["venvs"][package]["metadata"]["main_package"]

# Default banner
#           _____ _     _            _       
# ______   / ____| |   (_)          | |      
#       | | (___ | |__  _ _ __      | |_   _ 
#     __|__\___ \| '_ \| | '_ \ _   | | | | |
#    |     _|__) | | | | | |_) | |__| | |_| |
# ___|    |_____/|_| |_|_| .__/ \____/ \__,_|
#    |______|            | |                 
#                        |_|  
def banner():
    print(fr"""
{WHITE + BOLD}          _____ _     _            {BRIGHT_BLUE}_       
{BRIGHT_BLUE + BOLD}______ {RESET + WHITE + BOLD}  / ____| |   (_)          {BRIGHT_BLUE}| |      
{BRIGHT_BLUE + BG_BRIGHT_BLUE + BOLD}|     |{RESET + WHITE + BOLD} | (___ | |__  _ _ __      {BRIGHT_BLUE}| |{BRIGHT_RED}_   _ 
{BRIGHT_BLUE + BG_BRIGHT_BLUE + BOLD}|   __|{RESET + BOLD}__{WHITE}\___ \| '_ \| | '_ \ {BRIGHT_BLUE}_   | |{BRIGHT_RED} | | |
{BRIGHT_BLUE + BG_BRIGHT_BLUE + BOLD}|  |{BRIGHT_RED + BG_BRIGHT_RED}     {WHITE}_{BRIGHT_RED}|{RESET + WHITE + BOLD}__) | | | | | |_) {BRIGHT_BLUE}| |__| |{BRIGHT_RED} |_| |
{BRIGHT_BLUE + BG_BRIGHT_BLUE + BOLD}|__|{BRIGHT_RED + BG_BRIGHT_RED}    {RESET + WHITE + BOLD}|_____/|_| |_|_| .__/{BRIGHT_BLUE} \____/{BRIGHT_RED} \__,_|
   {BRIGHT_RED + BG_BRIGHT_RED + BOLD}|______|{RESET + WHITE + BOLD}            | |                 
                       |_|{RESET}
{gradient("============================================", (0, 0, 255), (255, 0, 0), bright=True)}
> The Release Assistant, by {gradient("Kauan M.", (0, 0, 255), (255, 0, 0), bright=True)}
{DIM}> {gradient("[https://github.com/kauanmezavila/shipju]", (0, 0, 255), (255, 0, 0), bright=True)}{DIM}{RESET}
""")    


def main():
    parser = argparse.ArgumentParser(
        description="ShipJu - The Release Assistant"
    )

    parser.add_argument(
        "-v",
        "--version",
        action="store_true",
        help="Shows the version"
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=False
    )

    inspect_parser = subparsers.add_parser(
        "inspect",
        help="Inspect a Git Repo"
    )

    inspect_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="The path of the Git Repo"
    )

    write_parser = subparsers.add_parser(
        "write",
        help="Write the changelog"
    )

    write_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="The path of the Git Repo"
    )

    backfill_parser = subparsers.add_parser(
        "backfill",
        help="Backfill release information"
    )

    backfill_parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="The path of the Git Repo"
    )

    backfill_parser.add_argument(
        "-d",
        "--dry-run",
        action="store_true",
        help="Run without writing"
    )

    backfill_parser.add_argument(
        "-n",
        "--no-ignore",
        action="store_true",
        help="Don't ignore anything, disables the filter"
    )

    backfill_parser.add_argument(
        "-f",
        "--folder",
        action="store_true",
        help="Organizes in folders besides a single file, good for large repos"
    )

    # UTILS
    utils_parser = subparsers.add_parser(
        "utils",
        help="Utilities for you"
    )

    utils_subparsers = utils_parser.add_subparsers(
        dest="utils_command",
        required=True
    )

    # UTILS GIT
    git_parser = utils_subparsers.add_parser(
        "git",
        help="Git utility functions"
    )

    git_subparsers = git_parser.add_subparsers(
        dest="git_command",
        required=True
    )

    # Git commands list
    list_parser = git_subparsers.add_parser(
        "list",
        help="List repository branches"
    )

    args = parser.parse_args()

    if args.version:
        info = pipx_metadata("shipju")
        print(gradient("ShipJu", (255, 0,0), (0, 0, 255)), info["package_version"])
        return

    banner()

    if args.command == "inspect":
        data = inspect_repository(Path(args.path).resolve())
        result = classify_commits(data["new_commits"])

        for category, items in result["groups"].items():
            if not items:
                continue

            print(f"\n{category.upper()}")

            for commit in items:
                print(f"- {commit['description']}")

        print(f"\n{BOLD}Recommended next version: {GREEN}{add_version(None if data['last_release'][0] == 'None' else data['last_release'][0], result['bump'])}{RESET}")
        print(f"\n{DIM}To write the changelog, run: {YELLOW}shipju write {args.path}{RESET}")

    elif args.command == "write":
        data = inspect_repository(Path(args.path).resolve())
        result = classify_commits(data["new_commits"])

        for category, items in result["groups"].items():

            if not items:
                continue

            print(f"\n{category.upper()}")

            for commit in items:
                print(f"- {commit['description']}")

        name = "CHANGELOG.md"
        try:
            with open(Path(args.path).resolve() / "CHANGELOG.md", "r", encoding="utf-8") as file:
                content = file.read()

        except FileNotFoundError:
            content = ""
            name = "CHANGELOG-safe.md"

        write_md(Path(args.path).resolve() / name, create_changelog(add_version(None if data["last_release"][0] == "None" else data["last_release"][0], result["bump"]), content, data["new_commits"], data["n_new_commits"], data["report"]))

    elif args.command == "backfill":
        content_cache = ""
        n_content_cache = 0

        def state_folders(use, value):
            if use:
                return fr"""- Created folders: {GREEN}{value}{RESET}
{DIM}  [Valid versions]{RESET}"""
            return ""

        if not args.dry_run:
            state = " and writing"
            state2 = "writed"

        else:
            state = ""
            state2 = "readed"

        print(f"{YELLOW}Starting to read all git commits...{RESET}")

        data = group_commits_by_release(args.path)

        print(f"\nFiltering{state}...")

        n_folders = 0

        n_releases = 0
        n_valid = 0
        n_inblank = 0
        for release_name, release_data in data.items():
            n_releases += 1

            # Ignore unreleased
            if args.no_ignore:
                run = True
            else:
                run = release_name != "unreleased"

            if run:
                n_valid += 1

                # Ignore empty releases
                if args.no_ignore:
                    run = True
                else:
                    run = len(release_data["commits"]) > 0

                    if not run:
                        n_inblank += 1

                if run:
                    for category, items in release_data["report"]["groups"].items():
                        if not items:
                            continue

                    name = "CHANGELOG.md"
                    file_path = Path(args.path).resolve() / name
                    if file_path.is_file():
                        with open(file_path, "r", encoding="utf-8") as file:
                            content = file.read()

                    else:
                        file_path = Path(args.path).resolve() / "CHANGELOG-safe.md"
                        if file_path.is_file():
                            with open(file_path, "r", encoding="utf-8") as file:
                                content = file.read()

                        else:
                            content = ""

                    if not args.dry_run:
                        write_md(Path(args.path).resolve() / "CHANGELOG-safe.md", create_changelog(release_name, content, release_data["commits"], len(release_data["commits"]), release_data["report"]))

                    if not args.dry_run and args.folder:
                        Path(Path(args.path).resolve() / "releases"/ release_name).mkdir(parents=True, exist_ok=True)
                        n_folders += 1
                        write_md(Path(args.path).resolve() / "releases" / release_name / "CHANGELOG-safe.md", create_changelog(release_name, content, release_data["commits"], len(release_data["commits"]), release_data["report"]))
                    else:
                        if not args.folder:
                            content_cache += create_changelog(release_name, content_cache, release_data["commits"], len(release_data["commits"]), release_data["report"])
                            n_content_cache += len(content_cache.splitlines())
                            content_cache = ""
                        else:
                            n_folders += 1
        print(f"\n{GREEN}Backfilling concluded!{RESET}")
        print(fr"""Some stats of what was {GREEN}{state2}{RESET} and what was {BRIGHT_RED}not{RESET}:
- Identified releases: {YELLOW}{n_releases}{RESET}
{DIM}  [All iterations]{RESET}
- Ignored: {BRIGHT_RED}{n_inblank + (n_releases - n_valid)}{RESET}
{DIM}  [0 commits, unreleased]{RESET}
- {state2.capitalize()}: {GREEN}{n_valid - n_inblank}{RESET}
{DIM}  [Valid versions]{RESET}
{state_folders(args.folder, n_folders + 1)}
""")
        if args.dry_run and not args.folder:
            print(f"{BOLD}Expected lines to write: {GREEN}{n_content_cache * 2}{RESET}")
        if args.dry_run and args.folder:
            print(f"{BOLD}Expected folders + files: {GREEN}{n_folders + 1 + (n_valid - n_inblank)}{RESET}")

    elif args.command == "utils":

        if args.utils_command == "git":
            if args.git_command == "list":
                print(fr"""
{BOLD}Git releases/tags cheatsheet{RESET}
{BOLD}- Tags creation:{RESET}
    - {UNDERLINE}Create light tag on the actual commit:{RESET}
        {GREEN}git tag v1.0.0{RESET}

    - {UNDERLINE}Create a tag with annotation:{RESET}
        {GREEN}git tag -a v1.0.0 -m "Release version 1.0.0"{RESET}

    - {UNDERLINE}Create a tag with signature (requires a GPG key):{RESET}
        {GREEN}git tag -s v1.0.0 -m "Signed"{RESET}

    - {UNDERLINE}Create a tag on a specific commit (using hash):{RESET}
        {GREEN}git tag -a v1.0.0 <commit-hash>{RESET}

{BOLD}- Tag excluding:{RESET}
    - {UNDERLINE}Exclude local tag:{RESET}
        {GREEN}git tag -d v1.0.0{RESET}

    - {UNDERLINE}Exclude remote tag:{RESET}
        {GREEN}git push origin --delete v1.0.0{RESET}

{BOLD}- Visualization and inspection:{RESET}
    - {UNDERLINE}List all tags:{RESET}
        {GREEN}git tag{RESET}

    - {UNDERLINE}List tags with a filter (ex: all ones that starts with "v1"):{RESET}
        {GREEN}git tag -l "v1.*"{RESET}

    - {UNDERLINE}See details about a specific tag (metadata and commits):{RESET}
        {GREEN}git show v1.0.0{RESET}

    - {UNDERLINE}Tag checkout (in detached HEAD mode or creating a branch):{RESET}
        {GREEN}git checkout v1.0.0{RESET}
        {GREEN}git checkout -b feature-branch v1.0.0{RESET}
        {DIM}\[to create a branch with a tag]{RESET}

{BOLD}- Remote sync{RESET}
    Tags are not automaticaly sended with git push

    - {UNDERLINE}Send a specific tag to the remote:{RESET}
        {GREEN}git push origin v1.0.0{RESET}

    - {UNDERLINE}Send ALL local tags to the remote:{RESET}
        {GREEN}git push origin --tags{RESET}
""")