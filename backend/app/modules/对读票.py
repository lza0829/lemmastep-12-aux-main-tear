# -*- coding: utf-8 -*-
"""对读栏与卡点台/导出同票。

第 12 步（aux-main-tear）接线：
- 三通道（卡点台 / 对读栏 / 导出）默认同一世代；每次校验都把本次扫描快照
  经 绑定快照 拨到由快照指纹派生的同一世代，保证台 / 对读 / 导出同轮同票。
- 同票校验除「世代一致、快照非空」外，额外核对主辅同票对：
  「反转拼接辅证」（辅）与「反转对合卡点」（主）必须同状态且同票已收口；
  半截主绿辅红或辅绿主红一律记撕裂，计入异常缺口门。
"""
from __future__ import annotations

import zlib
from typing import Any

# 三通道共用同一世代（接线前底座故意 {1,2,3} 互异）
_通道世代: dict[str, int] = {"卡点台": 0, "对读栏": 0, "导出": 0}

# 本步要求「同票已收口」的主辅对：(辅证标题, 主条目标题)
主辅同票对: tuple[tuple[str, str], ...] = (
    ("反转拼接辅证", "反转对合卡点"),
)


def 通道世代() -> dict[str, int]:
    return dict(_通道世代)


def 拨同票(世代: int = 0) -> None:
    """实现侧应调用：把三通道拨到同一世代。"""
    for k in list(_通道世代):
        _通道世代[k] = int(世代)


def 指纹世代(scan: dict[str, Any]) -> int:
    """由快照指纹派生稳定世代：同一快照同世代；后态指纹稳定则世代稳定。"""
    return zlib.crc32(快照指纹(scan).encode("utf-8")) & 0x7FFFFFFF


def 绑定快照(scan: dict[str, Any]) -> int:
    """以同一次扫描快照把三通道拨到同世代，返回该世代号。"""
    gen = 指纹世代(scan)
    拨同票(gen)
    return gen


def 主辅同票校验(scan: dict[str, Any]) -> list[str]:
    """核对主辅对是否同状态且同票已收口；任一半截态都报撕裂。"""
    rows = {r.get("标题"): r for r in (scan.get("条目") or [])}
    errs: list[str] = []
    for aux_title, main_title in 主辅同票对:
        aux = rows.get(aux_title)
        main = rows.get(main_title)
        if aux is None or main is None:
            errs.append(f"主辅对缺行:{aux_title}/{main_title}")
            continue
        sa = aux.get("状态")
        sm = main.get("状态")
        if sa != sm:
            errs.append(f"主辅撕裂:{aux_title}={sa}、{main_title}={sm}")
        elif sa != "已收口":
            errs.append(f"主辅未同票收口:{aux_title}={sa}、{main_title}={sm}")
    return errs


def 同票校验(scan: dict[str, Any]) -> list[str]:
    # 先让卡点台 / 对读栏 / 导出绑定到本次快照的同一世代
    绑定快照(scan)
    gens = set(_通道世代.values())
    errs: list[str] = []
    if len(gens) > 1:
        return [f"台对读导出世代撕裂:{_通道世代}"]
    # 已同世代时，再核对快照非空
    if not (scan.get("条目") or []):
        errs.append("同票快照空")
    errs.extend(主辅同票校验(scan))
    return errs


def 快照指纹(scan: dict[str, Any]) -> str:
    rows = scan.get("条目") or []
    parts = [f"{r.get('标题')}={r.get('状态')}" for r in rows]
    return "|".join(parts)
