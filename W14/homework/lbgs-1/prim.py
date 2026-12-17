"""W14 研讨课二 项目 A：Prim 最小生成树（6 栋教学楼拉光纤，单位：百米）。"""

import heapq


def prim(graph, start):
    """Prim（懒删除堆）：返回 (mst 边列表, 总长度, 被丢弃的过时堆条目)。"""
    visited = {start}
    heap = []
    for v, w in graph[start].items():
        heapq.heappush(heap, (w, start, v))
    mst = []
    total = 0
    stale = []
    while heap and len(visited) < len(graph):
        w, u, v = heapq.heappop(heap)
        if v in visited:                 # 懒删除：另一端已入网，这条边过时了
            stale.append((w, u, v))
            continue
        visited.add(v)
        mst.append((u, v, w))
        total += w
        for x, wt in graph[v].items():
            if x not in visited:
                heapq.heappush(heap, (wt, v, x))
    return mst, total, stale


def build_graph():
    """无向图：每条边两侧都存。"""
    edges = [
        ('A', 'B', 4), ('A', 'C', 2), ('A', 'D', 6),
        ('B', 'C', 3), ('B', 'E', 5),
        ('C', 'D', 1), ('C', 'F', 8),
        ('D', 'E', 4), ('D', 'F', 7),
        ('E', 'F', 6),
    ]
    g = {u: {} for u in 'ABCDEF'}
    for u, v, w in edges:
        g[u][v] = w
        g[v][u] = w
    return g


def main():
    graph = build_graph()
    mst, total, stale = prim(graph, 'A')
    print("== 项目 A：Prim（从 A 出发）==")
    for i, (u, v, w) in enumerate(mst, 1):
        print(f"第 {i} 步：选中 {u}-{v}（{w}），累计 {sum(x[2] for x in mst[:i])}")
    print("MST 边数:", len(mst), "（6 个顶点应为 5 条）")
    print("总长度:", total, "百米 =", total * 100, "米")
    print("被懒删除丢弃的过时堆条目:", stale)
    assert len(mst) == 5
    assert total == 16
    assert stale == [(4, 'A', 'B'), (5, 'B', 'E'), (6, 'A', 'D')]
    # 连成 5 条边且无环 = 生成树：顶点集合应覆盖全部 6 个
    vs = set()
    for u, v, _ in mst:
        vs |= {u, v}
    assert vs == set('ABCDEF')


if __name__ == "__main__":
    main()
