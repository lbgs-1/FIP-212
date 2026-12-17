"""W14 研讨课二 项目 B：Dijkstra 最短路径（交通网，边权 = 分钟）。

下面的 dijkstra() 是按任务单 Prompt 写的版本（Vibe Coding：给出 Prompt → 生成 →
逐项验证），松弛与懒删除都在注释里标出。
"""

import heapq

INF = float('inf')


def dijkstra(graph, start):
    dist = {v: INF for v in graph}
    parent = {v: None for v in graph}
    dist[start] = 0
    heap = [(0, start)]
    finalized = set()
    while heap:
        d, u = heapq.heappop(heap)
        # 懒删除：u 已经定型过，堆里这条是旧的，跳过
        if u in finalized:
            continue
        finalized.add(u)
        for v, w in graph[u].items():
            # 松弛：经过 u 到 v 更近，就更新 dist 和 parent
            if d + w < dist[v]:
                dist[v] = d + w
                parent[v] = u
                heapq.heappush(heap, (dist[v], v))
    return dist, parent


def build_graph():
    """无向交通网：边权 = 分钟，每条边两侧都存。"""
    edges = [
        ('S', 'A', 2), ('S', 'B', 6),
        ('A', 'B', 3), ('A', 'C', 4), ('A', 'D', 9),
        ('B', 'C', 1), ('B', 'E', 7),
        ('C', 'D', 2), ('C', 'E', 5),
        ('D', 'T', 3), ('E', 'T', 2),
    ]
    g = {u: {} for u in ['S', 'A', 'B', 'C', 'D', 'E', 'T']}
    for u, v, w in edges:
        g[u][v] = w
        g[v][u] = w
    return g


def dijkstra_table(graph, start):
    """与 dijkstra() 同样的算法，但记录每次出队后的 dist 行：
    rows = [(出队顶点, 距离, {顶点: 本行是否发生松弛}), ...]"""
    dist = {v: INF for v in graph}
    dist[start] = 0
    heap = [(0, start)]
    finalized = set()
    rows = []
    while heap:
        d, u = heapq.heappop(heap)
        if u in finalized:
            continue
        finalized.add(u)
        relaxed = set()
        for v, w in graph[u].items():
            if d + w < dist[v]:
                dist[v] = d + w
                relaxed.add(v)
                heapq.heappush(heap, (dist[v], v))
        rows.append((u, d, relaxed, dict(dist)))
    return rows


def restore_path(parent, target):
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    return path[::-1]


def main():
    graph = build_graph()
    dist, parent = dijkstra(graph, 'S')
    print("== 项目 B：Dijkstra（从 S 出发）==")
    print("dist:", {k: dist[k] for k in ['S', 'A', 'B', 'C', 'D', 'E', 'T']})
    print("dist['T'] =", dist['T'], "分钟")
    path = restore_path(parent, 'T')
    print("parent 链还原路径:", " -> ".join(path))
    print("路径总耗时 =", sum(graph[path[i]][path[i + 1]] for i in range(len(path) - 1)))
    ok = all(dist[v] <= dist[u] + w for u in graph for v, w in graph[u].items())
    print("最优性三角检验:", ok)

    print("\n逐行距离表（↓ = 本行发生松弛）:")
    rows = dijkstra_table(graph, 'S')
    cols = ['S', 'A', 'B', 'C', 'D', 'E', 'T']
    for u, d, relaxed, cur in rows:
        cells = [f"{cur[c]}{'↓' if c in relaxed else ''}" for c in cols]
        print(f"  {u}({d}): " + "  ".join(f"{c}={x}" for c, x in zip(cols, cells)))

    assert dist['T'] == 11
    assert path == ['S', 'A', 'C', 'D', 'T']
    assert ok is True
    # 手算表对照：每个顶点首次出队时的距离
    assert [(u, d) for u, d, _, _ in rows] == [
        ('S', 0), ('A', 2), ('B', 5), ('C', 6), ('D', 8), ('E', 11), ('T', 11)]


if __name__ == "__main__":
    main()
