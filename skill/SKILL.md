---
name: diagram-kit
description: "结构化配图生成：手写 SVG + 无头浏览器渲染成 PNG，覆盖架构图/流程图/泳道图/时序图/柱状图/堆叠图/瀑布图/阶梯图，含视觉规范与布局硬规则，可复用到文档与申报材料配图。"
---

# diagram-kit · 结构化配图生成（架构图 / 流程图 / 图表）

> English quick reference: [`SKILL.en.md`](SKILL.en.md) — decision path, layout rules and the full template list in English.

把"一张能贴进 Word / Wiki / PPT 的图"从 30 分钟的手工排版压缩成"改一个 Python 字典 + 跑一条命令"。

**适用范围**：架构图、分层图、端到端流程图、泳道图（角色 × 阶段）、时序/链路时间轴、柱状图、堆叠占比图、瀑布图（贡献拆解）、阶梯图、状态机、数据表图。

---

## 0. 什么时候用

用户提到：画架构图、画流程图、画时序图、画泳道图、画对比图、把数据画成图、给文档配图、申报材料配图、Wiki/PPT 配图、把表格可视化。
或用户给了数据（几组数字）希望"出张图"。

**不要用**这类技能的场景：需要写实照片/插画（用文生图）、纯数据计算（用 pandas + 表格）、需要 mermaid/graphviz 语法（本工具是手写 SVG，更可控）。

## 1. 工作流（固定四步）

1. **定结构**：先问清/判断图类型与元素（几个框、几行数据、几条箭头），把内容写成 Python 里的 `list`/`dict`。
2. **套模板**：从 `templates/` 复制最接近的一份，改数据与文案（不要从零写 SVG）。
3. **渲染**：`python scripts/render_svg.py out.svg --png fig.png --width 1600 --height 900`
   （脚本会自己找 Edge/Chrome，2 倍分辨率截图，返回图片绝对路径）
4. **自检**：必须用图片查看工具看一眼，检查：文字溢出方框、标签互相压、图例遮挡、箭头穿过文字、右边界截断。有问题改坐标重渲染，通常 1–3 轮。

## 2. 视觉规范（改图前先读，保证多张图风格一致）

| 项 | 值 |
|---|---|
| 字体 | `Microsoft YaHei, Segoe UI, sans-serif`（中文必须，否则 Word 里乱码/回退） |
| 主色 | `#2E75B6`（蓝）｜深标题 `#1F3864`｜浅底 `#EAF2FB` / `#F8FBFF` |
| 语义色 | 绿 `#2E8B57`（已完成/正向）、橙 `#C55A11`（风险/待办）、红 `#C00000`（问题/阻断）、灰 `#6B7280`（说明文字） |
| 字号 | 标题 24–26｜小标题 15–17｜正文 12–13.5｜脚注 12.5–13｜框内数字 14–16 |
| 画布 | 常用 1500×700、1600×900、1700×900；横排 6 个块约 1600–1700 宽 |
| 卡片 | `rx=10`、`stroke-width=1.6`、浅底 + 同色描边；标题加 40px 高色带（opacity 0.14） |
| 箭头 | `stroke-width=1.8`，marker 三角，双向/虚线用 `stroke-dasharray="6 5"` |
| 留白 | 画布四周 ≥60px；卡片之间 ≥24px；标题下方 ≥30px 再放图例 |
| 脚注 | 每张图**必须有**一行"说明：口径/来源/单位"，放在底部 y=h-40 附近 |

## 3. 布局硬规则（踩过的坑，直接照做）

