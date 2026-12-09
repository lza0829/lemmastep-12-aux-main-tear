# 第 12 步「辅证匣 × 卡点台主辅撕裂」修复与六轮验证报告

日期：2026-12-09　工作区：`/workspace`（分支 `main`，初始提交 `7f930ee initial snapshot: lemmastep 12-aux-main-tear`）

## 1. 题面术语 → 仓库落点

| 题面说法 | 代码/数据落点 |
| --- | --- |
| 辅证匣「反转拼接辅证」 | `catalog.py` 条目 `P02 / reverse_append_gap / 反转拼接辅证`（角色=辅助条目）；`GET /api/aux`；前端 `frontend/src/App.jsx` 的「辅证匣」页签 |
| 卡点台「反转对合卡点」 | `catalog.py` 条目 `P02 / reverse_reverse_gap / 反转对合卡点`（角色=主条目）；`GET /api/gaps`；前端「卡点台」页签 |
| 对读栏 / 对读票 | `backend/app/modules/对读票.py`；`POST /api/check/run` 返回 `扫描.条目` 与 `对读通道`；前端「对读栏」页签 |
| 导出摘要 | `GET /api/export/summary`；`backend/app/modules/导出闸.py`；正文含时间、五门闩、主辅行、条目对读、快照指纹 |
| 卡点台与导出各说各话（双真相） | 基线 `对读票._通道世代={卡点台:1,对读栏:2,导出:3}` 世代撕裂；`导出闸.摘要是否通过` 空桩返回 `None`，`main.py` 回退成「偷渡=0 即通过」→ 门槛红而导出 `整包通过=true` |
| 班况异常保持零 | `GET /api/status` 的 `进程异常`；`backend/app/modules/并发窗.py` 空桩在演练互斥窗内拒绝异线程旁路扫描，拒绝被 `scanner.full_scan` 捕获并累加 `process_faults` |
| 邻档禁串（切自然数阶抽测不冲掉列表阶结论） | `backend/app/modules/邻包隔离.py` 已接在扫描链路；P01 `add_assoc_gap` 等其余 10 个期望卡点必须原样保留 |
| 六轮时间戳可区分、后态指纹稳定 | `main.time_str()` 秒级精度在连采下撞车 → 改毫秒；`对读票.快照指纹` 为 `标题=状态` 全量拼接，修复后稳定 |

## 2. 先扫撕裂、导出撕裂态（修复前基线取证）

在**未改动任何源码**的情况下，用仓库真实模块与真实 HTTP 服务（uvicorn `127.0.0.1:13010`）取证，原件保存在 `evidence/baseline/`：

- `module_torn_state.json` / `module_capture.log`：模块级基线——已收口 16 / 未收口 12 / 偷渡 0；主辅两行均 `未收口` 且 `期望收口=否（卡点）`；通道世代 `{1,2,3}`，`同票校验` 报 `台对读导出世代撕裂`；权威轴为空（`整包是否过=null`）；导出闸空桩 `null`；`允许旁路扫描()=False`。
- `http_capture.json` / `http_capture.log` / `export_torn.txt`：HTTP 同轮截取——`/api/check/run` 五门中「异常缺口」**未过（实际=1，世代撕裂计入）**；而 `/api/export/summary` `整包通过=true`、`门槛全绿=false`（谎绿/双真相）；辅证匣目标行与卡点台两行均红。
- `gate_harness.log`（退出码 **4**）：第 1 轮即 `{"错":"对读通道撕裂","通道":{"卡点台":1,"对读栏":2,"导出":3}}`。
- `probe_check_export.log`（退出码 **2**）：`SUMMARY greens=0/6`，逐轮 `门槛全绿=false, 导出通过=true`。
- `concurrent_window.log`：探针客户端因服务端把拒扫吞成 HTTP 200 而脚本退出 0，但回执 `进程异常合计=4`、`/api/status` 实测 `进程异常=4`——班况被并发空桩污染（修复后归零）。
- `tests/test_surface_forced.py` 四个强制断言在基线下全部 FAIL（见 `module_capture.log` 末尾）。

## 3. 修复内容（主辅同票 + 三通道接线，只修该修的）

