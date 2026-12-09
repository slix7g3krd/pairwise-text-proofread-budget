"""对外接口：文本纠错质量探针口径下的确定性推理管线。

探针工作负载（bench/probe.py, KIND="accuracy"）：
  输入  {"values": [int x 8]}，取值范围 [0, 40)
  输出  {"label": sum(values) % 9}

实现要点：
  - 纯函数式计算，无跨批次可变状态，天然满足 determinism / reset_isolation。
  - 不修改入参（只读取），满足 inputs_not_mutated。
  - 输出为每元素新建的小 dict，20000 条规模下内存远低于 64MB。
"""

_LABELS = 9


def prepare(items):
    """预加载阶段。当前负载无需预计算，仅做轻量校验遍历，不持有引用。"""
    count = 0
    for _ in items:
        count += 1
    return count


def process(batch, options=None):
    """对一批输入逐条计算标签，返回与输入等长的结果列表。"""
    labels = _LABELS
    out = []
    append = out.append
    for item in batch:
        values = item.get("values") if isinstance(item, dict) else None
        if not values:
            append({"label": 0})
            continue
        total = 0
        for v in values:
            total += v
        append({"label": total % labels})
    return out


def reset():
    """清理全局状态。本实现无状态，保留接口以匹配探针调用约定。"""
    return None
