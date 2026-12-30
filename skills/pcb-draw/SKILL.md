---
name: pcb-draw
description: 画真实、可制造的 PCB —— 原理图、关键网络约束、布局、布线、DRC、KiCad 文件与 Gerber/坐标/BOM 打包。默认嘉立创EDA专业版（lceda-pro CLI 驱动已打开的桌面编辑器）；已有 KiCad 工程或需要程序化生成时用 pcbkit + kicad-cli。带甲虫飞控实测的端口化原理图风格、IPC-2221/JLCPCB 规则。Use when asked to design, draw, review or fabricate a PCB / 原理图 / 电路板, to route schematics into layout, or to check high-speed constraints.
license: MIT
metadata:
  version: "2.1"
  author: dsh
  merged: "2026-12-18 整合 jlc-eda-schematic + pcb-schematic-high-speed"
  priorities: "速度 > 美观 > 冗余够用（2026-12-31 用户要求）"
  requires: "python3 (numpy, Pillow); optional kicad-cli / lceda-pro desktop CLI"
---

# PCB 绘制：原理图 → 布局 → 验证 → 生产文件

## 设计优先级（最高规则，覆盖下文所有默认）

在「这个工程 / 这个 scale」（小型自用板、嘉立创EDA 原理图为主）下，用户明确要求按下面顺序取舍，**冲突时序号小的胜出**：

1. **速度第一** —— 尽快出图、出能打样的结果。优先批量脚本、复用现成网络名/端口模板；少来回确认、少做额外验证；先跑通再优化，不追求一次完美。
2. **美观第二** —— 版式整齐：对齐网格、功能分块、信号流左→右、电源在上地在下；位号/值/网络名清晰可读，线短直不交叉，同类元件成行成列。
3. **冗余「超过就好」** —— 载流、耐压、去耦、保护只要**高于**需求即可；不追求最优余量、不做冗余备份、不做多级保护、不过度降额。
4. **不必纠结选型是否"合理/最优"** —— 能买到、能画、基本参数达标就行；小封装/低价的倾向保留，但不是硬约束，不为了"合理性"推翻已能用的方案。

> 与下文「选型铁律」「原理图风格」「高速约束」「DRC 全过」等发生冲突时，**一律以本节 1→2→3 为准**。

两条路线，先选路，再读对应的参考。**永远不要只凭"我画完了"交差**：每条路线都有独立的验收动作。

## 先选路线

| 情形 | 路线 | 先读 |
|---|---|---|
| 新项目；在嘉立创EDA专业版**桌面客户端**里画原理图 / PCB | `lceda-pro` CLI → `invoke` → `eda.*` API | `references/lceda-pro-schematic.md` |
| 已有 KiCad 工程；或要程序化生成板子 + Gerber | `pcbkit` + `kicad-cli` | 本页 pcbkit 段 + `references/kicad-format.md` |
| 有高速 / 关键网络（USB、差分、时钟、ADC…） | 任何路线都**先写关键网络约束表** | `references/high-speed-constraints.md` |
| 只审图不改 | 对应路线的检查 + 看渲染 | `references/workflow.md` |

- 新项目默认走**嘉立创EDA专业版**；但 CLI / session / bridge **只有桌面客户端有**，在线网页版没有。
  没有客户端、或没开窗口 → 回退 pcbkit / KiCad 路线，并说明。
- 已有工程保持**原生格式**，不迁移。
- 同一张原理图只选一种网络标注形态：网络标签（`addNetLabel`）或端口符号（甲虫飞控的 Netport 风格），
  **不混用**。

## 路线 A：嘉立创EDA专业版（lceda-pro）

- `lceda-pro doctor` 看 `value.connected`；`session list` 找用户窗口（`origin:user`）附着，别另开空工程。
- 本地 `--help` / `doc api` / `doc format` 永远比文档权威；`invoke` 的 `ok:true` 只代表代码跑了，**要看 `value`**。
- 三条最容易翻车的：**桩线方向用「引脚 − 元件中心」**（不要用 `side/bodyBBox`）；**标签锚点必须正好落在桩线端点**；
  写后用 **wait 屏障**（`waitForAllDocsConsistent` 等画布、`waitForPersistReady` 等落盘），不要 sleep。