1. **`proofs/Lemmastep/ListStep.lean`（主事故本体：补齐主辅证明，同票收口）**
   - 新增三块台阶：`append_nil`（`append xs nil = xs`）、`append_assoc`（拼接结合）、`reverse_cons_nil`（单元素反转不变，`rfl`）。
   - 补齐**拼接辅证** `reverse_append_gap`：对 `xs` 归纳，nil 用 `append_nil`，cons 用 `calc` + `ih` + `append_assoc` 完成 `reverse (append xs ys) = append (reverse ys) (reverse xs)`。
   - 用该辅证同票收口**对合主卡点** `reverse_reverse_gap`：对 `xs` 归纳，cons 步 `calc` 中 `rw [reverse_append_gap (reverse xs) (cons x nil)]`、`rw [reverse_cons_nil]`、`rw [ih]` 得 `reverse (reverse xs) = xs`。
   - `length_map_gap` 及其余 5 个包的 10 个期望卡点（P01 结合、P02 映射长度、P03 镜像、P04 反射/命中/键长、P05 传递/反对称、P06 偶加偶/偶奇互斥）**一律保留 `sorry` 不动**——邻档禁串。
   - 两个目标定理的锚点名（`reverse_append_gap`/`reverse_reverse_gap`）保持不变，扫描器、catalog、演练 E02 均按锚点接线。
2. **`backend/app/catalog.py`（同票台账）**：把 P02 两条目的 `期望收口` 由 `False` 翻为 `True` 并加注释。否则扫描器的「卡点被提前收口」反向异常会把门闩压红，演练 E02 的期望也随台账切换为「核对已收口」。（工作区原有的 CRLF 全文件改动先归一为 LF，语义改动仅剩这两处。）
3. **`backend/app/modules/对读票.py`（三通道同票 + 主辅守卫）**
   - 默认三通道同世代（`0/0/0`），满足 `test_compare_channels_unified` 在无请求的新进程也成立。
   - 新增 `绑定快照(scan)`：世代号由 `快照指纹` 的 crc32 派生——**同一快照同世代、后态指纹稳定则世代稳定**；`同票校验` 先绑定再校验世代/快照非空。
   - 新增 `主辅同票校验`：对 `("反转拼接辅证","反转对合卡点")` 逐轮核对，状态不同报 `主辅撕裂`，同态但非 `已收口` 报 `主辅未同票收口`，缺行报 `主辅对缺行`。半截主绿辅红/辅绿主红一律进撕裂列表 → 异常缺口门红。
4. **`backend/app/modules/导出闸.py`（消灭谎绿）**：`摘要是否通过(scan, gates)` 直接返回 `all(g["通过"])`（与门槛全绿严格同真假），并调用 `对读票.绑定快照`；`备注行` 新增显式 `主辅同票：…=已收口；…=已收口（须同票已收口）` 与统一通道世代行。
5. **`backend/app/modules/权威账本.py`**：`选定权威()` 由空串改为 `"扫描"`。扫描轴只认 `异常条目` 空，允许各阶保留期望卡点；若选助手轴会要求全库零缺口，与本步「邻档保留」互斥。
6. **`backend/app/modules/并发窗.py`**：`允许旁路扫描()` 由 `False` 改为 `True`，演练互斥世代内异线程可旁路只读扫描，不毒化演练回执、不抬进程异常。
7. **`backend/app/main.py`**：
   - `export_summary` 删除「导出闸返回 None 就按偷渡=0 谎绿」的回退，导出真假完全走接线后的导出闸。
   - `time_str()` 改为毫秒精度（`YYYY-MM-DD HH:MM:SS.mmm`），保证连采六轮时间戳可区分（原秒级精度 + 0.25s 轮间隔会撞戳，`gate_harness` 要求 6 个互异时间戳）。
8. **前端 `frontend/src/App.jsx` 无需改逻辑**：八个页签本就调用上述同一组接口；构建通过（`vite build` 31 模块），dev 代理 `8010 → 13010` 实测页面通道与接口通道同轮一致（见 `fixed/frontend_channel.log`）。

## 4. 修复后验证矩阵（全部在修复后的真实服务上执行）

