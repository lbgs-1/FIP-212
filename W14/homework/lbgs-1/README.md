# W14 图算法作业（第 5 组）

| 组别 | 5 |
|:---|:---|
| 成员 | 姜来、刘京、曹智鑫、仝仲恒、陆奕冰、熊奥华 |

| 研讨课 | 交付物 |
|:---|:---|
| 一、图的建模与遍历 | [`graph_traverse.py`](graph_traverse.py)、`course_graph.jpg`、`friends_graph.jpg` |
| 二、Prim 与 Dijkstra | [`prim.py`](prim.py)、[`dijkstra.py`](dijkstra.py)、`fiber_graph.jpg`、`prim_table.jpg`、`dijkstra_table.jpg` |

所有输出都来自本机真实运行（Python 3.12，只用标准库 `heapq`、`deque`、`collections`）。

## 1. 运行方法

```powershell
cd W14/homework/lbgs-1
python graph_traverse.py   # 先修图入度/出度、好友网 DFS/BFS、连通分量、二度人脉
python prim.py             # Prim 最小生成树 + 被懒删除丢弃的过时堆条目
python dijkstra.py         # Dijkstra 最短路径 + parent 链 + 三角检验 + 逐行距离表
```

## 2. 研讨课一 任务 1：课程先修有向图

![课程先修有向图](course_graph.jpg)

- 顶点 = 6 门课程；边 = 先修要求，**有方向，箭头从「先修」指向「后续」**。
- 邻接表（`dict` 套 `set`，存**出边**）：

```python
COURSES = {
    'P':  {'D', 'DB'},
    'D':  {'A', 'OS'},
    'A':  {'N'},
    'DB': set(),
    'OS': {'N'},
    'N':  set(),
}
```

- 出度：`P` 2、`D` 2（并列最大，被最多课程依赖）；`A` 1、`OS` 1；`DB` 0、`N` 0。
- 入度：`N` 2（最大，先修要求最多：A、OS）；`D`/`A`/`DB`/`OS` 各 1；`P` 0。

**思考：先修关系里出现环意味着什么？** 意味着先修要求互相依赖，不存在一个合法的修读顺序——例如 A 要先修 B、B 又要先修 A，两门课都不能先开，实际排课会陷入死循环。解决办法是把环里至少一门课的先修要求去掉（或允许同时修），它本质上说明建模出来的图必须是 DAG（有向无环图）才谈得上拓扑序/修读顺序。

## 3. 研讨课一 任务 2：好友网 DFS / BFS

![8 顶点好友网](friends_graph.jpg)

- 8 个顶点、11 条无向边（每条边两侧都存）。
- **DFS（邻居按字母序）**：`A → B → D → C → G → H → F → E`
- **BFS 每手到达的顶点**：第 0 手 `{A}`，第 1 手 `{B, C, E}`，第 2 手 `{D, F, G}`，第 3 手 `{H}`；消息 **3 手**传遍全网。

代码补全（`bfs_order`，[`graph_traverse.py`](graph_traverse.py)）：

```python
for v in sorted(graph[u]):
    if v not in visited:              # 补全①：没访问过的邻居才入队
        visited.add(v)                # 补全②：入队即标记
        queue.append((v, d + 1))      # 手数 +1
```

- `deque.popleft()` 是 O(1) 出队。
- **思考：DFS 和 BFS 在这个图上差别大吗？长链有区别吗？** 这里差别大：DFS 一路扎到 `A→B→D→C→G→H→F→E`，BFS 是一层层铺开（第 1 手就把 `{B,C,E}` 都到了、第 3 手才到 `H`）。如果图是一条长链 `A-B-C-D-E-F`，两者访问顺序完全一样（`A→B→C→D→E→F`），因为每个顶点都只有一个未访问过的邻居，没有"选哪条路"的分支可言。

**变式：二度人脉 `second_degree(friends, 'A')`** 实测结果 `{'D', 'F', 'G'}`（朋友的朋友 − 本人 − 直接好友）：

```python
def second_degree(graph, u):
    direct = set(graph[u])
    candidates = set()
    for v in direct:
        candidates |= set(graph[v])
    return candidates - direct - {u}
```

## 4. 研讨课一 任务 3：连通分量计数

`count_components(NETWORK)` 实测结果：**4 个连通分量**

| 分量 | 顶点 |
|:---|:---|
| 1 | A、B、C、D |
| 2 | E、F、G、H |
| 3 | I、J |
| 4 | K（孤立顶点） |

代码补全：

```python
while stack:
    x = stack.pop()
    if x in visited:
        continue
    visited.add(x)
    stack.extend(v for v in graph[x] if v not in visited)   # 补全①：邻居压栈
count += 1                                                   # 补全②：外层循环里新的起点数一个分量
```

**思考：K 是一个孤立顶点，被数成一个分量合理吗？** 合理。连通分量的定义就是"互相能到达的极大顶点集合"，K 没有任何边、只能到达自己，自然自成一个「一个人的圈子」；外层循环遍历每个顶点时，扫到 K 发现未访问就开始一次 DFS，计为一个分量。

