"""W14 研讨课一：图的建模与遍历。

- 课程先修有向图：dict 套 set 存出边（先修 -> 后续）
- 好友网：DFS / BFS（入队即标记）
- 连通分量计数（孤立顶点 K 自己算一个分量）
- 二度人脉（拓展）
"""

from collections import deque

# 任务 1：课程先修有向图（边：先修 -> 后续）
COURSES = {
    'P': {'D', 'DB'},
    'D': {'A', 'OS'},
    'A': {'N'},
    'DB': set(),
    'OS': {'N'},
    'N': set(),
}

# 任务 2：好友网（无向：每条边两侧都存）
FRIENDS = {
    'A': {'B', 'C', 'E'},
    'B': {'A', 'D', 'F'},
    'C': {'A', 'D', 'G'},
    'D': {'B', 'C', 'H'},
    'E': {'A', 'F'},
    'F': {'B', 'E', 'H'},
    'G': {'C', 'H'},
    'H': {'D', 'F', 'G'},
}

# 任务 3：连通分量网（含孤立顶点 K）
NETWORK = {
    'A': {'B', 'C'},
    'B': {'A', 'C', 'D'},
    'C': {'A', 'B'},
    'D': {'B'},
    'E': {'F', 'G'},
    'F': {'E'},
    'G': {'E', 'H'},
    'H': {'G'},
    'I': {'J'},
    'J': {'I'},
    'K': set(),
}


def in_degrees(graph):
    """入度：有多少条边指向这个顶点。"""
    deg = {u: 0 for u in graph}
    for u, nbrs in graph.items():
        for v in nbrs:
            deg[v] = deg.get(v, 0) + 1
    return deg


def out_degrees(graph):
    return {u: len(nbrs) for u, nbrs in graph.items()}


def dfs_order(graph, start):
    """递归 DFS；邻居按字母序，保证手算可复现。"""
    visited = set()
    order = []

    def visit(u):
        visited.add(u)
        order.append(u)
        for v in sorted(graph[u]):
            if v not in visited:
                visit(v)

    visit(start)
    return order


def bfs_order(graph, start):
    """BFS：deque.popleft()，入队即标记 visited；返回 [(顶点, 手数)]。"""
    visited = {start}
    queue = deque([(start, 0)])
    order = []
    while queue:
        u, d = queue.popleft()
        order.append((u, d))
        for v in sorted(graph[u]):          # 补全①：只有没访问过的邻居才入队
            if v not in visited:
                visited.add(v)              # 补全②：入队即标记，手数 +1
                queue.append((v, d + 1))
    return order


def count_components(graph):
    """连通分量计数（DFS 栈版）；孤立顶点也会被数进去。"""
    visited = set()
    count = 0
    for u in graph:
        if u not in visited:
            stack = [u]
            while stack:
                x = stack.pop()
                if x in visited:
                    continue
                visited.add(x)
                stack.extend(v for v in graph[x] if v not in visited)  # 补全①
            count += 1                                                  # 补全②
    return count


def components(graph):
    """返回每个分量包含的顶点（排好序），用于核对。"""
    visited = set()
    result = []
    for u in graph:
        if u not in visited:
            stack = [u]
            comp = set()
            while stack:
                x = stack.pop()
                if x in visited:
                    continue
                visited.add(x)
                comp.add(x)
                for v in graph[x]:
                    if v not in visited:
                        stack.append(v)
            result.append(sorted(comp))
    return result


def second_degree(graph, u):
    """二度人脉：朋友的朋友 − 本人 − 直接好友。"""
    direct = set(graph[u])
    candidates = set()
    for v in direct:
        candidates |= set(graph[v])
    return candidates - direct - {u}


def main():
    print("== 任务 1：课程先修有向图 ==")
    print("边（先修 -> 后续）:", ", ".join(
        f"{u}->{v}" for u in COURSES for v in sorted(COURSES[u])))
    outd, ind = out_degrees(COURSES), in_degrees(COURSES)
    print("出度:", outd)
    print("入度:", ind)
    max_out = max(outd.values())
    max_in = max(ind.values())
    print("出度最大:", [c for c, d in outd.items() if d == max_out], f"(={max_out})")
    print("入度最大:", [c for c, d in ind.items() if d == max_in], f"(={max_in})")
    assert [c for c, d in outd.items() if d == max_out] == ['P', 'D']
    assert [c for c, d in ind.items() if d == max_in] == ['N']

    print("\n== 任务 2：好友网 DFS / BFS ==")
    print("DFS 顺序:", " -> ".join(dfs_order(FRIENDS, 'A')))
    hands = {}
    for v, d in bfs_order(FRIENDS, 'A'):
        hands.setdefault(d, []).append(v)
    for d in sorted(hands):
        print(f"第 {d} 手: {{{', '.join(sorted(hands[d]))}}}")
    print("共", max(hands), "手传遍全网")
    assert dfs_order(FRIENDS, 'A') == ['A', 'B', 'D', 'C', 'G', 'H', 'F', 'E']
    assert hands == {0: ['A'], 1: ['B', 'C', 'E'], 2: ['D', 'F', 'G'], 3: ['H']}
    assert second_degree(FRIENDS, 'A') == {'D', 'F', 'G'}
    print("二度人脉(A):", sorted(second_degree(FRIENDS, 'A')))

    print("\n== 任务 3：连通分量 ==")
    comps = components(NETWORK)
    print("连通分量数:", count_components(NETWORK), "(应为 4)")
    for c in comps:
        print("  ", c)
    assert count_components(NETWORK) == 4
    assert comps == [['A', 'B', 'C', 'D'], ['E', 'F', 'G', 'H'], ['I', 'J'], ['K']]
    print("K 是孤立顶点，自己构成一个分量：合理（一个人的圈子）")

    print("\n长链对照：")
    chain = {'A': {'B'}, 'B': {'A', 'C'}, 'C': {'B', 'D'},
             'D': {'C', 'E'}, 'E': {'D', 'F'}, 'F': {'E'}}
    print("长链 DFS:", " -> ".join(dfs_order(chain, 'A')))
    print("长链 BFS:", " -> ".join(v for v, _ in bfs_order(chain, 'A')))


if __name__ == "__main__":
    main()