| 验收项 | 命令 | 结果 / 证据 |
| --- | --- | --- |
| 强制表面测试 | `python3 -m pytest tests/test_surface_forced.py -v` | **4 passed**（`evidence/fixed/sweep_pytest.log`；venv 下同样 4 passed） |
| 六轮五通道同轮核查（自写，覆盖题面全部语义点） | `python /tmp/lemmastep-work/six_round_check.py --rounds 6` | **CHECK PASS ×2**（负例前 `six_rounds_run1.json/.log`；恢复后最终 `six_rounds_final.json/.log` 与总 sweep `sweep_six_round.log`）：每轮门槛全绿=导出通过；辅证匣与对读主辅均 `已收口`；卡点台不含两标题；证册廊 P02=6 条/已收口 5/未收口 1（仅 `length_map_gap` 保留）；导出正文同列两标题且行内含已收口；六时间戳互异；六指纹全同；`进程异常=0`、偷渡=0、耗时均 < 8s |
| 仓库门闩拉力 | `python scripts/gate_harness.py --rounds 6` | **exit 0**，`SUMMARY ok rounds=6`（`fixed/gate_harness.log`、`fixed/sweep_gate_harness.log`）；通道无撕裂、门与导出同真假、6 个毫秒时间戳互异 |
| 多轮探测·check→export | `python scripts/probe_rounds.py --rounds 6 --order check-export` | **exit 0，greens=6/6**（`fixed/probe_check_export.log`、`sweep_probe_ce.log`） |
| 多轮探测·export→check（反序） | `python scripts/probe_rounds.py --rounds 6 --order export-check` | **exit 0，greens=6/6**（`fixed/probe_export_check.log`、`sweep_probe_ec.log`） |
| 并发窗双通道叠压 | `python scripts/concurrent_window.py` | **exit 0**：窗内成功扫描 4/4、班况扫描增量 14、旁路错误 []、整批未过 0、`进程异常合计=0`（基线为 4）；`/api/status` 终态 `进程异常=0`（`fixed/concurrent_window.log`、`sweep_concurrent.log`） |
| 邻档禁串 | `python /tmp/lemmastep-work/neighbor_isolation.py`（连跑两次 P01 `E01 加法结合未收口` 抽测前后比对 P02） | **NEIGHBOR_ISOLATION PASS**（`fixed/neighbor_isolation.json/.log`、`sweep_neighbor.log`）：E01 两次核对通过（卡点缺口可见）；P02 始终 5/1、辅证绿、主辅不在卡点台、对读双绿、`异常条目=[]`、`邻包违规=[]`、门全绿、通道同世代、班况异常 0 |
| 前端页面通道 | `npm ci && npm run build`；`npm run dev`（8010 代理）后 curl 页面与 `/api` | 构建成功（dist 产物已留证后清理）；`fixed/frontend_channel.log`：首页 `<title>证阶</title>`/`#root`/`/src/main.jsx`；经 8010 代理 `/api/aux` 见 `P02 反转拼接辅证 已收口`；代理 POST check 主辅双绿、门全绿、通道同世代 |
| 系统 Python 启动兼容 | `python3 -m uvicorn app.main:app --port 13011`（依赖装在 user site） | 健康检查与 check 全绿，指纹世代与 13010 一致（确定性派生）；临时实例已停 |
| 最终总 sweep | `bash /tmp/lemmastep-work/final_sweep.sh` | `SWEEP_RESULT pass=6 fail=0`（`fixed/final_sweep.log`）；终态班况 `扫描次数 272 / 演练次数 20 / 进程异常 0 / 已收口 18 / 未收口 10 / 偷渡句 0` |

终态导出样例：`evidence/fixed/export_green_sample.txt`（五门全「过」，含 `主辅同票：反转拼接辅证=已收口；反转对合卡点=已收口` 与统一世代行，条目对读中两条均为 `· 已收口 · 期望是`）。

## 5. 负例（半截态必须错）

- **端到端负例（题面点名的「只刷辅证匣、主侧仍红」）**：临时把 `reverse_reverse_gap` 证明体退回 `sorry`（辅证证明保留），服务按文件实时扫描无需重启，运行 `/tmp/lemmastep-work/negative_capture.py`：
  - 辅证匣与对读辅行 = `已收口`；对读主行 = `未收口`；卡点台重新列出「反转对合卡点」而不含辅证；
  - `异常缺口` 门 **未过，实际=3**（期望反向异常 + 邻包快照缩小 + 主辅撕裂各计）；
  - 导出 `整包通过=false`、`门槛全绿=false`，正文主辅行如实写成 `辅证=已收口；主卡点=未收口`；
  - 脚本判定 **NEGATIVE_CONTROL PASS（半截态被正确判错）**，证据 `evidence/negative/onesided_aux_green_main_red.json/.log/onesided_export.txt`。
  - 取证后已用字节一致备份恢复 `ListStep.lean`（sha256 `d1365d54…b9764a`），恢复后即时扫描双绿，并重新跑了最终六轮核查（`six_rounds_final.*`）。
- **守卫单元矩阵**（独立进程直调 `对读票.主辅同票校验`）：辅红主绿、辅绿主红 → 均报 `主辅撕裂`；双红 → `主辅未同票收口`；双绿 → `[]`；缺行 → `主辅对缺行`；`同票校验` 双绿时无错误且三通道同世代。

## 6. 正确性要点对照题面

