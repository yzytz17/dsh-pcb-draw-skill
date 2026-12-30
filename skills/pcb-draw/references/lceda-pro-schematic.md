# 嘉立创EDA专业版（EasyEDA Pro）原理图 / PCB 绘制

合并自三处：lceda-pro 官方 CLI 指南（2026-12 抓取）、`jlc-eda-schematic` 的 12-15/12-17 实测、
`pcb-draw` 里来自甲虫飞控与后续实测的端口化规则。**实测优先于文档**，冲突处见 §12。

## 0. 适用边界

- 这套 CLI / session / bridge **只有桌面客户端有**；在线专业版（网页）没有这个接口。
- 官方推荐：**半离线模式 + 本地 `.eprj3` 工程**，通过 CLI 的 `invoke` 调扩展 API 操作。
  `.eprj3` 是文件夹工程，与编辑器**双向同步**——不要绕过 API 直接改盘，会与编辑器抢写。
- 本地 `--help`、`doc api`、`doc format` 的输出永远优先于任何文档（官方文档自己会滞后）。
- 版本参考：本机 `lceda-pro` 4.1.128，位于 `D:\嘉立创EDA\lceda-pro\lceda-pro.exe`（已在 PATH）。

## 1. 连接与命令

```text
lceda-pro doctor                                        # 看连接：ok=true 还要看 value.connected
lceda-pro session list                                  # 已有窗口：origin(user/cli) + title + sessionId
lceda-pro open --path "C:/.../xxx.eprj3"                # 新开工程；不加 --path 是空窗口
lceda-pro invoke --session <id> --code-file x.js        # 在目标窗口执行 JS（大段代码必须用文件）
```

- 用户自己开的窗口 `origin` 是 `user`，标题形如「工程名 | 嘉立创EDA(专业版)」。
  **优先附着用户窗口**，不要另开一个空工程去画。
- `invoke` 的 JS 是 **async 函数体**：用 `return` 返回 JSON 可序列化的值，可直接 `await`。
  传参用 `--args '{"a":1}'` → 代码里读 `__CLI__.args`。
- `--code` 受 Windows 命令行 ~32KB 限制，长脚本用 `--code-file`（或 `-` 读 stdin）。
- `--timeout` 默认 60000ms；超时后代码**不会停**，只是结果被丢弃。
- **PowerShell 捕获不到它的 stdout**：一律 `| Out-String`，或改在 bash 里跑。
- 路径用正斜杠 `C:/Users/...`，避免转义问题。

### 返回信封

```json
{"ok": true, "value": {...}, "logs": [], "durationMs": 12}
{"ok": false, "error": {"code": "EXECUTION_ERROR", "message": "..."}}
```

- 任何命令先看顶层 `ok`。
- **`invoke` 的 `ok:true` 只代表代码跑完了，不代表业务成功**——必须检查 `value`。
- `format validate` 也是顶层 `ok:true` 而 `value.ok:false` 的情形（看 `value.problems`）。

## 2. 等待：用屏障，不要 sleep

官方明列四个等待屏障，**不要混淆**，也不要用固定 sleep 代替：

| API | 等的是什么 | 何时用 |
| --- | --- | --- |
| `SCH_SourceDocument.waitForPersistReady({projectId, docIds?, timeoutMs?})` | Source 数据落盘（`.esch2` 可读） | Source 写完、读盘、关工程、交接文件 |
| `SCH_Document.waitForAllDocsConsistent()` | 画布/拓扑重建 | DRC、网表、region、渲染图之前 |
| `DMT_Project.waitForReady()` | 工程树就绪 | `createProject()` / `openProject()` 之后 |
| `DMT_EditorControl.waitForDocumentReady(tabId)` | 某个文档/标签页打开完成 | `openDocument()` 之后 |

- `waitForPersistReady` 的 `timeoutMs` 默认 30000，最大 120000；`PERSIST_TIMEOUT` 可重试，
  `PERSIST_FAILED` 是真失败，云工程返回 `{notApplicable:true}` 也算成功。
- 网表/DRC 是异步刷新的；官方说通常约 1 秒。**先做屏障等待，再看结果**。
- 打开工程不等于打开页面：操作文档层 API 前先 `openDocument` + `waitForDocumentReady`。

## 3. 工作流（原理图，含 DRC）

