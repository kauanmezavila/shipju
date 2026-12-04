import argparse

from pathlib import Path

from .colors import *
from .engine import *
from .md import *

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
    banner()
    parser = argparse.ArgumentParser(
        description="ShipJu - The Release Assistent"
    )

    parser.add_argument(
        "-v", 
        "--version", 
        action="store_true", 
        help="Shows the version"   
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True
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
        help="Don't ignore nothing, disables the filter"
    )

    backfill_parser.add_argument(
        "-f", 
        "--folder", 
        action="store_true", 
        help="Organizes in folders besides a single file, good for large repos"
    )
    

    args = parser.parse_args()

    if args.command == "inspect":
        data = inspect_repository(Path(args.path).resolve())
        result = classify_commits(data["new_commits"])

        for category, items in result["groups"].items():

            if not items:
                continue

            print(f"\n{category.upper()}")

            for commit in items:
                print(f"- {commit['description']}")

        print(f"\n{BOLD}Recommended next version: {GREEN}{add_version(None if data["last_release"][0] == "None" else data["last_release"][0], result["bump"])}{RESET}")
        print(f"\n{DIM}To write the changelog, run: {YELLOW}shipju write {args.path}{RESET}")

    if args.command == "write":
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
            with open(Path(args.path).resolve() / "CHANGELOG.md", 'r', encoding='utf-8') as file:
                content = file.read()

        # Prevents that if the program don't find the CHANGELOG.md file, it will create a new one without overwriting any existing file.
        except:
            content = ""
            name = "CHANGELOG-safe.md"

        write_md(Path(args.path).resolve() / name, create_changelog(add_version(None if data["last_release"][0] == "None" else data["last_release"][0], result["bump"]), content, data["new_commits"], data["n_new_commits"], data["report"]))

    if args.command == "backfill":
        content_cache = ""
        n_content_cache = 0

        def state_folders(use, value):
            if use:
                return fr"""- Created folders: {GREEN}{value}{RESET}
{DIM}  \[Valid versions]{RESET}"""
            else:
                return ""

        if not args.dry_run:
            state = " and writing"
            state2 = "writed"

        else:
            state = ""
            state2 = "readed"

        print(f"{YELLOW}Starting to read all git commits...{RESET}")
        data =  group_commits_by_release(args.path)

        print(f"\nFiltering{state}...")

        n_folders = 0

        n_releases = 0
        n_valid = 0
        n_inblank = 0
        for release_name, release_data in data.items():
            n_releases += 1

            # Logic for ignoring or not unreleased
            if args.no_ignore:
                    run = True

            else:
                if release_name != "unreleased":
                    run = True
                else:
                    run = False

            if run == True:
                n_valid += 1

                # Logic for ignoring or not 0 commits
                if args.no_ignore:
                    run = True

                else:
                    if len(release_data["commits"]) > 0:
                        run = True
                    else:
                        run = False
                        n_inblank += 1

                if run:
                    for category, items in release_data["report"]["groups"].items():
                        if not items:
                            continue
            
                    name = "CHANGELOG.md"
                    file_path = Path(args.path).resolve() / name
                    if file_path.is_file():
                        with open(Path(args.path).resolve() / "CHANGELOG.md", 'r', encoding='utf-8') as file:
                            content = file.read()

                    else:
                        file_path = Path(args.path).resolve() / "CHANGELOG-safe.md"
                        if file_path.is_file():
                            with open(Path(args.path).resolve() / "CHANGELOG-safe.md", 'r', encoding='utf-8') as file:
                                content = file.read()

                        else:
                            content = ""

                    if not args.dry_run:
                        write_md(Path(args.path).resolve() / "CHANGELOG-safe.md", create_changelog(release_name, content, release_data["commits"], len(release_data["commits"]), release_data["report"]))

                    if not args.dry_run and args.folder:
                        Path(Path(args.path).resolve() / "releases" / release_name).mkdir(parents=True, exist_ok=True)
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
{DIM}  \[All iterations]{RESET}
- Ignored: {BRIGHT_RED}{n_inblank + (n_releases - n_valid)}{RESET}
{DIM}  \[0 commits, unreleased]{RESET}
- {state2.capitalize()}: {GREEN}{n_valid - n_inblank}{RESET}
{DIM}  \[Valid versions]{RESET}
{state_folders(args.folder, n_folders + 1)}
""")
        if args.dry_run and not args.folder:
            print(f"{BOLD}Expected lines to write: {GREEN}{n_content_cache * 2}{RESET}")
        
        if args.dry_run and args.folder:
            print(f"{BOLD}Expected folders + files: {GREEN}{n_folders + 1 + (n_valid - n_inblank)}{RESET}")