- **同票已收口**：P02 主（反转对合）辅（反转拼接）在同一次扫描快照中同为 `已收口`、台账同为 `期望收口=是`、导出同轮同列；任一半截态被 `主辅同票校验` + 接线后的导出闸 + 异常缺口门三重拦下。
- **偷渡命中为空**：全库 `偷渡句=0`（无 `axiom`/新增 `constant` 声明），`禁偷渡` 门每轮过。
- **摘要耗时 ≤ 8 秒**：实测单次扫描约 0.1–0.5s（无 lake 时走正则轴），门限 `收口耗时上限毫秒=8000` 每轮过。
- **班况异常保持零**：修复后所有探针（含两轮整批演练 + 旁线程叠压 + 负例前后）`/api/status 进程异常=0`、并发回执 `进程异常合计=0`。
- **禁止双真相 / 禁止只刷新一侧**：门槛、导出、对读、卡点台、辅证匣、证册廊全部由同一扫描文件集合驱动；导出闸与门槛同真假；三通道绑定到指纹派生的同一世代；六轮中五通道同轮截取结论一致。
- **三处同轮同结论**：对读栏（check 条目）、卡点台（gaps）、导出（summary 正文）在每轮核查中对主辅两标题给出相同状态；`gate_harness` 另以退出码 3/4 守护门-导出-通道一致性。
- **六轮时间戳可区分 / 指纹稳定**：毫秒时间戳 6/6 互异（脚本断言）；六轮指纹字符串完全相同（JSON 证据 `指纹` 字段）。
- **双通道**：13010 接口直连与 8010 Vite 代理页面通道对同一对标题给出一致状态。
- **邻档禁串**：P01 自然数阶 E01 抽测前后 P02 5/1 主辅双绿不被冲掉；其余 10 个邻阶卡点保持缺口且各自演练（E01/E03–E07）按「缺口可见」核对通过。

## 7. 复跑方式

```bash
# 后端（依赖已装于 /tmp/lemmastep-venv；系统 python3 的 user-site 也已装 fastapi/uvicorn/pytest）
cd /workspace/backend
python3 -m uvicorn app.main:app --host 127.0.0.1 --port 13010   # 默认 证明目录=/workspace/proofs、耗时上限=8000ms

# 测试与验收（仓库自带脚本，BASE 硬编码 127.0.0.1:13010）
python3 -m pytest /workspace/tests/test_surface_forced.py -v
python3 /workspace/scripts/gate_harness.py --rounds 6
python3 /workspace/scripts/probe_rounds.py --rounds 6
python3 /workspace/scripts/concurrent_window.py
python3 /tmp/lemmastep-work/six_round_check.py --rounds 6
python3 /tmp/lemmastep-work/neighbor_isolation.py
```

当前本会话内修复后服务仍在 `127.0.0.1:13010` 运行（venv 启动，日志 `/tmp/lemmastep-work/backend-fixed.log`）。

## 8. 关于 Lean 真编译的说明（诚实交代）

本沙箱**未安装** `lean`/`lake`/`elan`，且访问 GitHub release 二进制失败（elan 二进制下载 HTTP/2 流中断；Lean v4.14.0 独立 tarball `curl (52) Empty reply`；公共 GitHub 代理分别为空应答/404），因此未能在本机执行 `lake build`。所补证明严格按仓库 `lean-toolchain` 锁定的 **Lean 4.14.0** 语法与本仓既有风格（`induction ... with | nil | cons`、`calc`、`rw`、`rfl`、`simp`）构造，每个 `calc` 步的定义归约与重写方向均已逐行核对；`ListStep.lean` 无新增 `sorry/admit/axiom/constant`，两个目标定理体内已无缺口标记。应用的验收口径是 `scanner.py` 的锚点定理体正则扫描（检测 `sorry/admit/unimplemented`），该口径下两锚点均判 `已收口`，且这正是仓库自带 `tests/` 与 `scripts/` 的实际检查面（后端镜像 `python:3.11-slim` 也不含 Lean）。若评分环境有 Lean，可在 `/workspace/proofs` 执行 `lake build` 做最终真编译确认。

## 9. 改动文件清单（未提交，按惯例等用户明确要求再 commit）

- `backend/app/catalog.py`：P02 主辅两条 `期望收口 → True`（并把预置 CRLF 归一为 LF）。
- `backend/app/modules/对读票.py`：同快照同世代绑定 + 主辅同票守卫 + 稳定指纹世代。
- `backend/app/modules/导出闸.py`：导出与门槛全绿同真假 + 绑定同票 + 主辅备注行。
- `backend/app/modules/权威账本.py`：选定「扫描」权威轴。
- `backend/app/modules/并发窗.py`：开启演练窗旁路扫描。
- `backend/app/main.py`：移除导出谎绿回退；摘要时间戳毫秒化。
- `proofs/Lemmastep/ListStep.lean`：补齐 `append_nil/append_assoc/reverse_cons_nil` 与反转拼接辅证、反转对合主证明；保留 `length_map_gap` 缺口。
- `evidence/`：本报告与 baseline/fixed/negative 全部取证日志与 JSON（新增，未跟踪）。