0. **容器尺寸必须能由数据推出来**（优先级最高的一条）。
   ```python
   MAX_ROWS = max(len(nodes) for _l, nodes in LAYERS)
   CELL_H = HEAD_H + PAD_TOP + (max(len(c[4]) for c in CELLS) - 1) * STEP + PAD_BOTTOM
   H = BLOCK_BOTTOM + CALLOUT_H + FOOTNOTE_ROOM
   ```
   凡是"用户会增删条目"的列表（表格行、卡片、要点、示例键、注释），画布高度、
   行高、带高都要从 `len()` / `max(len())` 算出来，**不要写死数字**。
   写死会以两种方式坏掉：
   - 加一条 → 内容压出画布（`check_svg` 能抓到，但要等渲染时才发现）；
   - 加一条 → 文字顶穿卡片/带子（**任何检查都抓不到**，只能靠这条规则）。
   这条规则来自 4 次真实返工：`swot`（第 5 条要点顶穿象限）、`adr_card`（脚注被结论带压住）、
   `story_map`（第二行卡片溢出 MVP 带）、`api_contract`（第 5 个错误码把表格顶出画布）。

   确实无法推导时（环形/雷达/树图等结构固定），就**加断言报错**而不是静默画坏：
   ```python
   if len(SEGMENTS) > MAX_SLICES:
       raise ValueError(f'扇区 {len(SEGMENTS)} 个，超过色阶能区分的 {MAX_SLICES} 个；改用 treemap.py')
   ```
   改完数据后务必重新跑：`python templates/xxx.py --theme blue` +
   `python scripts/check_svg.py "templates/xxx*.svg" --strict`。
   仓库根另有 `python tools/audit_fixed_sizes.py` 可列出"仍是固定画布 + 按数据排布"的模板。

1. **文字永不溢出**：中文按每字 ≈ 字号 px 估算宽度；方框内文字宽度 ≤ 框宽 − 32px。长句手动拆成多行（`text()` 逐行画），不要指望自动换行。
2. **标签不压线**：横向箭头上的文字放在箭头上方 10px；多段箭头文字错开 y。
3. **图例放右上角空白处**，不要压在第一行卡片上方；图例与首个元素至少间隔 40px。
4. **小色块也要标数值**：堆叠图/条形图里宽度 < 42px 的段落，把数值放到条右侧统一列出（如 `2-4 分 94.0% ｜ 1 分 3.0% ｜ 0 分 3.0%`），否则读者看不到数。
5. **台阶/阶梯图**：每级卡片宽度 ≤ (画布宽 − 左边距) / 级数 − 间距；文字按固定行拆（每行 ≤ 20 字），不要动态截断（会切断英文单词）。
6. **回流虚线**：走画布最外侧（底部或顶部），不要穿过内容区；箭头端点在起点卡片外侧 100px 处。
7. **固定文案放顶部常量**：`TITLE` / `SUBTITLE` / `NOTE` 写在 `W, H` 之后，`frame()` 和
   `footnote()` 只引用常量。要出英文（或改口径）时只动这三行，不必进 `build()` 找字符串。
8. **每张图单独一个函数**，函数返回 SVG 字符串；`main()` 里列 `[(文件名, svg), ...]` 统一渲染 —— 便于批量改数重出。

## 4. 目录结构

```
diagram-kit/
├── SKILL.md                 # 本文件（助手执行细则）
├── README.md                # 人看的：安装、快速上手、分享给同事
├── scripts/
│   ├── diagram_lib.py       # 原语库：svg_open/text/box/hbox/arrow/callout/legend/hbars/stacked/waterfall
│   ├── render_svg.py        # SVG/HTML → PNG（Edge/Chrome headless，2x）
│   ├── svg_a11y.py          # 无障碍契约注入（role/title/desc）
│   └── check_svg.py         # 自动质检：越界/斜线/重叠/预算/字体
├── templates/               # 可直接跑的模板（见下方速查表）
└── references/
    └── style-guide.md       # 完整规范 + 常见返工点 + Word/Wiki 插图尺寸
```

## 4.1 模板速查（按场景选）

