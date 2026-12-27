"""Ràng buộc trên trục thời gian rời rạc. Mỗi cạnh giữ mã dữ kiện đã tạo ra nó."""

from collections import defaultdict
from dataclasses import dataclass, field
from math import inf
from typing import Literal


def ordinal(year: int) -> int:
    """-1 là 1 TCN, 1 là 1 CN. Giữa hai mốc cách nhau đúng một năm."""
    if year == 0:
        raise ValueError("không có năm 0 trong cách ghi TCN/CN")
    return year if year > 0 else year + 1


def civil(number: int) -> int:
    return number if number > 0 else number - 1


@dataclass(frozen=True)
class Edge:
    # Đích trừ gốc không vượt quá limit. Chuỗi rỗng là mốc tham chiếu nội bộ.
    src: str
    dst: str
    limit: int
    via: str


@dataclass(frozen=True)
class Window:
    low: int | None
    high: int | None
    lower_refs: tuple[str, ...] = ()
    upper_refs: tuple[str, ...] = ()


@dataclass(frozen=True)
class Conflict:
    members: tuple[str, ...]
    refs: tuple[str, ...]


@dataclass
class Analysis:
    windows: dict[str, Window]
    conflicts: list[Conflict]
    # Lượng cộng vào giờ ghi của một đồng hồ để ra giờ thật. None là không có cận.
    offsets: dict[str, tuple[int | None, int | None]] = field(default_factory=dict)


def _relax(nodes, edges, *, all_origins=False):
    """Bellman–Ford. Lượt thứ |V| còn cải thiện nghĩa là có chu trình âm."""
    dist = {node: 0 if all_origins or not node else inf for node in nodes}
    pred = {}
    for _ in nodes:
        changed = None
        for edge in edges:
            value = dist[edge.src] + edge.limit
            if value < dist[edge.dst]:
                dist[edge.dst] = value
                pred[edge.dst] = edge
                changed = edge.dst
        if changed is None:
            return dist, pred, ()
    # Đi ngược đủ xa để bỏ phần đuôi ngoài chu trình.
    node = changed
    for _ in nodes:
        node = pred[node].src
    refs = []
    current = node
    while True:
        edge = pred[current]
        refs.append(edge.via)
        current = edge.src
        if current == node:
            return dist, pred, tuple(dict.fromkeys(reversed(refs)))


def _refs(pred, node):
    path = []
    while node in pred:
        edge = pred[node]
        path.append(edge.via)
        node = edge.src
    return tuple(dict.fromkeys(reversed(path)))


def solve(
    bounds: dict[str, tuple[int | None, int | None]],
    relations: list[tuple[str, str, str, int | tuple[int, int | None] | Literal["not_after"] | None]],
    *,
    clocks: dict[str, str] | None = None,
) -> Analysis:
    """k có thể là None (A < B), not_after (A ≤ B), số nguyên hoặc hai cận của B − A.

    clocks cho biết mốc nào đọc trên đồng hồ chưa rõ lệch. Mỗi đồng hồ là một gốc
    thời gian riêng, nên cả nhóm lệch cùng một lượng và vẫn chỉ cần tìm đường ngắn nhất.
    """
    adjacent = {key: set() for key in bounds}
    origins = {}
    for key, name in (clocks or {}).items():
        if key not in bounds:
            raise ValueError(f"đồng hồ {name} trỏ tới mốc chưa có")
        node = origins[key] = "\0" + name  # không trùng mã mốc nào
        adjacent.setdefault(node, set()).add(key)
        adjacent[key].add(node)
    edges = defaultdict(list)
    for key, (low, high) in bounds.items():
        if not key:
            raise ValueError("thiếu mã mốc")
        origin = origins.get(key, "")
        if low is not None:
            edges[key].append(Edge(key, origin, -ordinal(low), key))
        if high is not None:
            edges[key].append(Edge(origin, key, ordinal(high), key))
    for label, a, b, gap in relations:
        if a not in bounds or b not in bounds:
            raise ValueError(f"{label} trỏ tới mốc chưa có")
        adjacent[a].add(b)
        adjacent[b].add(a)
        if isinstance(gap, tuple):
            minimum, maximum = gap
            if minimum < 0 or (maximum is not None and maximum < minimum):
                raise ValueError(f"{label} có giới hạn khoảng cách không hợp lệ")
            edges[a].append(Edge(b, a, -minimum, label))
            if maximum is not None:
                edges[a].append(Edge(a, b, maximum, label))
        elif gap is None or gap == "not_after":
            edges[a].append(Edge(b, a, -1 if gap is None else 0, label))
        else:
            edges[a].append(Edge(b, a, -gap, label))
            edges[a].append(Edge(a, b, gap, label))
    # Không để gốc thời gian nối mọi nhóm với nhau. Một nhóm vô nghiệm
    # không được làm mất kết quả của các nhóm độc lập.
    result = Analysis({}, [])
    seen = set()
    for start in bounds:
        if start in seen:
            continue
        stack, group = [start], []
        while stack:
            key = stack.pop()
            if key not in seen:
                seen.add(key)
                group.append(key)
                stack.extend(adjacent[key] - seen)
        group.sort()
        nodes = ["", *group]
        arcs = [e for key in group for e in edges[key]]
        _, _, cycle = _relax(nodes, arcs, all_origins=True)
        if cycle:
            result.conflicts.append(Conflict(tuple(k for k in group if k in bounds), cycle))
            continue
        upper, up, _ = _relax(nodes, arcs)
        reverse = [Edge(e.dst, e.src, e.limit, e.via) for e in arcs]
        lower, down, _ = _relax(nodes, reverse)
        for key in group:
            if key not in bounds:
                result.offsets[key[1:]] = (-lower[key] if lower[key] != inf else None, upper[key] if upper[key] != inf else None)
                continue
            result.windows[key] = Window(
                civil(-lower[key]) if lower[key] != inf else None,
                civil(upper[key]) if upper[key] != inf else None,
                _refs(down, key), _refs(up, key),
            )
    return result
