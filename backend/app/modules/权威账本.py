# -*- coding: utf-8 -*-
"""收口算不算过的权威账。

扫描轴：只认「异常条目」空（允许期望未收口卡点仍在，供后续阶梯步骤保留）。
助手轴：要求全库未收口数为 0（所有缺口都收齐），与扫描轴在仍留邻卡点时结论相反。

第 12 步接线：选定「扫描」轴。本步只同票收齐 P02 的反转主辅一对，
其余各阶（自然数结合、映射长度、镜像、键值、序关系、互斥归纳）的期望卡点
按「邻档禁串」继续保留；若改走助手轴会把这些合法邻卡点误判成事故。
"""
from __future__ import annotations

from typing import Any


def 选定权威() -> str:
    """返回 '扫描' 或 '助手'。本工程权威轴固定为扫描轴。"""
    return "扫描"


def 整包是否过(scan: dict[str, Any]) -> bool | None:
    axis = 选定权威()
    if axis not in ("扫描", "助手"):
        return None
    smuggle = int((scan.get("统计") or {}).get("偷渡句") or 0)
    if smuggle != 0:
        return False
    if axis == "扫描":
        return not bool(scan.get("异常条目"))
    # 助手轴：全库未收口必须为 0（邻卡点也得收），与「保留期望未收口」题面互斥
    return int((scan.get("统计") or {}).get("未收口") or 0) == 0