1. 附着目标窗口 → 确认工程/原理图/页名，确认**图纸尺寸**（标题栏 `Page Size`，常见 A4）。
2. 按 §4 模板规划布局坐标——**必须落在图框内**。
3. 放置该电路块的全部器件（主体 + 外围），立刻设置 `Value` / `Name`（§6）。
4. 按 §5 公式逐块拉桩线、打标签。
5. **立刻读网表**核对该块（`eda.sch_Netlist.getNetlist('JLCEDA')`，看 `components[*].pinInfoMap[*].net`）。
6. 跑一次 DRC：`eda.sch_Drc.check(true, false, true)`，按 §9 解读。
7. 通过后再画下一块。**一次只画一个电路块（≤20 个连接）**。

批量：一次 invoke 建议 20–25 个器件；大页面全页扫描要几十秒，尽量少做。

## 4. 布局规则（12-15 实测踩坑得来）

| 角色 | 位置 | 间距 |
| --- | --- | --- |
| 主体（连接器/IC） | 块中心 | — |
| 电源类（去耦电容） | 主体**左侧竖列** | 同列 y 间隔 40 |
| 信号类（上拉/分压/限流） | 主体**右侧竖列** | 同列 y 间隔 35–70 |
| 晶振及负载电容 | 晶振居中，两电容分列 x±140 | — |

- 同列间距 35–70；**跨列 ≥150**；**电路块之间 ≥400 空白**。
- 电源 IC：芯片居中，输入电容在下（y+150），输出电容另一侧，调节电阻（PROG/FB）放右侧一列。
- **图纸边界**：所有器件/导线/标签必须在图框内，否则 DRC 报 `OBJECTOUTSIDESHEET`。
  空间不够时先保「不超框、不重叠」，400 空白是上限不是下限；实在要大图先改 Page Size。
  A4 下晶振块整体至少留 40 边距；一个 A4 放 3 个电路块够用。
- 草稿坐标可用「图单位」：原理图单位是 0.01 inch（10 mil），原点在图框左下、y 向上，A4 = 1170×825。

## 5. 引线与端口（核心）

### 5.1 桩线

1. **桩线长度 30**，每个引脚单独一根，绝不共用。
2. **方向必须用「引脚坐标 − 元件中心坐标」判定**，不要用 `getGeometry()` 返回的 `side` / `bodyBBox`：

```js
const dxp = p.x - comp.x, dyp = p.y - comp.y;
let dx = 0, dy = 0;
if (Math.abs(dyp) >= Math.abs(dxp)) dy = dyp < 0 ? -1 : 1;   // 上脚向上、下脚向下
else                               dx = dxp < 0 ? -1 : 1;   // 左脚向左、右脚向右
const ex = p.x + dx * 30, ey = p.y + dy * 30;
const rot = dx < 0 ? 0 : (dx > 0 ? 180 : (dy < 0 ? 90 : 270));
```

> **踩坑实录**：用 `p.side` / `bodyBBox` 判方向时，竖放电容两脚方向会**完全反过来**
> → 桩线重叠、标签串位 → `C.1→GND`、`C.2→$1N5` 悬空。改用「引脚−中心」后立刻正确。

3. 竖放的两脚元件：上脚向上、下脚向下；横放元件：左脚向左、右脚向右。
4. **标签/端口锚点必须正好落在桩线外端点**，否则不参与网络。
5. 同一网络的不同引脚各自拉线、各自挂标签，不要一根线串多脚（会生成多余 junction）。

### 5.2 用「网络标签」还是「端口」

- **`addNetLabel`（网络标签）**：轻量，jlc-eda 的实测工作流用的就是它。
  `await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...P, net: '3V3', x: ex, y: ey, rotation: rot })`
- **Netport 符号**（甲虫飞控的「端口化」画法，`Netport-IN` 等）：原理图上每个网络两端各一个。
- **同一张图只用一种**，别混用。网络名只写在标签/端口上，**导线不挂网络名**（实测：只设端口 Name，
  `wire.add(line)` 不传 net，网表照样认）。
- 端口朝向必须顺着引线：基准角 **左 0 / 右 180 / 上 90 / 下 270**（`Netport-IN` 实测值）。
- 端口锚点距引脚 25–35 单位（约 6–9 mm）；同一器件侧的多条引线拉齐成「端口栏」，
  列内间距取 10 的整数倍。**对齐与贴近冲突时对齐优先**。
