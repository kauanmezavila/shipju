import re

from pathlib import Path
from collections.abc import Sequence
from git import Repo, InvalidGitRepositoryError

from .colors import *

# ============================================================================
# In past commits you can see the past code, it was a performatic mess
# (like REGEX being recompiled a LOT of times), so this way it can work better
# ============================================================================

COMMIT_ALIASES = {
    "feat": "feat",
    "feature": "feat",
    "fix": "fix",
    "bug": "fix",
    "bugfix": "fix",
    "hotfix": "fix",
    "docs": "docs",
    "doc": "docs",
    "documentation": "docs",
    "perf": "perf",
    "performance": "perf",
    "refactor": "refactor",
    "test": "test",
    "tests": "test",
    "build": "build",
    "deps": "build",
    "dependency": "build",
    "dependencies": "build",
    "ci": "ci",
    "style": "style",
    "revert": "revert",
    "chore": "chore",
    "maintenance": "chore",
    "security": "security",
    "sec": "security",
    "merge": "merge",
}


COMMIT_LABELS = {
    "feat": "feature",
    "fix": "bug fix",
    "docs": "documentation",
    "perf": "performance",
    "refactor": "refactoring",
    "test": "test",
    "build": "build",
    "ci": "continuous integration",
    "style": "style",
    "revert": "revert",
    "chore": "maintenance",
    "security": "security",
    "merge": "merge",
    "other": "uncategorized",
}


COMMIT_GROUP_NAMES = {
    "feat": "features",
    "fix": "bug_fixes",
    "docs": "documentation",
    "perf": "performance",
    "refactor": "refactoring",
    "test": "tests",
    "build": "build",
    "ci": "ci",
    "style": "style",
    "revert": "reverts",
    "chore": "maintenance",
    "security": "security",
    "merge": "merges",
    "other": "other",
}


BUMP_PRIORITY = {"patch": 1, "minor": 2, "major": 3}


CONVENTIONAL_PATTERN = re.compile(
    r"^(?P<type>[a-z][a-z0-9-]*)"
    r"(?:\((?P<scope>[^()\r\n]+)\))?"
    r"(?P<breaking>!)?:\s*"
    r"(?P<description>.+)$",
    re.IGNORECASE,
)


BRACKET_PATTERN = re.compile(
    r"^\[(?P<type>[a-z][a-z0-9-]*)\]\s*(?P<description>.+)$", re.IGNORECASE
)


BREAKING_PATTERN = re.compile(r"(?im)^\s*BREAKING(?:[\s-]+CHANGE)?\s*:")


VERSION_NUMBERS_PATTERN = re.compile(r"\d+")


RELEASE_TAG_PATTERN = re.compile(r"v?\d+\.\d+\.\d+")


