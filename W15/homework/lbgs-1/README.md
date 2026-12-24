# W15 函数式与并行作业（第 5 组）

| 组别 | 5 |
|:---|:---|
| 成员 | 姜来、刘京、曹智鑫、仝仲恒、陆奕冰、熊奥华 |

| 研讨课 | 交付物 |
|:---|:---|
| 一、函数式工作坊 | [`functional_workshop.py`](functional_workshop.py) |
| 二、纯函数、还账与改写 | [`pure_function.py`](pure_function.py)、`access.log`、`fox.txt` |
| 运行记录 | [`run_output.txt`](run_output.txt)（两个脚本的真实完整输出） |

所有数字都来自本机真实运行（Python 3.12，只用标准库 `itertools`、`io`、`functools`、`unittest.mock`）。

## 1. 运行方法

```powershell
cd W15/homework/lbgs-1
python functional_workshop.py   # 研讨一：三方互译、斐波那契、StringIO 管道、素数流
python pure_function.py         # 研讨二：sort/sorted、纯函数审判、with open、改写与阅读题
```

`access.log`、`fox.txt` 必须和脚本在同一个目录（脚本用相对路径 `open('access.log')`）。也可以直接 `python functional_workshop.py > 输出.txt` 查看。

## 2. 研讨课一 任务 1：三方互译

### 1A 显式循环 → 推导式 + map/filter

```python
result = []
for x in range(30):
    if x % 3 == 0:
        result.append(x + 10)
```

- **推导式**：`[x + 10 for x in range(30) if x % 3 == 0]`
- **map/filter**：`list(map(lambda x: x + 10, filter(lambda x: x % 3 == 0, range(30))))`
- 三种写法的结果**值相同**：`[10, 13, 16, 19, 22, 25, 28, 31, 34, 37]`
- 类型实测（`type(...).__name__`）：

| 写法 | 结果（未套 list 时） | 类型 |
|:---|:---|:---|
| 显式循环 `append` | `[10, 13, …, 37]` | `list` |
| 推导式 | `[10, 13, …, 37]` | `list` |
| `map(lambda…, filter(lambda…, range(30)))` | `<map object …>` | `map`（迭代器，惰性，只能消费一次） |
| `list(map(...))` | `[10, 13, …, 37]` | `list` |

### 1B 边权筛选（W14 风格）

```python
chosen = [f'{u}-{v}' for u, v, w in edges if w >= 2]
```

结果：`['A-B', 'B-C', 'B-D', 'A-D']`

### 1C 反向：推导式 → 显式循环

`[x * x for x in range(10) if x % 2 == 1]` 的显式循环：

```python
squares = []
for x in range(10):
    if x % 2 == 1:
        squares.append(x * x)
```

结果：`[1, 9, 25, 49, 81]`

## 3. 研讨课一 任务 2a：无限斐波那契

```python
def fib_gen():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b
```

**前 6 次 `next()` 的 (a, b) 手工模拟**：

| 第几次 `next()` | 本次 yield 的 a | 暂停时 (a, b) | resume 后 (a, b) |
|:---:|:---:|:---:|:---:|
| 1 | 0 | (0, 1) | (1, 1) |
| 2 | 1 | (1, 1) | (1, 2) |
| 3 | 1 | (1, 2) | (2, 3) |
| 4 | 2 | (2, 3) | (3, 5) |
| 5 | 3 | (3, 5) | (5, 8) |
| 6 | 5 | (5, 8) | (8, 13) |

- `list(islice(fib_gen(), 10))` → `[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]`
- `g = fib_gen()` 后第一次 `list(islice(g, 5))` → `[0, 1, 1, 2, 3]`
- 再做一次 `list(islice(g, 5))` → **`[5, 8, 13, 21, 34]`**（第 6–10 个，不是前 5 个）
- 为什么：`g` 是同一个生成器对象，第一次消费后它暂停在第 6 个 fib 即将产出的地方，第二次 `islice` 从暂停处继续往下取；生成器只能消费一次，回到开头要重新调用 `fib_gen()`。

## 4. 研讨课一 任务 2b：`io.StringIO` 流式管道

补全两处：

```python
lines  = (line.strip() for line in log)              # 补全①：源是 log（StringIO 本身可按行迭代）
errors = (line for line in lines if 'ERROR' in line)  # 补全②：只留含 ERROR 的行
```