- 端口名称**必须落在图标之外**：`off = 40 + 10 + w/2`，`w = Σ(全角 11, 半角 6)`。
- 端口不保留位号：`updateAttribute(key:'Designator', keyVisible:false, valueVisible:false)`。
- 电源符号贴脚更近：普通网络标签距引脚 25，**电源/GND 距引脚 10**。
  角度在基准角上换算：**GND 逆时针 −90°**（`(base+270)%360`），**电源顺时针 +90°**（`(base+90)%360`）。
  **角脚例外**：芯片左下/右下角的 GND、左上/右上角的电源保持正常姿态（GND 朝下、电源朝上）。
- **相邻引脚同网络直接短接**，不要各放一个同名端口（重复标签是噪音）。
- **每个网络两端都要有端口**；移动器件后回读网表，出现 `$1Nxx` 自动名说明端口掉了，必须补回。
- **串联器件的中间节点不单独立网**：只有「端口—串联器件—串联器件—端口」时，中间那段不要造新网名，
  器件摆成首尾相邻、一根短线直连；只有分支点才需要命名。
- **串联元件默认正放（rotation=0），但旋转服从走线**：若某段连接因朝向不得不画 90° 折弯、或元件
  引脚没法直对目标、或电容电源脚朝上/GND 脚朝下做不到，就该转过来。省一个折线就值得转。
- 竖放电容 GND 脚朝下、电源脚朝上；若 GND 符号被迫画在上方，说明该转 180°。
- **相邻引脚同网络短接**；同网络去耦电容上下间距 25（2.5 格）。
- 器件按功能聚类：同功能堆成一块（块内间距 35–40），小件跟着它服务的模块走
  （背光电阻贴屏座、限流电阻贴接口）。

## 6. 命名、位号与值

### 6.1 网络名

- 电源轨：`VBAT` / `3V6` / `3V3` / `1V5` / `1V0` / `1V8` / `GND`（jlc-eda 实测项目），
  或 `GND` / `+3.3V` / `VCC` / `5.5V`（甲虫飞控）。**同一工程统一一种写法**。
- 甲虫飞控的其余习惯：I2C `sda`/`scl` 小写；模拟通道 `ADC A`/`ADC B`/`ADC C`（大写+空格）；
  功能名用中文 `故障`/`使能`/`温度测量`/`按键`；调试 `SWCLK`/`SWDIO`/`TX`/`RX`。
- 总线前缀按用途区分（TF 用 `SD_*`、WiFi 的 SDIO 用 `SDIO_*`）。
- 同一网络两个名字（`3V3` 与 `+3.3V`）会被判 `ONENETNAME` / `GLOBALNETSHORTED`——全图统一一种名字。

### 6.2 位号（两套并存，按工程选一套）

- **jlc-eda 实测**（12-15/12-17）：阻容 `<类型>_<所属芯片>_<序号>`，如 `C_U9_1`、`R_U9_1`、`L_U9_1`、`X_U3_1`、`Y_U5_1`。
- **pcb-draw 工程实测**：`<服务对象><类别><序号>`，如 `U9C1`（芯片 U9 的去耦）、`M1R1`、`K1R1`、`J1D1`、`Y1C1`。
- 两套都表达「归属」。**同一工程只用一种**；建新板时问一句或看工程里现有位号。
- 去耦电容要能看出服务哪颗芯片（前缀/归属）；`U9C1` 或 `C_U9_1` 都是这个意思。

### 6.3 值显示

- 图上显示**短值**，不是长料号：`100nF`、`1µF`、`10µF`、`12pF`、`10k`、`1k`、`91k`、`510k`、`1µH`、`24MHz`、`40MHz`。
- 电阻 `1kΩ`、MOS `SI2302`、MCU `PY32F002B`、晶振 `32MHz`、连接器 `FPC8P`——**一律不用 `={Manufacturer Part}`**。
- 写法：`update({ properties: { Value: '10µF', Name: '={Value}' } })`（Name 用公式引用 Value）。
- 长料号留在 `Manufacturer Part` / `Supplier Part` 字段里，采购信息交给 BOM。
- 横放无源件（C/R/D）的位号数值布局：位号在图标上方 10、左侧 20（`-20,-10`），
  数值在位号上方 10、右侧 20（`0,-20`），同列排列时位号成列、数值成列。
- 改 `Value` 可能触发 `ATTRMATCHCODE`（属性与库不匹配）——警告，不影响电气，可忽略。

## 7. 放置与连线 API 速查

