# 开源参照：抓到了什么、吸收了什么、没吸收什么

2026-12-18 用 GitHub HTTPS 归档（codeload）下载，落在 `D:\DSH PCB\skill-research\oss\`。
本机没有可用的 `git.exe`（`D:\Git` 里只有 GitHub Desktop 安装包），所以没有 git 历史，只有快照。

| 仓库 | star | 许可 | 本地 | 一句话 |
|---|---|---|---|---|
| [anthropics/skills](https://github.com/anthropics/skills) | ~20.9 万 | — | `oss\skills\skills-main` | 官方 skills 集合，含 `skill-creator`：skill 写法的事实标准 |
| [IxTechCrypto/kicad-skills](https://github.com/IxTechCrypto/kicad-skills) | 15 | MIT | `oss\kicad-skills\kicad-skills-main` | 8 个 KiCad 10 skill + 路由/导出/3D 脚本 + evals |
| [wenqiiizwq-creator/Autonomous-Schematic-Generation](https://github.com/wenqiiizwq-creator/Autonomous-Schematic-Generation) | 3 | MIT | `oss\Autonomous-Schematic-Generation\...-main` | KiCad 原理图自动生成与评审 skill（含可读性标准、脚本、测试） |
| [MCviseron/dsh-eda-mcp](https://github.com/MCviseron/dsh-eda-mcp) | 10 | Apache-2.0 | `oss\dsh-eda-mcp\dsh-eda-mcp-main` | DSH ↔ lceda-pro 的 MCP 插件（代理官方 `--mcp stdio`） |

上一轮凭搜索片段引用的这几条，抓到源码后核对：**都真实存在、描述相符**。

## 吸收进 skill 的

1. **`SKILL.md < 500 行` 是经验线**（skill-creator 原文：`<500 lines ideal`，超了就把细节挪一层并留指针）。
   我们的入口从 239 行压到 135 行、9.5 KB，细节放 8 篇 `references/`——正好是对的做法。
2. **板子「症候分类」先于布线**（kicad-skills/kicad-core 的 Step 0）：
   大电流 / 高速数字 / 低功耗射频，各自先加载对应的约束再说别的。已摘进 `high-speed-constraints.md` §0。
3. **回流路径规则**（kicad-highspeed）：不跨平面分割；换参考层时信号过孔旁 <1 mm 放地缝合孔；
   走线离相邻层反焊盘（antipad）×3H；串扰间距 ≥ max(2W, 3H)；差分对内等长 ≤5 mil。
   已摘进 `high-speed-constraints.md` §7，**并标明是第三方数值、以板厂叠层计算器与数据手册为准**。
4. **可读性优先**（ASG）：优先可见的局部连接，有意义的电源轨/标签才用；远程标签是明确选择，
   不是走线失败后的退路；不要自动给每根导线加标签。这是与甲虫飞控「端口优先」不同的取向，
   作为**另一派做法**记在 `high-speed-constraints.md` §8，不覆盖我们已有的实测风格。
5. **重画时电气不变**（ASG）：重画前后导出网表逐脚比对、保存源文件哈希；只改几何不动器件身份。
   与我们的「每块画完立刻读网表」一致。

## 没吸收 / 只作索引的

- kicad-skills 的自动布线工具链（TraceMaker / FreeRouting / OR-Tools CP-SAT 布局、PCBWorld 评测）：
  依赖它的 `tools/` 与外部求解器，本次**没有在本机装、没跑过**，所以不写进操作步骤，只留仓库链接。
- 它的高流/射频 pack 里的具体叠层与线宽数字：是二手经验值，没有在本机用板厂计算器核过，只在索引里提一句。
- dsh-eda-mcp 插件：可用但**没有安装**（会改 profile、多出 MCP 工具）。
  它是 `lceda-pro --mcp stdio` 的代理，要求客户端 ≥4.1.70（`waitForAllDocsConsistent` 需 ≥4.1.118）；
  本机 4.1.128 满足；在线版不支持。需要它时再装。
- ASG 的整套多 agent 流程（架构师/块设计/检查员）：体量大，方向是 KiCad 原理图生成，我们没有接。

## 注意

这几个仓库的文档都是**第三方说法**，与官方 CLI 文档、我们自己的实测冲突时，裁决顺序是：
本机 `--help`/`doc api` → 我们的实测 → 官方文档 → 第三方仓库。