| 场景 | 模板 | 说明 |
|---|---|---|
| 分层架构、能力分层 | `arch_layers.py` | 层标题 + 每层 N 张卡片，层内横向箭头 |
| 角色 × 阶段的任务分工 | `swimlane.py` | 四泳道六阶段，`TASKS` 一个元组一张卡 |
| 通用流程（含判定分支） | `flowchart.py` | 起止胶囊 + 处理卡 + 判定菱形，分支左右分开、连线正交 |
| 测试策略（分层成本） | `test_pyramid.py` | 梯形分层 + 用例占比/耗时 + 冰淇淋甜筒反模式 |
| Agent 循环（ReAct / 工具调用） | `agent_loop.py` | 规划→调工具→观察→评估，外圈回路 + 右下硬预算 |
| 发布流水线（阶段/门禁/失败率） | `ci_pipeline.py` | 横向阶段卡 + 门禁说明 + 失败占比条（≥8% 橙、≥20% 红） |
| 改造前后对比（柱状 + 堆叠） | `bars_compare.py` | 上：分组柱状；下：堆叠占比条 + 右侧数值列 |
| 延迟分布（P95/P99 + SLO） | `box_plot.py` | 横向分位箱 + SLO 竖线，越界行标红 |
| 提升拆解（起点→贡献项→终点） | `waterfall.py` | 单段贡献 = 变化 × 权重 |
| 关键少数（帕累托） | `pareto.py` | 降序柱 + 累计占比线，80% 线标出先动手的几类 |
| 前后变化（斜率图） | `slope.py` | 左右两轴、一线一指标；只强调最大提升与最大回退 |
| 里程碑 / 优化历程 | `timeline.py` | 竖向时间轴，4~7 条事件 |
| 接口链路 / 兜底时序（带耗时） | `sequence.py` | 左侧时间 + 步骤卡，右侧问题说明 |
| 状态流转（识别→检索→兜底→话术） | `state_machine.py` | 边路径**显式给折点**，避免穿框 |
| 方案对比矩阵（✓/✗/△） | `matrix_compare.py` | 单元格符号自动上色 |
| 技术选型决策（ADR） | `adr_card.py` | 选项卡（优点/缺点/选中）+ 代价与推翻条件 |
| SWOT 四象限 | `swot.py` | 内部/外部 × 有利/不利，四格各 2~4 条 + 落动作 |
| RACI 责任矩阵 | `raci_matrix.py` | 任务 × 角色，R/A/C/I 四色；每行一个 A |
| 效果页关键数字 | `kpi_cards.py` | 4~6 个大数字卡 |
| 排期 / 阶段计划 | `gantt.py` | 横轴按单位分列，深色=进度 |
| 多维评分对比 | `radar.py` | 4~7 个维度，2~3 个系列叠加 |
| 矩阵分布 / 密度 | `heatmap.py` | 数值写进格子，色阶只做辅助 |
| 日历热力图（按天） | `calendar_heatmap.py` | 一格一天，一屏看一个季度；空格=无数据 |
| 流量 / 成本拆解（桑基图） | `sankey.py` | 左右两列流量，带宽=数值 |
| 多期分组柱状图 | `grouped_bar.py` | 同组并列多个系列，看逐期提升 |
| 能力分类树 | `tree.py` | 根 → 分支 → 叶子，两级分类 |
| WBS 工作分解 | `wbs.py` | 三层：目标 → 阶段 → 工作包（带人天合计） |
| 用户故事地图（分几版做） | `story_map.py` | 横轴旅程阶段、纵轴发布切片，MVP 虚线 |
| SIPOC 流程边界 | `sipoc.py` | 供应商/输入/过程/输出/客户五列，过程列带序号 |
| UML 接口调用时序图 | `uml_sequence.py` | 参与者 + 生命线 + 消息箭头 |
| C4 系统上下文图 | `c4_context.py` | 本系统与外部角色/系统的边界 |
| C4 Container（系统内部单元） | `c4_container.py` | 边界内可部署单元 + 外部依赖，箭头标协议 |
| RAG / LLM 链路（离线 + 在线） | `rag_pipeline.py` | 两条泳道；每卡两行：参数 + 失败兜底 |
| 部署拓扑图 | `deployment.py` | 网络分区 + 节点 + 关键链路 |
| 分片 / 一致性哈希 | `sharding.py` | 哈希环 + 加节点前后归属对照，标出迁哪个键 |
| 风险矩阵（四象限） | `risk_matrix.py` | 概率 × 影响，风险分级 |
| 趋势折线图 | `line_trend.py` | 指标随时间变化，双系列对比 |
| 组件依赖图 | `component_dependency.py` | 服务方块 + 强/弱依赖连线 |
| 数据流图（DFD） | `dfd.py` | 实体 → 处理 → 数据存储三列 |
| 数据血缘 / 影响面 | `data_lineage.py` | 四层从左到右，红色只画本次改动的链路 |
| 事件流 / 消息流图 | `event_flow.py` | 生产者 → Topic → 消费组 |
| 容量水位图 | `capacity_gauge.py` | 当前水位 + 三色阈值带 |
| 扩容决策（几台、多少钱） | `capacity_plan.py` | QPS × 月成本折线，按余量标推荐档 |
| 错误预算燃尽（SLO） | `error_budget.py` | 剩余预算是主线，灰斜线是理想节奏，超出窗口不外推 |
| 雷达 + 基线对比 | `radar_baseline.py` | 虚线基线 vs 实心当前 |
| 版本演进时间线 | `release_timeline.py` | 横向版本卡，上下交替 |
| 决策树 / 排查路径 | `decision_tree.py` | 判定问题 → 分支 → 处置动作 |
| 优先级散点矩阵 | `priority_matrix.py` | 价值 × 工作量四象限 |
| ER / 数据模型 | `er_diagram.py` | 实体框 + 字段 + 基数关系 |
| UML 类图 | `uml_class.py` | 类框 + 继承三角 |
| API 契约（一页写清） | `api_contract.py` | 请求/响应 + 错误码表 + 鉴权限流 + 兼容性 |
| 漏斗 / 转化率 | `funnel.py` | 逐级流量与转化率 |
| 鱼骨图（根因） | `fishbone.py` | 主干结果 + 四类原因 |
| 飞轮 / 循环 | `flywheel.py` | 首尾相接的强化回路 |
| 矩形树图 | `treemap.py` | 面积 = 占比 |
| 占比（环形，带焦点） | `donut.py` | 单色阶 + 一个语义焦点色；中心放总量 |
| 组织架构图 | `org_chart.py` | 汇报线 + 部门职责 |
| 看板（Kanban） | `kanban.py` | 列 = 状态，WIP 上限与阻塞 |
| 值班排班（谁主谁备） | `oncall_roster.py` | 月历网格，主/备双人 + 周一切接点 |
| 用户旅程图 | `user_journey.py` | 阶段 × 行为/触点/情绪/痛点 |
| 架构演进对比 | `architecture_delta.py` | Before/After 双拓扑 + 变更清单 |
| 服务蓝图 | `service_blueprint.py` | 可见线 + 前台/后台/支撑 |
| 数据库表结构 | `db_schema.py` | 字段类型 / 索引 / 约束 |

