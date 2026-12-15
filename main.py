"""Mini Git 대화형 명령 처리기."""
import shlex

from repository import Repository


def format_commits(repo, hashes):
    """로그, 조상, 검색에 동일한 출력 형식을 사용한다."""
    rows = []
    for h in hashes:
        c = repo.commits[h]
        rows.append(f"{h} | {c.author} | {c.timestamp.isoformat()} | {c.message}")
    return "\n".join(rows) or "No commits"


class Session:
    """한 번 실행하는 동안 INIT을 반복해도 해시 카운터는 유지한다."""

    def __init__(self):
        self.repo = None

    def execute(self, line):
        """빈 문자열은 무출력, None은 종료를 의미한다."""
        try:
            parts = shlex.split(line)
        except ValueError:
            return "Invalid args"
        if not parts:
            return ""
        command, *args = parts
        if any(not arg.strip() for arg in args):
            return "Invalid args"
        repo = self.repo
        try:
            match [command.lower(), *args]:
                case ["exit" | "quit"]:
                    return None
                case ["init", user]:
                    self.repo = Repository(user, repo.next_id if repo else 1)
                    return f"Initialized repository.\nCurrent branch: main\nCurrent user: {user}"
                case _ if repo is None:
                    return "Run INIT first"
                case ["branch", name]:
                    repo.branch(name)
                    return f"Created branch: {name}"
                case ["switch", name]:
                    repo.switch(name)
                    return f"Switched to branch: {name}"
                case ["commit", message]:
                    return f"[{repo.head} {repo.commit(message)}] {message}"
                case ["log"]:
                    return format_commits(repo, repo.log())
                case ["log", "--sort-by=date" | "--sort-by=author" as option]:
                    return format_commits(repo, repo.log(option.split("=")[1]))
                case ["path", a, b]:
                    path = repo.path(a, b)
                    return "->".join(path) or "No path"
                case ["ancestors", h]:
                    return format_commits(repo, repo.ancestors(h))
                case ["search", query]:
                    return format_commits(repo, repo.index.search(query))
                case _:
                    return "Invalid args"
        except ValueError as error:
            return str(error)


def main():
    """표준 입력이 끝나거나 종료 명령을 받으면 반복을 멈춘다."""
    session = Session()
    while True:
        try:
            output = session.execute(input("mini-git> "))
        except (EOFError, KeyboardInterrupt):
            break
        if output is None:
            break
        if output:
            print(output)
    print("Bye.")


if __name__ == "__main__":
    main()