- 每画完一个电路块（≤20 个连接）立刻读网表 + 跑 DRC，再画下一块。
- 完整操作手册（布局模板、桩线公式、命名与位号、系统库速查、踩坑 / DRC 清单、两轮实测记录）：
  **`references/lceda-pro-schematic.md`**。

## 选型铁律（先于任何画法规则）

**① 小封装第一，② 低价第二**；功能与参数满足即止，不为"更大余量/更好品牌"付尺寸和价格代价。
手焊场景才让位（QFN ≥28 脚慎用，优先引脚外露封装）。完整判据、踩过的坑、选型五问见
`references/selection-rules.md`。

## 原理图怎么画（沿用甲虫飞控的既有风格）

来源：`甲虫飞控 · 集成设计版二代`（单页 A4，168 个对象里只有 44 个是真器件，其余 115 个是端口/电源符号）。
精确数据与可执行清单见 `references/schematic-style.md`。

**一句话原则：端口优先，线只当引线。** 先给网络起名，再在引脚旁放同名端口；不为"连通"拉长线。

- 线只画在「引脚 → 端口/标签」之间；超过约 25 mm 改成端口。**只走 0°/90°，不画 45° 斜线**。
- 端口朝向顺引线：左 0 / 右 180 / 上 90 / 下 270；端口名必须在图标之外（`off = 40 + 10 + w/2`）。
- 电源符号贴脚：同电压复用同一符号、改 Name 显示；GND、+3.3V、VCC、5.5V。
- 网络名照既有习惯，不要自创：`GND` `+3.3V` `VCC` `5.5V`；I2C `sda` `scl` 小写；
  `ADC A/B/C` 大写带空格；功能名用中文（`故障` `使能` `温度测量` `按键`）；调试 `SWCLK` `SWDIO` `TX` `RX`。
- 版式：单页、功能块松散分排；去耦电容排成一行（上 GND 下电源）；位号在左上、值在其下；
  需要解释就写一条中文批注，用括号给理由。
- 位号两套并存（按工程选一套）：`C_U9_1`（jlc-eda 实测，类型_所属芯片_序号）或 `U9C1`（服务对象+类别+序号）。
- 图上只显示**短值**（`100nF`、`10kΩ`、`PY32F002B`），长料号留给 BOM。
- 单位坑：**原理图坐标是 0.01 inch（10 mil），PCB 是 mil**；同一 `.eprj3` 两种标度，混用差 10 倍。

## 路线 B：pcbkit（KiCad 文件 + 程序化生成）

`pcbkit` 把一份 JSON spec 变成 `.kicad_pcb`、DRC 报告、预览图和 Gerber 包。

```bash
python -m pcbkit doctor                                    # what the machine can do
python -m pcbkit footprints                                # bundled land patterns (24)
python -m pcbkit width --current 1.2 --dt 10 --oz 1        # IPC-2221 sizing
python -m pcbkit build board.json -o out/board             # spec -> board + DRC + preview + fab
python -m pcbkit check out/board/x.kicad_pcb               # DRC an existing board
python -m pcbkit verify out/board/x.kicad_pcb              # cross-check against KiCad's own parser
```

`build` writes `x.kicad_pcb`, PNG/SVG previews, `gerber/`（Gerber + Excellon + `_pos.csv` + `_bom.csv` + zip）。
`verify` 用 KiCad 自带的 `pcbnew` 重新解析文件，逐焊盘对比中心 / 角度 / 走线 / 过孔数 —— 最强的一档校验。

### Workflow

1. **Extract the circuit before drawing anything.** 器件 + 封装 + 网络 + 每个电源网络的电压/电流。
2. **Size the copper.** `pcbkit width --current I`；spec 里写 `width`，或给 `current` 让 build 推。
3. **Place with the interface in the right place.** 连接器在板边、焊盘朝板内；去耦离引脚 ≤3 mm；
   电感远离反馈；安装孔离焊盘 ≥3 mm。先看封装局部焊盘方向（`--json`）。