## 5. 研讨课二 项目 A：Prim 最小生成树

![光纤网络手绘参考布局](fiber_graph.jpg)

画图布局：A 左下、B 左上、E 右上、D 右下，C 在内部偏左、F 在内部偏右，这样 10 条边 **一条都不交叉**；边上标权值，红色粗线是 MST 的 5 条边，橙色虚线是会被懒删除丢弃的 3 条过时边。

![Prim 手动模拟过程表](prim_table.jpg)

`python prim.py` 的真实输出：

```text
第 1 步：选中 A-C（2），累计 2
第 2 步：选中 C-D（1），累计 3
第 3 步：选中 C-B（3），累计 6
第 4 步：选中 D-E（4），累计 10
第 5 步：选中 E-F（6），累计 16
MST 边数: 5 （6 个顶点应为 5 条）
总长度: 16 百米 = 1600 米
被懒删除丢弃的过时堆条目: [(4, 'A', 'B'), (5, 'B', 'E'), (6, 'A', 'D')]
```

**哪些堆条目被懒删除丢弃？**
- `(4, A-B)`：第 4 步堆顶弹出，但 B 已在第 3 步经 `C-B(3)` 入网，这条过时边丢掉；
- `(5, B-E)` 和 `(6, A-D)`：第 5 步先后弹出，E 已走 `D-E(4)`、D 已走 `C-D(1)`，都丢掉。
- 另外堆里还留着 `(7, D-F)`、`(8, C-F)` 两条过时边，但 6 个顶点都入网后算法就结束了，它们不会再被弹出。

**思考：MST 有 6 个顶点却只有 5 条边——多一条会怎样？少一条会怎样？** 多一条（6 条边）必然出现环，不再是树，而且多花的钱没用（可以删掉环上的一条边仍然连通）；少一条（4 条边）必然至少有一个顶点没连上，两栋教学楼通不了网，图分成了两棵不相连的树。

## 6. 研讨课二 项目 B：Dijkstra 最短路径 + Vibe Coding

![Dijkstra 距离表](dijkstra_table.jpg)

`python dijkstra.py` 的真实输出：

```text
dist['T'] = 11 分钟
parent 链还原路径: S -> A -> C -> D -> T
路径总耗时 = 11
最优性三角检验: True
```

- S 到 T 的**最短时间 = 11 分钟**，路径 `S → A → C → D → T`（2+4+2+3=11）。
- 注意 `S-A-B-C-D-T` 也是 11（2+3+1+2+3=11）；因为松弛条件是严格小于 `d + w < dist[v]`，后到的等长路径不会覆盖，所以 parent 链保留先发现的 `S→A→C→D→T`。
- 项目 B 的 `dijkstra(graph, start)`（[`dijkstra.py`](dijkstra.py)）按 Prompt 的 4 条要求实现，注释里标出了**懒删除**（`if u in finalized: continue`）和**松弛**（`if d + w < dist[v]:`）。
- 两项验证：parent 链能走回起点；三角检验 `all(dist[v] <= dist[u] + w ...)` 为 `True`。

**思考：如果所有边权都是 1，Dijkstra 的出队顺序和什么算法一样？** 和 BFS 一样：每一步取出的都是离起点距离最小（步数最少）的顶点，出队顺序就是按层扩散的 BFS 顺序。

**变式：贪心骨架辨认。** 三处一样：都用优先队列（`heapq`）、都要懒删除跳过过时条目、都以非负权为前提每次取最小。一处关键不同：**堆里的键**——Prim 存的是"连向已通网集合的单条边权"，累加的是 `total`；Dijkstra 存的是"从起点到该顶点的累计距离" `d + w`。追问：把 Dijkstra 的键换成单条边权，它就变成 Prim 了。

## 7. 一句话反思汇总

1. **为什么说「建模优先于计算」？建模错了会怎样？** 图的结构决定了算法能算对什么：如果无向边只存单向，从 B 到 A 的边根本不存在，BFS/连通性会直接少走一半；如果先修箭头画反，本来"先修→后续"的依赖方向整个颠倒，算出来的修读顺序是错的——代码跑得再对，算的也是一个错误的图，所以建模是前提。
2. **验证 AI 的 Dijkstra 时，最优性三角检验和手算距离表哪个先发现（或确认）问题？为什么？** 手算距离表先发现/定位问题：它给出每个顶点、每一步的预期值，逐行比对就能马上指出"哪一步、哪条边没松弛"。三角检验是全局兜底——它能确认"所有边都满足 `dist[v] <= dist[u] + w`，没有一处还能更短"，但一旦失败只说"有边违反了"，还得翻回表里定位；所以两者分工是：手算表给基准、三角检验做最后确认。

## 8. AI 使用说明

- AI 帮助的部分：代码完善、运行测试、记录
- 本人手写与验证的部分：主要代码框架
