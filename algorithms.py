"""커밋 객체에 의존하지 않는 정렬 및 그래프 탐색."""
from collections import deque


def merge_sort(items, key):
    """동률이면 먼저 입력된 왼쪽 원소를 먼저 꺼낸다."""
    if len(items) < 2:
        return items[:]
    mid = len(items) // 2
    left = merge_sort(items[:mid], key)
    right = merge_sort(items[mid:], key)
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def distances(start, neighbors):
    """BFS 최초 방문 순서와 최단 거리를 하나의 딕셔너리에 기록한다."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for nxt in neighbors(node):
            if nxt not in dist:
                dist[nxt] = dist[node] + 1
                queue.append(nxt)
    return dist


def shortest_path(start, end, neighbors):
    """무방향 그래프에서 남은 거리가 1씩 줄어드는 경로만 고려한다."""
    dist = distances(end, neighbors)
    if start not in dist:
        return []
    path = [start]
    while path[-1] != end:
        node = path[-1]
        # 해시는 16진수이므로 접두사가 같으면 구분자 '-'가 숫자보다 앞선다.
        choices = (v for v in neighbors(node) if dist[v] == dist[node] - 1)
        path.append(min(choices))
    return path


def topological(parents, children):
    """미처 출력하지 못한 부모 수가 0이 되면 FIFO 큐에 넣는다."""
    pending = {v: len(ps) for v, ps in parents.items()}
    ready = deque(v for v in pending if pending[v] == 0)
    result = []
    while ready:
        node = ready.popleft()
        result.append(node)
        for child in children[node]:
            pending[child] -= 1
            if pending[child] == 0:
                ready.append(child)
    if len(result) != len(pending):
        raise ValueError("Cycle detected")
    return result
