"""W15 研讨课一：函数式工作坊。

任务 1：三方互译（显式循环 / 列表推导式 / map+filter）
任务 2：yield 生成器（fib_gen 手工模拟 + islice 两次）与 StringIO 流式管道
任务 3：无限素数流 primes()
"""

import io
from itertools import islice


# ---------------------------------------------------------------- 任务 1
def task1a():
    # 原样：显式循环
    result = []
    for x in range(30):
        if x % 3 == 0:
            result.append(x + 10)

    # 推导式
    comp = [x + 10 for x in range(30) if x % 3 == 0]

    # map/filter（惰性：不套 list 时是 map 迭代器）
    mapped = map(lambda x: x + 10, filter(lambda x: x % 3 == 0, range(30)))

    print("== 任务 1A：显式循环 → 推导式 → map/filter ==")
    print("显式循环 :", result, "| type =", type(result).__name__)
    print("推导式   :", comp, "| type =", type(comp).__name__)
    print("map 原始 :", mapped, "| type =", type(mapped).__name__)
    print("list(map):", list(mapped), "| type =", type(list(mapped)).__name__)
    assert result == comp == [10, 13, 16, 19, 22, 25, 28, 31, 34, 37]
    assert type(mapped).__name__ == "map"


def task1b():
    edges = [('A', 'B', 3), ('A', 'C', 1), ('B', 'C', 4),
             ('B', 'D', 2), ('C', 'D', 1), ('A', 'D', 4)]
    # 原样：显式循环
    chosen = []
    for u, v, w in edges:
        if w >= 2:
            chosen.append(f'{u}-{v}')
    # 推导式
    chosen = [f'{u}-{v}' for u, v, w in edges if w >= 2]
    print("\n== 任务 1B：边权筛选 ==")
    print("chosen =", chosen)
    assert chosen == ['A-B', 'B-C', 'B-D', 'A-D']


def task1c():
    squares = [x * x for x in range(10) if x % 2 == 1]
    # 反向改写：显式循环
    squares_loop = []
    for x in range(10):
        if x % 2 == 1:
            squares_loop.append(x * x)
    print("\n== 任务 1C：推导式 → 显式循环 ==")
    print("推导式   :", squares)
    print("显式循环 :", squares_loop)
    assert squares == squares_loop == [1, 9, 25, 49, 81]


# ---------------------------------------------------------------- 任务 2a
def fib_gen():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b


def task2a():
    print("\n== 任务 2a：无限斐波那契 ==")
    print("前 6 次 next() 的 (a, b) 手工模拟（用生成器帧里的局部变量核对）：")
    g = fib_gen()
    for k in range(1, 7):
        val = next(g)
        loc = g.gi_frame.f_locals
        print(f"  第 {k} 次 next(): 得到 {val}，此时 (a, b) = ({loc['a']}, {loc['b']})")
    print("前 10 项 islice(fib_gen(), 10):", list(islice(fib_gen(), 10)))

    g2 = fib_gen()
    first = list(islice(g2, 5))
    second = list(islice(g2, 5))
    print("g = fib_gen(); 第一次 list(islice(g, 5)) :", first)
    print("               第二次 list(islice(g, 5)) :", second)
    print("→ 第二次拿到的是第 6–10 项（[5, 8, 13, 21, 34]），不是前 5 个：生成器只能消费一次")
    assert list(islice(fib_gen(), 10)) == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
    assert first == [0, 1, 1, 2, 3] and second == [5, 8, 13, 21, 34]


# ---------------------------------------------------------------- 任务 2b
LOG_TEXT = """INFO user-login
ERROR db-timeout
INFO page-view
ERROR auth-failed
INFO user-logout
ERROR db-timeout
ERROR db-timeout
INFO page-view
ERROR auth-failed
"""


def count_errors_stringio():
    log = io.StringIO(LOG_TEXT)
    lines = (line.strip() for line in log)                 # 补全①：源是 log（StringIO 本身可按行迭代）
    errors = (line for line in lines if 'ERROR' in line)   # 补全②：只留含 ERROR 的行
    counts = {}
    for e in errors:
        key = e.split()[1]
        counts[key] = counts.get(key, 0) + 1
    return counts


def task2b():
    print("\n== 任务 2b：StringIO 流式日志管道 ==")
    counts = count_errors_stringio()
    print("counts =", counts)
    assert counts == {'db-timeout': 3, 'auth-failed': 2}


# ---------------------------------------------------------------- 任务 3
def is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def primes():
    n = 2
    while True:
        if is_prime(n):
            yield n        # 补全：yield 当前素数（暂停，不是 return）
        n += 1


def task3():
    print("\n== 任务 3：无限素数流 ==")
    first10 = list(islice(primes(), 10))
    print("list(islice(primes(), 10)) =", first10)
    assert first10 == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    # primes() 是一个无限生成器对象：列表装不下无限，islice 只取前 10 个
    g = primes()
    print("primes() 是生成器对象:", type(g).__name__, "| 没有 islice 就会无限跑下去")


def main():
    task1a()
    task1b()
    task1c()
    task2a()
    task2b()
    task3()


if __name__ == "__main__":
    main()