模板总数以 `python tools/check_registry.py` 的输出为准。新增模板时：复制最接近的一份 → 改数据 → 用 `python templates/xxx.py` 自渲染 → 确认无溢出后写入本表；
再在 `tools/catalog_meta.py` 里补一行（展示名/分组/场景/关键词/描述），最后在**仓库根**跑
`python tools/gen_descriptions.py && python tools/build_catalog.py` 生成插件描述表与离线目录。
手工要维护的只剩四处：模板本体、`catalog_meta.py`、本表、文档里的数量。
## 4.2 主题（换肤）

内置三套配色，全部模板通用：

| 主题 | 用途 | 主色 |
|---|---|---|
| `blue`（默认） | 技术文档、日常评审 | `#2E75B6` |
| `red` | 汇报封面、评审材料 | `#C8102E` |
| `dark` | 投屏、暗色 PPT | 深蓝底 `#0F1B2D` + 亮蓝 `#4C9BE8` |

用法：

```powershell
python templates\arch_layers.py --theme red     # 输出 arch_layers-red.png
python templates\run_all.py --theme dark        # 批量：全部模板全出深色版
```

要点：
1. **主题在脚本顶层就应用**（模板里 `_theme_from_argv()` 写在 import 之后），保证模块级颜色常量也跟随；
2. `use_theme()` 是**原地更新** `C`，所以 `from diagram_lib import C` 的模板不会拿到旧配色；
3. 自己写新图时：颜色一律取 `C['blue'] / C['dark'] / C['light'] / C['line'] / C['bg']`，不要硬编码色值；
   语义浅色底用 `C['red_soft'] / C['orange_soft'] / C['green_soft'] / C['base_bar']`（风险格、告警带、基线柱），
   深色实心块用 `C['deep']`；**不要用 `C['dark']` 当填充色**，它在深色主题里是文字白，会变成白块；
4. 语义色（绿=正向、橙=风险、红=阻断）在三套主题里都保留，只换主色与底色。

## 4.3 跨机器兼容（Windows / macOS / Linux，含旧版 Chrome）

**浏览器发现顺序**：环境变量 → `--browser` 参数 → 常见安装路径 → PATH 里的命令名。

