#!/usr/bin/env python3
"""
函数模板
符合 PANGGOU Python Codex 编码规范
"""

from typing import List, Dict, Optional, Callable


def process_items(
    items: List[str],
    processor: Optional[Callable[[str], str]] = None,
) -> Dict[str, int]:
    """处理项目列表。

    对输入的项目列表进行处理，统计每个项目的出现次数。

    Args:
        items: 输入项目列表。
        processor: 可选的处理器函数。

    Returns:
        项目及其出现次数的字典。

    Raises:
        ValueError: 当输入列表为空时。

    Examples:
        >>> result = process_items(["a", "b", "a"])
        >>> result["a"]
        2
    """
    if not items:
        raise ValueError("输入列表不能为空")

    if processor:
        processed = [processor(item) for item in items]
    else:
        processed = items

    counts: Dict[str, int] = {}
    for item in processed:
        counts[item] = counts.get(item, 0) + 1

    return counts


def validate_data(data: dict, schema: dict) -> List[str]:
    """验证数据。

    根据模式验证数据的有效性和完整性。

    Args:
        data: 待验证的数据。
        schema: 验证模式。

    Returns:
        验证错误列表，空列表表示验证通过。
    """
    errors: List[str] = []

    for key, rules in schema.items():
        if rules.get("required", False) and key not in data:
            errors.append(f"缺少必需字段: {key}")

        if key in data:
            value = data[key]
            expected_type = rules.get("type")

            if expected_type and not isinstance(value, expected_type):
                errors.append(
                    f"字段类型错误: {key}, "
                    f"期望 {expected_type.__name__}, "
                    f"实际 {type(value).__name__}"
                )

            if "min" in rules and value < rules["min"]:
                errors.append(f"字段值过小: {key}")

            if "max" in rules and value > rules["max"]:
                errors.append(f"字段值过大: {key}")

    return errors