运行结果：`counts = {'db-timeout': 3, 'auth-failed': 2}`

**思考：任意时刻内存里有几行？** 只有**一行**（当前正在处理的那一行）。`lines`、`errors` 都是生成器，没有任何一处把全部行装进列表；`for e in errors` 每要一行才从上游拉一行、处理完就丢，内存 O(1) 行。

## 5. 研讨课一 任务 3：无限素数流

```python
def primes():
    n = 2
    while True:
        if is_prime(n):
            yield n        # 补全：yield 当前素数（暂停，不是 return）
        n += 1
```

`list(islice(primes(), 10))` → `[2, 3, 5, 7, 11, 13, 17, 19, 23, 29]`（`is_prime` 用试除法：`2 ≤ i ≤ √n` 逐一试除）。列表装不下无限，生成器可以——`islice` 取满 10 个就不再向 `primes()` 要下一个。

**一句话：生成器为什么只能消费一次？** 生成器是一个带执行帧的对象，`yield` 只是暂停在当前位置、推进的是同一份状态；被迭代完以后帧结束（`StopIteration`）不会自动复位，再迭代只得空（或像上面那样接着往下走），想重新从头要重新调用函数新建一个生成器。

## 6. 研讨二 任务 1：纯函数审判

`list.sort()` 与 `sorted()` 四行输出（实测）：

```text
a.sort()  → None
a         → [1, 2, 3]       ← 原地改
sorted(a) → [1, 2, 3]       ← 返回新表
a         → [3, 1, 2]       ← 原表没动
```

| 函数 | 纯？ | 理由 |
|:---|:---:|:---|
| `f1(x, y): return x + y` | 是 | 只依赖参数、只返回新值，不改任何外部状态或入参 |
| `f2(x)`: `global total; total += x; return total` | 否 | 修改了全局变量 `total`（副作用），返回值随调用次数变化 |
| `f3(xs): xs.sort(); return xs` | 否 | `xs.sort()` 原地修改了传入的列表（改了调用方的数据） |
| `f4(xs): return sorted(xs)` | 是 | `sorted` 返回新列表，不修改入参 `xs` |
| `f5(): return input()` | 否 | 结果取决于键盘/外部输入，同样的调用可能返回不同值 |

**连续调用 `f2(1)` 两次**：第一次返回 `1`，第二次返回 `2`（`total` 从 0 变成 1 再变成 2），返回值不一样。

## 7. 研讨二 任务 2：`with open` 还 W5 的账

```python
counts = {}
with open('access.log', encoding='utf-8') as f:
    lines  = (line.strip() for line in f)
    errors = (line for line in lines if 'ERROR' in line)
    for e in errors:                       # 必须在 with 里面消费
        key = e.split()[1]
        counts[key] = counts.get(key, 0) + 1
print(counts)
```

实测输出：`{'db-timeout': 3, 'auth-failed': 2}` —— 与研讨一 2b 的 StringIO 结果相同。

**反例：把 `for e in errors` 挪到 `with` 外面**，报错原文（末行）：

```text
ValueError: I/O operation on closed file.
```

完整 traceback 见 `run_output.txt`（在 `for e in errors:` 这一行抛出，因为生成器是惰性的：`with` 块结束时还没真正读过文件，等到外面才开始迭代 `f`，此时文件已关闭）。

**一句话：`with` 保证什么？** 无论块内正常结束还是中途抛异常，退出块时一定自动关闭文件（相当于 try/finally 里调用 `f.close()`）——实测块内 `raise RuntimeError` 后 `f.closed` 为 `True`。

**续：W5 词频改写**（`fox.txt`）：

```python
counts = {}
with open('fox.txt', encoding='utf-8') as f:
    words = (w for line in f for w in line.split())
    for w in words:
        counts[w] = counts.get(w, 0) + 1
print(counts)
```

实测：`{'the': 2, 'quick': 1, 'brown': 1, 'fox': 2, 'jumps': 1, 'over': 1, 'lazy': 1, 'dog': 1}`
- `the` 出现 **2** 次（`fox` 也 2 次，其余各 1 次，与 W5 预期一致）。
- 若循环中途 `raise`，文件**仍然会关上**（`with` 的 `__exit__` 在异常传播出去前被调用）。

## 8. 研讨二 任务 3：函数式改写与代码阅读