| 平台 | 会自动找到 |
|---|---|
| Windows | Edge / Chrome（含 `%LOCALAPPDATA%` 下的用户级安装） |
| macOS | `/Applications/Google Chrome.app`、Edge、Chromium |
| Linux | `/usr/bin/google-chrome(-stable)`、`chromium`、`chromium-browser`、`microsoft-edge`、**`/snap/bin/chromium`**、flatpak、`/opt/google/chrome/chrome` |

**版本兼容**：
- Chrome/Edge **≥ 109** → `--headless=new`；
- **< 109**（同事装的旧 Chrome）→ 自动退回 `--headless`，无需人工干预；
- 新版无头渲染失败时**自动用旧模式重试一次**；
- 想强制旧模式：`--legacy-headless`。

**Linux / 容器额外参数**（自动加，不用手配）：
- `--disable-dev-shm-usage`（容器 `/dev/shm` 太小时必须）；
- 以 root 运行或 `DSH_DIAGRAM_NO_SANDBOX=1` 时加 `--no-sandbox`。

**中文字体**：`FONT` 是回退链 `Microsoft YaHei → PingFang SC → Noto Sans CJK SC → Source Han Sans SC → WenQuanYi Micro Hei`。
Linux 缺中文字体会渲染成方块，装一次即可：`sudo apt install fonts-noto-cjk`。

**换机器先自检**：

```bash
python scripts/check_env.py
```

输出系统、Python、浏览器与版本、将采用的无头模式、中文字体命中情况，以及最小验证命令。

**可用环境变量**：
| 变量 | 作用 |
|---|---|
| `DSH_DIAGRAM_BROWSER` / `CHROME_PATH` | 指定浏览器可执行文件 |
| `DSH_DIAGRAM_NO_SANDBOX=1` | 强制加 `--no-sandbox` |
| `DSH_DIAGRAM_PYTHON` | 插件里指定 Python 解释器 |

## 4.5 质量纪律（借鉴 diagram-design 的取舍）

参考开源项目 `cathrynlavery/diagram-design`（MIT，编辑级设计系统）后，采纳了下面几条，
其余做法（单文件 HTML + Google Fonts + 网页交互）不引入——我们的产物是给 Word / Wiki 用的 PNG。

### 焦点色纪律
- 一张图只允许 **1–2 个强调元素**；其余用 ink（深色）/ muted（灰）。
- 我们要表达“好坏”，所以保留语义色：绿=正向、橙=风险、红=阻断；但**同色不要超过 2 处**，
  否则读者分不清哪个是重点。想强调 4 个，说明还没决定谁是主角。
- 结构色（蓝）只用于“流程/体系”，不作为“重要”的信号。

### 复杂度预算（超过就拆图）
| 指标 | 上限 |
|---|---|
| 盒子（节点） | 9（复杂图 ≤12） |
| 连线 / 箭头 | 12 |
| 注释卡（callout） | 2 |
| 强调色元素 | 2 |

30 个节点的泳道图一定读不清——拆成“主流程”+“异常分支”两张，或改成分层图 + 表格。

### 反模式（评审最反感）
1. 给每个节点加阴影（我们的 SVG 不用阴影，保持扁平 + 描边）；
2. 圆角过大（>12px）显得像按钮，不是图元；
3. 三张等宽总结卡当默认版式；
4. 图例浮在图内、压住节点；
5. 箭头标签没有底色，压在线上；
6. 斜线连接（非水平/垂直）——一律改正交折线；
7. 深色底 + 霓虹青紫，看起来“很技术”，其实没有设计决策。

### 无障碍契约（渲染时自动补）
`render_svg.py` 会给每个 SVG 注入：
`<svg role="img" aria-labelledby="{slug}-title {slug}-desc">` + `<title>`（图名）+ `<desc>`（一句话内容）。
- `<title>` 必须是 `<svg>` 的第一个子元素；
- ID 带 slug，避免一页多图冲突；
- 自定义标题：`--title "问答链路时序"`，或 `--no-a11y` 关闭。

### 深色主题的白底：用 card 令牌
三套主题里 `white` 永远是纯白（用于深色底上的反白文字），**卡片/面板底色请用 `C['card']`**：
- 蓝色/红色主题下 `card` = `#FFFFFF`；
- 深色主题下 `card` = `#16233A`（深面板），否则白卡片配浅色字会看不见。

