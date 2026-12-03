import argparse

from pathlib import Path

from .colors import *
from .engine import *
from .md import *

def main():
    parser = argparse.ArgumentParser(
        description="ShipJu - The Release Assistent"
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

        print(f"\n{BOLD}Recommended next version: {GREEN}{add_version(data["last_release"][0], result["bump"])}{RESET}")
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

        write_md(Path(args.path).resolve() / name, create_changelog(add_version(data["last_release"][0], result["bump"]), content, data["new_commits"], data["n_new_commits"], data["report"]))