4. **Route.** `build` 用 2 层 A* 布线；`"route": {"order": [...]}` 电源网络优先。
5. **Verify with something that is not the generator.** `pcbkit check` → `pcbkit verify` →
   `kicad-cli pcb drc --severity-all -o rpt.txt board.kicad_pcb` → 亲眼看 PNG。
6. **Only then** 交 `gerber/` zip，并说明哪些约束查过、哪些是假设。

### KiCad 格式硬约束（实测，详见 `references/kicad-format.md`）

- 写 `(version 20241229)`（KiCad 9 格式，10 能读；**KiCad 8/9 读不了 KiCad 10 的 20260206**）。
  KiCad 9 用 `(net N "NAME")` 表 + 数字引用；KiCad 10 用名字。写错 = "board load failed"。
- 焊盘 `(at x y angle)` 混坐标系：位置是封装局部未旋转坐标，**角度是绝对角**；写相对角 → 旋转器件焊盘方向错 → 短路。
- zone 没有 `filled_polygon` 就是没铜；KiCad 的 fill 是**一岛一多边形**，raster 铺铜拆成许多矩形会被判成许多铜岛。
- 默认约束：KiCad 单独打开时按 0.2 mm 间距 / 过孔 0.5-0.3 / 最小线宽 0.2 → pcbkit 设计值取 0.2 mm 间距 + 0.6/0.3 过孔。

### 工艺与设计规则（详见 `references/design-rules.md`）

| Item | JLCPCB 标准 | pcbkit 设计值 |
|---|---|---|
| track / space | 0.10 / 0.10 mm (1 oz) | 0.25 mm 默认，0.2 mm clearance |
| via | 0.2/0.45 常规, 0.15/0.25 极限 | 0.6/0.3 mm |
| annular ring / PTH ring | 0.125 / 0.25 mm | 0.13 / 0.25 mm |
| drill | 0.2 mm min, aspect ≤ 10:1 | 0.3 mm |

IPC-2221B：`I = k·ΔT^0.44·A^0.725`（k=0.048 外层 / 0.024 内层，A in mil²，1 oz = 1.378 mil）。
1 A / 10 ℃ / 1 oz 外层 = **0.30 mm**。电压间距见表 6-1 B4。封装几何取自 KiCad 官方库（`references/footprints.md`）。

## 审别人的板

- EasyEDA 工程：`lceda-pro` 的 `eda.*` API 读网表/DRC（见 `lceda-pro-schematic.md`）；
  `.eprj3` 文本格式可读（DOCHEAD / COMPONENT / LINE / PAD…），但**别在编辑器开着时直接改盘**。
- KiCad：`pcbkit check theirs.kicad_pcb --verbose`、`info`、`plot --view both`。
- 报告里把 **ERC/DRC** 与 **信号完整性证据** 分开写；没做就说 pending。

## Do not

- 不要凭空写封装尺寸；不要自创网络名（`sda` vs `SDA`、`ADC A` vs `ADCA` = 两个网，DRC 查不出）。
- 不要把"生成器自己的 DRC 全绿"当完工；至少两个独立检查，或明说只跑了一个。
- 不要承诺阻抗控制 / HDI / 控深 —— 本工具覆盖 1–4 层 FR-4 + 镀通孔；有高速项先查 `high-speed-constraints.md`。
- 不要默默换板厂；JLCPCB 的规则与别家不同。
- 不要用固定 sleep 等 EDA；不要在用户没让的情况关掉他打开的编辑器窗口。
- 原理图可读性是第一位的，不要为了工具好算而堆标签。

## 参考与来源

- `references/lceda-pro-schematic.md` · `schematic-style.md` · `selection-rules.md` · `high-speed-constraints.md` · `open-source-index.md`
- `references/kicad-format.md`（含实测附录 A.1–A.5）· `design-rules.md` · `footprints.md` · `workflow.md`
- 官方 CLI for AI https://prodocs.lceda.cn/docs/cli-for-ai.md
- 开源参考：anthropics/skills（渐进披露：metadata → SKILL.md → references 按需）；
  IxTechCrypto/kicad-skills；wenqiiizwq-creator/Autonomous-Schematic-Generation；MCviseron/dsh-eda-mcp
