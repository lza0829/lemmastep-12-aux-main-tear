# -*- coding: utf-8 -*-
"""导出摘要是否与门槛同快照。

第 12 步接线后：
- 摘要通过与否与 gates 全绿严格同真假（异常缺口红则摘要不得通过）；
- 每次判定都调用对读票把三通道绑定到本次扫描快照的同一世代；
- 备注行显式列出主辅对同票状态与通道世代，供导出正文同轮列出主辅标题。
"""
from __future__ import annotations

from typing import Any

from . import 对读票


def 摘要是否通过(scan: dict[str, Any], gates: dict[str, Any]) -> bool:
    # 导出与对读栏 / 卡点台共用同一扫描快照的同票世代
    对读票.绑定快照(scan)
    return all(bool(g.get("通过")) for g in (gates or {}).values())


def 备注行(scan: dict[str, Any]) -> list[str]:
    rows = {r.get("标题"): r for r in (scan.get("条目") or [])}
    lines: list[str] = []
    for aux_title, main_title in 对读票.主辅同票对:
        aux = rows.get(aux_title) or {}
        main = rows.get(main_title) or {}
        lines.append(
            f"主辅同票：{aux_title}={aux.get('状态', '缺失')}；"
            f"{main_title}={main.get('状态', '缺失')}（须同票已收口）"
        )
    lines.append(f"对读通道世代：{对读票.通道世代()}")
    return lines
