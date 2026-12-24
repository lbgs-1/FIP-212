"""W15 研讨课二：纯函数、还账与改写。

在 W15/homework/lbgs-1/ 目录下运行（需要同目录的 access.log、fox.txt）。
"""

import traceback
from functools import reduce
from unittest.mock import patch


# ---------------------------------------------------------------- 任务 1
def f1(x, y):
    return x + y


total = 0


def f2(x):
    global total
    total += x
    return total


def f3(xs):
    xs.sort()
    return xs


def f4(xs):
    return sorted(xs)


def f5():
    return input()


def task1():
    print("== 研讨二 任务 1：sort / sorted 与纯函数审判 ==")
    a = [3, 1, 2]
    print("a.sort()  →", a.sort())
    print("a         →", a)
    a = [3, 1, 2]
    print("sorted(a) →", sorted(a))
    print("a         →", a)

    print("\n连续调用 f2(1) 两次：", f2(1), f2(1), "（total 全局状态被改，所以不一样）")

    xs = [3, 1, 2]
    f3(xs)
    print("after f3(xs): xs =", xs, "← 原列表被原地改掉了（副作用）")
    ys = [3, 1, 2]
    out = f4(ys)
    print("after f4(ys): ys =", ys, "| 返回", out, "← 原列表没被动")

    with patch('builtins.input', return_value='aaa'):
        r1 = f5()
    with patch('builtins.input', return_value='bbb'):
        r2 = f5()
    print("f5() 同样没有参数，两次返回：", repr(r1), repr(r2), "← 依赖外部输入，不纯")


# ---------------------------------------------------------------- 任务 2
def count_errors_file(path='access.log'):
    counts = {}
    with open(path, encoding='utf-8') as f:
        lines = (line.strip() for line in f)
        errors = (line for line in lines if 'ERROR' in line)
        for e in errors:                      # 必须在 with 里面消费
            key = e.split()[1]
            counts[key] = counts.get(key, 0) + 1
    return counts


def count_errors_outside(path='access.log'):
    """反例：把 for 循环挪到 with 外面——先预测：关闭的文件不能再迭代。"""
    counts = {}
    with open(path, encoding='utf-8') as f:
        lines = (line.strip() for line in f)
        errors = (line for line in lines if 'ERROR' in line)
    for e in errors:                          # ← 在 with 外面才消费
        key = e.split()[1]
        counts[key] = counts.get(key, 0) + 1
    return counts


def word_counts(path='fox.txt'):
    counts = {}
    with open(path, encoding='utf-8') as f:
        words = (w for line in f for w in line.split())
        for w in words:
            counts[w] = counts.get(w, 0) + 1
    return counts


def task2():
    print("\n== 研讨二 任务 2：with open 真文件 ==")
    counts = count_errors_file('access.log')
    print("access.log counts =", counts)
    assert counts == {'db-timeout': 3, 'auth-failed': 2}

    print("\n反例：把 for 放到 with 外面 → 报错原文：")
    try:
        count_errors_outside('access.log')
    except ValueError:
        print(traceback.format_exc().rstrip())

    # with 保证：块内抛异常时文件也会被关上
    try:
        with open('access.log', encoding='utf-8') as f:
            raise RuntimeError("模拟循环中途出错")
    except RuntimeError:
        print("\n块内 raise 后 f.closed =", f.closed, "→ with 保证异常时也自动关闭文件")

    wc = word_counts('fox.txt')
    print("\nfox.txt 词频 =", wc)
    print("'the' 出现次数 =", wc['the'], "| 'fox' 出现次数 =", wc['fox'])
    assert wc['the'] == 2 and wc['fox'] == 2


# ---------------------------------------------------------------- 任务 3
def task3():
    print("\n== 研讨二 任务 3：函数式改写 ==")
    scores = [88, 72, 95, 72, 60]
    ranks = sorted(scores, reverse=True)
    print("3A ranks  =", ranks)
    print("3A scores =", scores, "（原表未动）")
    assert ranks == [95, 88, 72, 72, 60] and scores == [88, 72, 95, 72, 60]

    g = (x * x for x in range(5))
    print("3B 第一次 list(g) =", list(g))
    print("3B 第二次 list(g) =", list(g))

    print("3C reduce 阶乘 =", reduce(lambda acc, x: acc * x, range(1, 6), 1))
    print("3C reduce 拼接 =", reduce(lambda acc, s: acc + s, ['F', 'I', 'P'], ''))
    assert reduce(lambda acc, x: acc * x, range(1, 6), 1) == 120
    assert reduce(lambda acc, s: acc + s, ['F', 'I', 'P'], '') == 'FIP'

    print("\n3D 先手推再看输出（AI 原代码）：")
    scores = [88, 72, 95, 72, 60]
    ranks = scores.sort(reverse=True)     # 错：sort() 原地排序、返回 None
    print("print(ranks)  →", ranks)
    print("print(scores) →", scores)
    print("修正：ranks = sorted(scores, reverse=True) →",
          sorted([88, 72, 95, 72, 60], reverse=True))

    print("\n变式：别名事故对照")
    bad = [[0] * 6] * 4
    ok = [[0] * 6 for _ in range(4)]
    bad[0][1] = 99
    ok[0][1] = 99
    print("bad =", bad)
    print("ok  =", ok)


def main():
    task1()
    task2()
    task3()


if __name__ == "__main__":
    main()