**3A 名次不改原表**

```python
scores = [88, 72, 95, 72, 60]
ranks = sorted(scores, reverse=True)
```

输出：`ranks = [95, 88, 72, 72, 60]`，`scores` 仍是 `[88, 72, 95, 72, 60]`。
用 `sorted`（返回新表）而不是 `.sort()`（原地改且返回 `None`）；两个 72 的**先后没变**——Python 的排序是稳定的（相等元素保持原来的相对顺序）。

**3B 生成器只能走一遍**

```python
g = (x * x for x in range(5))
print(list(g))    # [0, 1, 4, 9, 16]
print(list(g))    # []
```

第二次是空列表：第一次 `list(g)` 已经把生成器耗尽（走完 `range(5)` 抛 `StopIteration`），之后它一直处于耗尽状态，不会自动复位。

**3C `reduce` 收口**

```python
from functools import reduce

print(reduce(lambda acc, x: acc * x, range(1, 6), 1))        # 120（5!）
print(reduce(lambda acc, s: acc + s, ['F', 'I', 'P'], ''))   # FIP
```

**求和为什么优先 `sum(xs)`？** `sum` 是内建函数、C 实现更快，语义一目了然且不用 import、不用写 lambda；`reduce(operator.add, xs)` 还得 `from functools import reduce` + `import operator`，空列表不给初始值还会 TypeError。`sum` 是对「求和」的专门化归约，`reduce` 是通用归约（乘、拼接等才需要它）。

**3D 代码阅读——先手推再运行**

```python
scores = [88, 72, 95, 72, 60]
ranks = scores.sort(reverse=True)
print(ranks)
print(scores)
```

1. 两行分别打印：`None` / `[95, 88, 72, 72, 60]`
2. 错在哪一句：`ranks = scores.sort(reverse=True)` —— `list.sort()` 是原地排序、返回值为 `None`，既把 `ranks` 赋成了 `None`，又把原表 `scores` 改掉了。
3. 改成：`ranks = sorted(scores, reverse=True)`（这样 `ranks` 是新表，`scores` 保持原顺序）。

**变式：二维表别名事故对照**

- `bad = [[0] * 6] * 4`；`bad[0][1] = 99` 后 `bad` → `[[0, 99, 0, 0, 0, 0], [0, 99, 0, 0, 0, 0], [0, 99, 0, 0, 0, 0], [0, 99, 0, 0, 0, 0]]`（四行是同一个列表的别名，一行改全改）
- `ok = [[0] * 6 for _ in range(4)]`；`ok[0][1] = 99` 后 `ok` → `[[0, 99, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0]]`
- 一句话：推导式每轮**都新建一个内层列表对象**，而 `* 4` 只是把同一个列表的引用复制了 4 份。

## 9. 一句话反思汇总

1. **生成器为什么只能消费一次？** 它只维护一份执行帧、`yield` 暂停在那里继续往前推进；消费就是驱动这个帧走到下一个 `yield`/结束，走完就停在耗尽状态，不会回到开头——要重新遍历只能重新调用生成器函数得到新对象。
2. **纯函数为什么更好测？** 输出只由输入决定、不改外部状态，所以给定输入就有唯一确定的期望输出，不需要先构造/重置全局变量或 mock 外部环境；可以重复调用、任意顺序调用甚至并行调用结果都不变，断言简单、失败也能唯一定位到输入。

## 10. AI 使用说明

- AI 帮助的部分：代码完善、运行测试、记录
- 本人手写与验证的部分：主要代码框架

## 11. 关于数据文件

老师 GitHub 仓库的 `W15/` 只有两篇教案和 `homework/readme.md` 三个文件，任务单里提到的 `demo/access.log`、`demo/fox.txt` 没有随仓库发布。本目录放的两个数据文件按任务单还原：

- `access.log`：与任务单 2b 的 StringIO 样例完全相同的 9 行（4 行 ERROR：db-timeout ×3、auth-failed ×2）；
- `fox.txt`：按 W5 的预期「`the` 与 `fox` 各 2 次，其余各 1 次」准备的两行文本（`the quick brown fox jumps over the lazy dog` + `fox`）。

所以用真实文件的 `counts` 与 StringIO 的 `counts` 一致：`{'db-timeout': 3, 'auth-failed': 2}`。