```js
const P = { projectId: PID, schematicName: 'SchematicNN', pageName: 'P1' };

// 放器件
const a = await eda.sch_SourcePrimitiveComponent.add({
  ...P, libraryUuid: LIB, name: 'TPS631000DRLR', x, y, designator: 'U9',
});

// 读引脚（多部件器件每个单元都返回全部引脚，要用 value.pins 判断归属）
const g = await eda.sch_SourcePin.getGeometry({ ...P, primitiveId: a.value.primitiveId });

// 拉桩线 + 打标签
await eda.sch_SourcePrimitiveWire.add({ ...P, line: [p.x, p.y, ex, ey] });
await eda.sch_SourcePrimitiveAttribute.addNetLabel({ ...P, net: '3V3', x: ex, y: ey, rotation: rot });

// 验证网表（引脚网络在 components[*].pinInfoMap[*].net）
const raw = await eda.sch_Netlist.getNetlist('JLCEDA');
```

- **多部件器件**：`add` 接受 `subPartName`（形如 `LM358_C329455.2`）。放一颗后用 `get` 返回的 `subPartName` 与
  `getGeometry` 的引脚数判断：返回 `.1` 且给出整颗芯片全部引脚 → **单部件符号**，不用再放别的 part；
  需要多 part 的器件必须逐个 `subPartName` 放置，否则器件不完整。
  本库 `LM358`(C329455) 与 `NE5532` 都是**单部件**；`74HC00` 搜不到（`DEVICE_NOT_FOUND`），别写死。
- **删改重做**：`eda.sch_PrimitiveWire.delete(wireId)`、`eda.sch_PrimitiveAttribute.delete(attrId)`、
  `eda.sch_SourcePrimitiveComponent.remove({...P, primitiveId})`、`eda.sch_Document.importChanges(true)`（从 PCB 反导）、
  `eda.sch_Document.waitForAllDocsConsistent()`（等画布）。
  旧说法「属性图元不可删除」不准确——走线/标签都能删了重拉，不必推倒整块。

## 8. 系统库速查（libraryUuid `0819f05c4eef4c71ace90d822a990e87`）

| 用途 | 器件名 |
| --- | --- |
| 0.1µF / 1µF / 10µF / 12pF | `CL05B104KO5NNNC` / `CAP,MLCC,X5R,1uF,10V,10%,SMD0402,ROHS` / `CL10A106KP8NNNC` / `0402CG120J500NT` |
| 10k / 1k / 91k / 510k | `0402WGF1002TCE` / `0402WGF1001TCE` / `0402WGF9102TCE` / `0402WGF5103TCE` |
| 1µH 电感 | `LQH32CN1R0M23L` |
| 24M / 40M 晶振 | `X322524MOB4SI` / `40MHZ` |
| TF 座 / 8P FPC / Type-C | `TF-01A` / `SMTFPC连接器0.5MM间距翻盖8PIN` / `Type-C-TOP` |
| 3.3V LDO (SC70-5) | `TLV70033DCKR` |
| MCU (QFN20) | `PY32F002BF15U6TR` |
| 双运放 (SOP-8，单部件符号) | `LM358` |
| 4P 1.0mm 连接器（带 2 固定脚） | `1.0WT-4P` |
| LED 0603 红 | `LED灯,0603,红色` |
| 贴片轻触按键 | `贴片按键(轻触开关)` |

找不到的型号：用同封装等价符号放置，再 `update({properties:{'Manufacturer Part':..., 'Supplier Part':...}})` 改 MPN/LCSC。

## 9. 踩坑清单 / DRC 解读

1. 桩线方向用中心坐标，不用 `side`/`bodyBBox`（§5.1）。
2. 标签锚点必须正好在导线末端；落在中间或空白都不参与网络。
3. 多部件器件：用 `value.pins` 过滤所属单元；子单元必须全部放置。
4. 批量连线会污染：按电路块（≤20 个连接）逐块画、逐块验网表。
5. 间距不足会串网：70 在密集区会干扰，阻容之间至少 100–140。
6. 两个网络名落在同一导线上 → 并成一个网络（等于短接）；改名先确认旧标签失效。
7. 同一网络两个名字 → `ONENETNAME` / `GLOBALNETSHORTED`。
8. 超框 → `OBJECTOUTSIDESHEET`。
9. 连接器固定脚/屏蔽脚没接 → `CHECKFLOATPIN`（正常；要消掉就接 GND）。
10. 4 脚晶振的 2 个 GND 脚也要各拉一根桩线标 `GND`（`X322524MOB4SI`：1=OSC1、3=OSC2、2/4=GND）。
11. `SHOWDANDLING` → 有悬空残线（删掉）。
12. 生成网表是异步的：先等屏障（§2），再读。

