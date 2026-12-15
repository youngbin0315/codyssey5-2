"""메모리에만 유지하는 커밋과 브랜치."""
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime

from algorithms import distances, merge_sort, shortest_path, topological


@dataclass(frozen=True)
class Commit:
    """생성 후 부모를 바꿀 수 없는 커밋 메타데이터."""
    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple[str, ...]


class Index:
    """작성자와 각 단어에 대해 커밋 해시를 생성 순서로 보관한다."""

    def __init__(self):
        self.authors = defaultdict(list)
        self.words = defaultdict(list)

    def add(self, commit):
        """같은 메시지에서 반복된 단어는 한 번만 등록한다."""
        self.authors[commit.author].append(commit.hash)
        for word in set(commit.message.lower().split()):
            self.words[word].append(commit.hash)

    def search(self, query):
        """여러 단어는 첫 목록의 순서를 보존하며 교집합을 구한다."""
        if query.startswith("--author="):
            name = query.removeprefix("--author=")
            if not name.strip():
                raise ValueError("Invalid args")
            return self.authors.get(name, [])
        if query.startswith("--"):
            raise ValueError("Invalid args")
        first, *rest = dict.fromkeys(query.lower().split())
        hits = self.words.get(first, [])
        for word in rest:
            if not hits:
                break
            allowed = set(self.words.get(word, []))
            hits = [h for h in hits if h in allowed]
        return hits


class Repository:
    """HEAD에는 브랜치 이름을, 브랜치에는 마지막 해시를 저장한다."""

    def __init__(self, user, next_id=1):
        self.user = user
        self.head = "main"
        self.branches = {"main": None}
        self.commits = {}
        self.children = {}
        self.index = Index()
        self.next_id = next_id

    def branch(self, name):
        """현재 위치만 복사하고 HEAD는 그대로 둔다."""
        if name in self.branches:
            raise ValueError(f"Branch already exists: {name}")
        self.branches[name] = self.branches[self.head]

    def switch(self, name):
        """존재하는 브랜치로만 이동한다."""
        if name not in self.branches:
            raise ValueError(f"Unknown branch: {name}")
        self.head = name

    def commit(self, message):
        """기존 노드만 부모로 연결하고 자식 목록과 두 색인을 함께 갱신한다."""
        parent = self.branches[self.head]
        h = f"{self.next_id:06x}"
        self.next_id += 1
        parents = (parent,) if parent else ()
        node = Commit(h, message, self.user, datetime.now().astimezone(), parents)
        self.commits[h] = node
        self.children[h] = []
        for p in parents:
            self.children[p].append(h)
        self.index.add(node)
        self.branches[self.head] = h
        return h

    def log(self, order=None):
        """기본 로그는 위상 순서, 옵션 로그는 생성 순서를 기준으로 안정 정렬한다."""
        if order is None:
            parents = {h: c.parents for h, c in self.commits.items()}
            return topological(parents, self.children)
        field = {"date": "timestamp", "author": "author"}[order]
        return merge_sort(list(self.commits), lambda h: getattr(self.commits[h], field))

    def require(self, h):
        if h not in self.commits:
            raise ValueError(f"Unknown commit: {h}")

    def neighbors(self, h):
        """PATH에서만 부모와 자식 양쪽을 허용한다."""
        yield from self.commits[h].parents
        yield from self.children[h]

    def path(self, a, b):
        self.require(a)
        self.require(b)
        return shortest_path(a, b, self.neighbors)

    def ancestors(self, h):
        """부모 방향 BFS 결과에서 자기 자신을 제외한다."""
        self.require(h)
        found = distances(h, lambda v: self.commits[v].parents)
        del found[h]
        return list(found)