SEMVER_PATTERN = re.compile(
    r"^(?P<prefix>[vV]?)"
    r"(?P<major>0|[1-9]\d*)\."
    r"(?P<minor>0|[1-9]\d*)\."
    r"(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<prerelease>(?:0|[1-9]\d*|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*)(?:\.(?:0|[1-9]\d*|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*))*))?"
    r"(?:\+(?P<build>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)


HEURISTIC_PATTERNS = (
    (
        "security",
        re.compile(
            r"^(?:security\b|segurança\b|corrige vulnerabilidade\b|"
            r"fix(?:es|ed)? security\b|fix(?:es|ed)? vulnerability\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "revert",
        re.compile(r"^(?:revert(?:ed)?\b|reverte(?:r|u|ndo)?\b)", re.IGNORECASE),
    ),
    ("merge", re.compile(r"^merge\b", re.IGNORECASE)),
    (
        "docs",
        re.compile(
            r"^(?:docs?\b|documenta(?:ção|r)\b|"
            r"atualiza(?:r)? documentação\b|readme\b|manual\b|guia\b|"
            r"update (?:the )?docs?\b|write docs?\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "test",
        re.compile(
            r"^(?:test(?:s|ing)?\b|add tests?\b|"
            r"adiciona testes?\b|cria testes?\b|cobertura de testes\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "perf",
        re.compile(
            r"^(?:perf\b|performance\b|"
            r"optim(?:ize|izes|ized|izing|ization)\b|"
            r"optimise\b|otimiza(?:r|ndo|do)?\b|"
            r"melhora performance\b|improve performance\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "refactor",
        re.compile(
            r"^(?:refactor(?:ing|ed)?\b|"
            r"refatora(?:r|ndo|do)?\b|reestrutura(?:r|ndo|do)?\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "fix",
        re.compile(
            r"^(?:fix(?:es|ed|ing)?\b|hotfix\b|bugfix\b|"
            r"corrige(?:r|ndo|do)?\b|conserta(?:r|ndo|do)?\b|"
            r"resolve(?:s|d)?\b|resolves\b|soluciona(?:r|ndo|do)?\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "feat",
        re.compile(
            r"^(?:add(?:s|ed|ing)?\b|implement(?:s|ed|ing)?\b|"
            r"create(?:s|d|ing)?\b|introduz(?:ir|indo|ido)?\b|"
            r"adiciona(?:r|ndo|do)?\b|cria(?:r|ndo|do)?\b|"
            r"implementa(?:r|ndo|do)?\b|"
            r"new feature\b|nova funcionalidade\b|"
            r"support for\b|suporte a\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "ci",
        re.compile(
            r"^(?:ci\b|pipeline\b|workflow\b|"
            r"github actions\b|continuous integration\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "build",
        re.compile(
            r"^(?:build\b|deps?\b|dependencies\b|"
            r"dependências\b|atualiza dependências\b|"
            r"upgrade dependencies\b|update dependencies\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "style",
        re.compile(
            r"^(?:style\b|format(?:ting)?\b|lint\b|"
            r"formata(?:r|ndo|do)?\b|ajusta formatação\b)",
            re.IGNORECASE,
        ),
    ),
    (
        "chore",
        re.compile(
            r"^(?:chore\b|maintenance\b|manutenção\b|"
            r"cleanup\b|limpeza\b|atualiza configuração\b)",
            re.IGNORECASE,
        ),
    ),
)


def _serialize_git_commit(commit, author_key="author") -> dict:
    return {
        "hash": commit.hexsha,
        author_key: commit.author.name,
        "date": str(commit.committed_datetime),
        "message": commit.message.strip(),
    }


def classify_commits(commits: Sequence[object]) -> dict:
    groups = {name: [] for name in COMMIT_GROUP_NAMES.values()}
    classified_commits = []

    for commit in commits:
        if isinstance(commit, dict):
            item = commit.copy()

        else:
            author = getattr(commit, "author", None)
            committed_datetime = getattr(commit, "committed_datetime", None)

            item = {
                "hash": getattr(commit, "hexsha", None),
                "author": getattr(author, "name", None),
                "date": (str(committed_datetime) if committed_datetime else None),
                "message": getattr(commit, "message", str(commit)).strip(),
            }

        if not item.get("author"):
            item["author"] = item.get("autor")

        item.setdefault("hash", None)
        item.setdefault("author", None)
        item.setdefault("date", None)
        item.setdefault("message", "")

        message = str(item.get("message") or "").strip()
        lines = message.splitlines()

        subject = lines[0].strip() if lines else ""
        body = "\n".join(lines[1:])

        commit_type = None
        scope = None
        description = subject
        confidence = 0.0
        classified_by = "fallback"

        breaking = bool(BREAKING_PATTERN.search(body))

        match = CONVENTIONAL_PATTERN.match(subject)

        if match:
            raw_type = match.group("type").lower()
            normalized_type = COMMIT_ALIASES.get(raw_type)

            if normalized_type:
                commit_type = normalized_type
                scope = match.group("scope")
                description = match.group("description")
                breaking = breaking or bool(match.group("breaking"))
                confidence = 0.99
                classified_by = "conventional"

        if not commit_type:
            match = BRACKET_PATTERN.match(subject)

            if match:
                raw_type = match.group("type").lower()
                normalized_type = COMMIT_ALIASES.get(raw_type)

                if normalized_type:
                    commit_type = normalized_type
                    description = match.group("description")
                    confidence = 0.96
                    classified_by = "bracket-prefix"

        if not commit_type:
            for category, pattern in HEURISTIC_PATTERNS:
                if pattern.search(subject):
                    commit_type = category
                    confidence = 0.85
                    classified_by = "heuristic"
                    break

        if not commit_type:
            commit_type = "other"
            confidence = 0.0

        if breaking:
            semver = "major"

        elif commit_type == "feat":
            semver = "minor"

        elif commit_type in ("fix", "perf"):
            semver = "patch"

        else:
            semver = None

        item.update(
            {
                "type": commit_type,
                "category": COMMIT_LABELS[commit_type],
                "scope": scope,
                "description": description,
                "breaking": breaking,
                "semver": semver,
                "confidence": confidence,
                "classified_by": classified_by,
            }
        )

        classified_commits.append(item)

        group = COMMIT_GROUP_NAMES[commit_type]

        groups[group].append(item)

    summary = {
        "total": len(classified_commits),
        "classified": sum(1 for c in classified_commits if c["type"] != "other"),
        "uncategorized": len(groups["other"]),
        "breaking_changes": sum(1 for c in classified_commits if c["breaking"]),
        "groups": {name: len(items) for name, items in groups.items()},
    }

    bump = max(
        (
            commit["semver"]
            for commit in classified_commits
            if commit["semver"] is not None
        ),
        key=lambda semver: BUMP_PRIORITY[semver],
        default=None,
    )

    return {
        "summary": summary,
        "groups": groups,
        "commits": classified_commits,
        "bump": bump,
    }


def extract_version(version: str) -> list[int]:
    numbers = [int(n) for n in VERSION_NUMBERS_PATTERN.findall(str(version))]

    return (numbers + [0, 0, 0])[:3]


def get_latest_release(tags):
    valid_tags = [tag for tag in tags if RELEASE_TAG_PATTERN.fullmatch(tag[0])]

    if not valid_tags:
        return None

    return max(valid_tags, key=lambda tag: tuple(extract_version(tag[0])))


def add_version(version: str | None, bump: str | None) -> str:
    if version is None:
        version = "v0.0.0"

    version = version.strip()

    if bump is None:
        return version

    match = SEMVER_PATTERN.fullmatch(version)

    if not match:
        raise ValueError(f"Invalid Semantic Version: {version}")

    prefix = match.group("prefix")

    major = int(match.group("major"))
    minor = int(match.group("minor"))
    patch = int(match.group("patch"))

    if bump == "major":
        major += 1
        minor = 0
        patch = 0

    elif bump == "minor":
        minor += 1
        patch = 0

    elif bump == "patch":
        patch += 1

    else:
        raise ValueError(f"Invalid bump: {bump}")

    return f"{prefix}{major}.{minor}.{patch}"


def get_commits_after_release(repo, release):
    if not release or not release[1]:
        return list(repo.iter_commits())

    commits = []
    release_hash = release[1]

    for commit in repo.iter_commits(f"{release_hash}..HEAD"):
        commits.append(_serialize_git_commit(commit))

    return commits


def group_commits_by_release(path):
    tags = []
    repo = Repo(path)

    for tag in repo.tags:
        if SEMVER_PATTERN.fullmatch(tag.name):
            tags.append(
                {
                    "name": tag.name,
                    "hash": tag.commit.hexsha,
                    "commit": tag.commit,
                    "version": extract_version(tag.name),
                }
            )

    tags.sort(key=lambda t: tuple(t["version"]))

    result = {}

    previous_commit = None

    for tag in tags:
        release_name = tag["name"]
        release_commit = tag["commit"]

        if previous_commit is None:
            commits = list(repo.iter_commits(release_commit.hexsha))

        else:
            commits = list(
                repo.iter_commits(f"{previous_commit.hexsha}..{release_commit.hexsha}")
            )

        result[release_name] = {
            "version": release_name,
            "hash": release_commit.hexsha,
            "date": str(release_commit.committed_datetime),
            "commits": [_serialize_git_commit(commit) for commit in commits],
            "report": classify_commits(commits),
        }

        previous_commit = release_commit

    if tags:
        last_tag = tags[-1]
        unreleased_commits = list(
            repo.iter_commits(f"{last_tag['commit'].hexsha}..HEAD")
        )

    else:
        unreleased_commits = list(repo.iter_commits())

    result["unreleased"] = {
        "version": None,
        "hash": None,
        "date": None,
        "commits": [_serialize_git_commit(commit) for commit in unreleased_commits],
        "report": classify_commits(unreleased_commits),
    }

    return result


def inspect_repository(path):
    commits = []
    tags = []
    new_commits = []
    last_release = [None, ""]

    try:

        repo = Repo(path)

        for tag in repo.tags:
            tags.append([tag.name, tag.commit.hexsha])

        last_release = get_latest_release(tags) or [None, ""]
        new_commits = get_commits_after_release(repo, last_release)

        print(
            f"\n{BOLD}Repo:         {RESET}{GREEN}{str(Path(path).resolve()).split('/')[-1]}{RESET}"
        )

        print(f"{BOLD}Branch:       {RESET}{GREEN}{repo.active_branch.name}{RESET}")
        print(f"{BOLD}Last Release: {RESET}{GREEN}{last_release[0]}{RESET}")
        print(f"{BOLD}Last commit:  {RESET}{GREEN}{repo.head.commit.hexsha[:8]}{RESET}")
        print(f"{BOLD}Git Dir:      {RESET}{GREEN}{repo.git_dir}{RESET}")

        print(f"\n{BOLD}Last Commits{RESET}\n{'=' * 60}")

        for commit in repo.iter_commits():
            commits.append(_serialize_git_commit(commit, author_key="autor"))

            if len(commits) < 10:
                print(
                    f"""- {commit.hexsha[:8]} {DIM}({commit.author.name}){RESET}
    - {commit.message.strip()}
    - {DIM}{str(commit.committed_datetime)}{RESET}
"""
                )
        else:
            if len(tags) > 10:
                print(rf"\ And more {len(commits) - 10}")

        print(f"\n{BOLD}Tags{RESET}\n{'=' * 60}")

        biggest = 0
        tags.reverse()
        for tag in tags:
            if len(tag[0]) + len(tag[1]) > biggest:
                biggest = len(tag[0]) + len(tag[1][:8])

        i = 0
        for tag in tags:
            if i <= 10:
                i += 1
                padding = (
                    " " + " " * (biggest - len(tag[0]))
                    if len(tag[0]) <= biggest
                    else ""
                )
                print(f"- {tag[0]} {padding} " f"{DIM}({tag[-1][:8]}){RESET}")

        else:
            if len(tags) > 10:
                print(rf"\ And more {len(tags) - 10}")

    except InvalidGitRepositoryError:
        print("Error: dir ins't a Git repo.")

    except Exception as e:
        print(f"Error: {e}")

    return {
        "commits": commits,
        "tags": tags,
        "new_commits": new_commits,
        "n_new_commits": len(new_commits),
        "last_release": last_release,
        "report": classify_commits(new_commits),
    }
