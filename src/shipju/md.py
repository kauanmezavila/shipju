def create_changelog(version, precontent, commits, number_newcommits, report):
    commits_report = {}

    for group, commits in report["groups"].items():
        commits_report[group] = [
            "\n".join(
                f"""- **{commit["hash"][:8]}** (*{commit["author"]}*)\n    - {commit["message"].replace('\n', '\n>      ')}\n    - {commit["date"]}\n"""
                for commit in commits
            )
        ]

    delete_groups = []
    for group, commits in commits_report.items():
        if len("".join(commits)) < 1:
            delete_groups.append(group)

    for group in delete_groups:
        commits_report.pop(group, None)

    report_string = "\n\n".join(
        f"### {group.replace('_', ' ').title()}\n{" ".join(commits)}"
        for group, commits in commits_report.items()
    )

    changelog = f"""# {version}

## Summary

- Categorized commits: 
    - **{report["summary"]["classified"]}**

- Uncategorized:
    - **{report["summary"]["uncategorized"]}**

- Breaking Changes:
    - **{report["summary"]["breaking_changes"]}**

## Version commits ({number_newcommits})

{report_string}

{precontent}"""
    return changelog


def write_md(name, content):
    with open(name, "w", encoding="utf-8") as file:
        file.write(content)