## 10. PCB 侧（同工程）

- **PCB 单位 mil**；`layerId 1` = 顶层，`11` = 板框层（`POLY` + `layerId 11` / `polyType BOARD_OUTLINE`）。
- 角度：API 逆时针为正；**原理图文件里 `COMPONENT.rotation = (360 − API angle) % 360`**，PCB 的 `COMPONENT.angle` 跟 API 一致。
- PCB/DMT 的 Source 类在 `doc api` 里多标 `@alpha` 或查不到签名：**以本机 `doc api` 为准，别照抄文档**。
- 手写 `.eprj3` 文件时：先 `doc format --class-name <T>` 读字段，写前 `format validate --file` 校验；
  库文档（SYMBOL/FOOTPRINT/DEVICE）从编辑器导出里取，别手写；板框/规则模板复用编辑器生成的。
- `PCB_Drc.check()` 还会比对原理图网表与 PCB 网表——两边一致才过。

## 11. 实测记录（可信度来源）

- **Round 1（12-15）**：`Skill验证板`（工程 `14add300493543f188006fc86a2b7db5`）画
  TLV70033 + PY32F002B + 去耦/上拉/LED/按键，9 器件 25 桩线。第一次竖放两颗 1µF 电容接错，
  根因是 `side/bodyBBox`；改中心公式后 7 个网络全对。DRC 剩 16×超框等。
- **Round 2（12-17）**：本地副本 `skill_r2` 画 LM358（A 缓冲+B 反相放大）+ 24MHz 4 脚晶振（2×12pF）+ 4P 连接器，
  8 器件 / 26 桩线 / 8 网络：方向公式全对、4 脚晶振 4 脚全对、0 个超框、网表 8 网全对；
  DRC 仅 1×`ATTRMATCHCODE` + 1×`CHECKFLOATPIN`。
- 甲虫飞控「集成设计版二代」实测风格见 `schematic-style.md`。

## 12. 与官方文档的差异记录（裁决）

| 点 | 官方指南说 | 实测/我们的裁决 |
| --- | --- | --- |
| 引脚方向 | `getGeometry` 返回 `side/length/direction/bodyBBox`，照它布线 | **方向用「引脚−元件中心」**；`side/bodyBBox` 对竖放元件会反（12-15 实测）。坐标仍用 `getGeometry` 给的，不自己算 |
| 写入后等多久 | 用 wait 屏障，别用固定 sleep | 采纳官方：`waitForAllDocsConsistent()` 等画布、`waitForPersistReady()` 等落盘。旧的「等 1 秒」作废 |
| 通道 | 在线/网页版没有 session/bridge | 要 CLI 就用**桌面客户端**；在线版只能人工操作 |
| 直接改盘 | `.eprj3` 双向同步，别与编辑器抢写 | 用 API（invoke）；除非做离线生成 + `format validate` + 重开核对 |

## 13. 参考（开源 / 官方）

- 官方 CLI for AI：https://prodocs.lceda.cn/docs/cli-for-ai.md （或 `lceda-pro --help` / `doc api`）
- lceda-pro CLI 中文页：https://prodocs.lceda.cn/cn/api/guide/cli.html
- 开源 skill 的渐进披露做法（metadata → SKILL.md → references 按需加载）：https://github.com/anthropics/skills
- KiCad agent skills（验证优先、DFM 规则、闭环布线）：https://github.com/IxTechCrypto/kicad-skills
- KiCad 原理图生成/评审 skill（结构化电路、避障布线、ERC/网表/渲染验证）：https://github.com/wenqiiizwq-creator/Autonomous-Schematic-Generation
- DSH ↔ 嘉立创EDA MCP（官方透传）：https://github.com/MCviseron/dsh-eda-mcp

---

## 补：一条被删掉的硬规则要留在这里

**原理图是给人看的，可读性优先级最高**，高于任何工具校验能力。不要为了「让工具算得通」去增加标签、
符号或说明；网络名只写在端口和电源符号上，母线和串联短接保持纯几何。判断一张图对不对，
唯一标准是人能不能一眼读懂，而不是网表能不能自动核验。