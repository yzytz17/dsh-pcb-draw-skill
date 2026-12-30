# dsh-pcb-draw-skill

**A DeepSeek Harness skill for drawing real, manufacturable PCBs** — schematic capture, critical-net constraints, placement, routing, DRC and fabrication outputs.

一个面向 **DeepSeek Harness（DSH）** 的 PCB / 原理图绘制技能包：让 Agent 不只会"画图"，而是按可制造的工程流程交付——**原理图 → 关键网络约束 → 布局 → 布线 → DRC → KiCad 文件 / Gerber / 坐标 / BOM**。

> 本仓库整合了三条实战路线：`pcb-draw`（pcbkit 程序化生成 KiCad + Gerber）、`jlc-eda-schematic`（嘉立创EDA专业版 `lceda-pro` CLI 画原理图）与 `pcb-schematic-high-speed`（高速 / 关键网络约束）。

---

## 它能做什么

| 路线 | 适用场景 | 入口 |
|---|---|---|
| **A. 嘉立创EDA专业版** | 在 **桌面客户端** 里画原理图 / PCB（`lceda-pro` CLI → `invoke` → `eda.*` API） | `skills/pcb-draw/references/lceda-pro-schematic.md` |
| **B. pcbkit + KiCad** | 程序化生成：从 JSON 网表生成 `.kicad_pcb`、自动布局布线、DRC、Gerber/Excellon/坐标/BOM | `skills/pcb-draw/SKILL.md` + `pcbkit/` |
| **C. 关键网络约束** | USB、差分对、时钟、ADC… 先写约束表再动手 | `skills/pcb-draw/references/high-speed-constraints.md` |

**pcbkit 能力**（纯 Python，无需 KiCad 即可生成；`kicad-cli` 仅用于独立复核）：

- 板框 / 元件 / 焊盘的 KiCad 文件模型与 S 表达式读写
- 顶部+底部布线、过孔、铺铜、丝印绘制
- 按 **IPC-2221B** 计算线宽 / 载流、表 6-1 电气间距
- JLCPCB 规则 DRC（短路、间距、板边、丝印压焊盘…）
- **RS-274X Gerber、Excellon 钻孔、坐标文件（CPL）、BOM** 与一键打包
- 从官方 KiCad 封装库提取的焊盘图形（`pcbkit/fplib.json`）
- 示例：`examples/buck_3v3.json`（3.3 V 降压电路，完整走通）

**参考文档**（`skills/pcb-draw/references/`）：

| 文件 | 内容 |
|---|---|
| `design-rules.md` | IPC-2221 / JLCPCB 工艺规则、电流/间距/板厚/工艺能力 |
| `schematic-style.md` | 原理图绘制风格（端口化、功能分块、标注） |
| `lceda-pro-schematic.md` | 嘉立创EDA专业版 CLI 操作手册（布局模板、桩线公式、命名、系统库、踩坑清单） |
| `high-speed-constraints.md` | 高速 / 关键网络约束写法与检查点 |
| `selection-rules.md` | 选型规则 |
| `kicad-format.md` | `.kicad_pcb` 格式事实（70 KB） |
| `footprints.md` / `workflow.md` / `open-source-index.md` | 封装来源、工作流、开源参考索引 |

---

## 安装

### 方式 1：作为 DSH 插件 bundle（推荐）

```text
plugin_manager  action: install_bundle  target: <本仓库的绝对路径>
```

然后新开一个会话，`pcb-draw` 会出现在技能目录里（由 `cordis.patch.yml` 注册的文件系统 skill provider 提供）。

### 方式 2：只拿 skill 文件

把 `skills/pcb-draw/` 复制到你的 DSH skills 目录（例如 `~/.dsh/skills/pcb-draw/`），或直接让 Agent 读 `SKILL.md` 作为手册。

### 依赖

- Python ≥ 3.10，`numpy`、`Pillow`
- 可选：`kicad-cli`（独立复核 KiCad 原生 DRC）、`lceda-pro` 桌面 CLI（路线 A）

```bash
python -m pcbkit doctor          # 检查 Python / numpy / Pillow / kicad-cli
cd skills/pcb-draw
python tests/test_pcbkit.py      # 9 项自检：全部通过即可使用
```

---

## 快速开始（pcbkit 路线）

```bash
cd skills/pcb-draw
python -m pcbkit doctor
python tests/test_pcbkit.py
# 用示例 buck_3v3.json 生成板子：
python -m pcbkit build examples/buck_3v3.json -o out/buck_3v3   # 见 pcbkit/cli.py 的帮助
```

输出包括 `.kicad_pcb`、Gerber、钻孔、坐标、BOM 与 PNG 预览。

## 快速开始（嘉立创EDA 路线）

```text
lceda-pro.exe session list                  # 找 origin:user 的窗口，附着会话
lceda-pro.exe invoke --session <id> --code-file x.js
```

在 JS 里用 `eda.dmt_*` / `eda.sch_*` 放置器件、`addNetLabel` 打网络标签、`getNetlist('JLCEDA')` 读回网表验证。完整套路见 `references/lceda-pro-schematic.md`。

---

## 实战踩坑（写进 skill 的硬规则）

1. **桩线方向用「引脚坐标 − 元件中心」算**，不要依赖 `side` / `bodyBBox` 字段（不同符号不可靠）。
2. **网络标签锚点必须正好落在桩线端点**；放偏了 ≠ 连接。
3. **密集符号（10 单位引脚间距）不要拉长桩线**——长桩线会横穿相邻引脚，标签会被判到别的网络；直接锚在引脚坐标上最稳。
4. **每块电路 ≤ 20 个连接**：画一块 → 读网表 → 跑 DRC → 再画下一块。批量连线的错误极难排查。
5. **写完用 wait 屏障**（`waitForAllDocsConsistent` / `waitForPersistReady`），不要靠 sleep 撞运气。
6. **`invoke` 的 `ok:true` 只代表代码跑了**，务必再看 `value`（`placed / wired / err`）和网表。
7. 属性图元（网络标签）**无法通过 API 删除**——放错只能删掉下面的导线让它悬空，再重新拉线。
8. 多部件器件要按 `value.pins` 判断每个子单元归属；`getGeometry` 对每个单元都返回全部引脚。

---

## 仓库结构

```
.
├── package.json            # DSH plugin bundle 元数据
├── cordis.patch.yml        # 注册文件系统 skill provider
├── lib/index.js            # bundle 入口
├── LICENSE                 # MIT
└── skills/pcb-draw/
    ├── SKILL.md            # Agent 加载的操作指令（选路线 → 做 → 验收）
    ├── references/         # 规则 / 格式 / 手册 / 风格
    ├── pcbkit/             # 生成器（board, router, drc, gerber, plot, rules …）
    ├── examples/           # buck_3v3.json 完整示例
    └── tests/              # 9 项自检
```

## 许可

MIT License — 见 [LICENSE](LICENSE)。

## 致谢 / 合并历史

- v1：`jlc-eda-schematic`（立创EDA原理图脚本化绘制 + 踩坑清单）
- v1：`pcb-schematic-high-speed`（高速/关键网络约束）
- v2：`pcb-draw`（合并上述两者 + pcbkit 程序化生成 / DRC / Gerber 路线）——即本仓库内容

在甲虫飞控、K230D_AI视觉终端、RK3326 视觉最小系统、CH32V208 最小系统等实际项目上打磨。