`diagram_lib.norm_fill()` 会把遗留字面量（`#F8FBFF` / `#F7F8FA` / `#FFFFFF`）自动映射成当前主题令牌，
`rect()` 内部已做归一化；手写 `<rect fill="#FFFFFF">` 不会被兜住，迁移时请改成 `C['card']`。

### 连线标签：用 edge_label，不要裸 text
```python
from diagram_lib import edge_label
s += edge_label(620, 300, '识别成功', 11.5)                 # 居中，带白底衬
s += edge_label(632, 300, '识别成功', 11.5, anchor='start')  # 放线右侧
```
`edge_label` 先在文字下铺一层白底再写字，标签压在连线上也不会糊；
质检的“文字压线”规则认得这层白底，不会误报。裸 `text()` 放线上仍会被判 warn。

### 图型地图（给同事看的两份）
- `examples/00-map.png`：竖版海报，可插 Word / 发群；
- `docs/map.html`：单文件可点版，缩略图内联，支持搜索、点开看大图、复制命令。

> 上面两份都在**仓库**里（`skill/` 单独分发时不含 `docs/` 与 `tools/`）。
> 元数据只有一处：`tools/catalog_meta.py`。重建与校验：
>
> ```bash
> python tools/build_catalog.py            # docs/map.html（需本机 Edge/Chrome）
> python tools/build_catalog.py --check    # 只校验是否落后，不渲染
> python tools/build_map_poster.py         # examples/00-map.png 海报（同上）
> python tools/build_map_poster.py --check # 只比对 00-map.json，不渲染
> ```

### 自动质检（渲染后自动跑）
```bash
python scripts/check_svg.py templates/*.svg        # 全部模板
python scripts/check_svg.py out/fig1.svg --strict  # warn 也算失败
python scripts/check_svg.py out/fig1.svg --fix     # 自动修斜线与越界文字，再复检
python templates/run_all.py --fix                  # 批量渲染 + 自动修复（有 error 返回 1）
```
检查项：无障碍契约、内容越界、斜线连接、**文字压在连线上**、盒子重叠（含容器包含例外）、
盒子数量预算、中文字体回退、**深色底上的浅色填充块**（会把深色版糊成白斑）。
文字压线判定会跳过被不透明盒子盖住的文字，并忽略浅色网格线，
避免把“标签贴在坐标轴上方”误判成缺陷。

批量报告：`python templates/run_all.py --report check-report.md` 会输出一张“文件 / 结果 / 明细”的
markdown 表，方便贴到群里或提交记录里。

**`--fix` 会做四件事**（幂等，改完自动复检）：
1. 斜线 `<line>` → 正交折线 `<path>`（保留描边/虚线/箭头）；
2. 越界文字按估算宽度平移回画布内；
3. 文字互相重叠 → 后者下移（重叠高度 + 4px）；
4. 盒子轻微越界（≤ 40px）→ 平移回画布。

盒子预算不再是全局 12：`scripts/_budget.json` 按模板名配置（热力图 30、树图 22、泳道/时序 18…），
其余默认 12；临时覆盖用 `--max-nodes N`。

**插件里 `diagram_render` 默认就会跑质检**，结果随返回值给出：`check: {errors, warnings, passed}`；
单独复检用 `diagram_check(paths="a.svg,b.svg")`。

想要硬门槛就传 `fail_on_error: true`：质检有 error 时渲染直接返回失败，不让有缺陷的图流到文档里。
建议 AI 自检链路：`diagram_template` → `diagram_check` → 修 → `diagram_render(fail_on_error=true)`。

## 4.4 插入到 Word / Wiki 的经验

- Word：`doc.add_picture(png, width=Cm(16.2))` 大约满版宽；图注用小字灰色居中（9pt）。
- Wiki：图片按内容宽度自适应，**字号相对画布宽度的比例**要够大——1600px 宽画布里 12.5px 的字，在页面里会被缩得很小；重要图建议控制画布 ≤1500px 或字号 ≥13.
- 图号：文档里统一"图 N 标题"，插新图时二选一：整体重排编号，或用子编号（图 3-2）避免改后面所有图号。
- 导出前确认：所有图 PNG、透明底改白底（`背景 fill="#FFFFFF"`），避免 Word 里出现灰底。

## 5. 交付话术

完成后告诉用户：图文件路径、尺寸、用在哪一节、以及"若要改数据改哪个文件的哪个 list"。
