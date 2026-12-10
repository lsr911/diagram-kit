# diagram-kit

[English](README.md) | [简体中文](README.zh-CN.md)

**在 Agent 里说一句话，直接拿到能进汇报的图。** 63 个手写图模板，AI 可自己挑、自己填数据、
自己质检，输出 2 倍 PNG。

> 你：「画一张 RAG 链路图：离线入库和在线问答分开，标上每步的参数和兜底。」
> Agent：*调用* `diagram_template(rag_pipeline)` → `rag_pipeline.png (1700×700 @2x)`
>        → *跑* `check_svg --strict` → `0 error / 0 warn`

![说一句话，出图](examples/diagram-demo.gif)

两条泳道，每个环节一行参数 + 一行兜底——交付前质检器已经跑过：

![RAG 链路](examples/06-rag-pipeline.png)

## 你可以这样说

| 你说 | 得到 |
|---|---|
| 「画一张问答系统的技术架构图，深色主题」 | C4 上下文 / 分层架构 / 部署拓扑 |
| 「把这份评测结果画成对比图，突出提升幅度」 | 柱状对比 + 分数结构、瀑布贡献拆解 |
| 「做一页汇报方案：现状、改造、排期」 | 架构演进 → 甘特 → 风险矩阵（一套配方） |
| 「质量问题从哪来的，画个根因分析」 | 鱼骨图、决策树、桑基 |
| 「这次迁移影响哪些服务」 | 组件依赖、架构演进 |
| 「画一张 RAG 链路图：离线入库、在线问答分开」 | RAG 链路（每段参数 + 失败兜底） |
| 「项目启动，把 WBS、RACI、SIPOC 都画了」 | WBS（人天）· RACI 矩阵 · SIPOC |
| 「一屏看这一个季度的问题分布」 | 日历热力图 |
| 「这次上线要过哪些门禁、卡在哪」 | CI/CD 流水线（带失败占比） |
| 「讲讲 Agent 的一轮在干什么」 | Agent 循环（ReAct）+ 硬预算 |

背后是 Agent 从**模板库**里挑一个、填数据字典、渲染 SVG → 2 倍 PNG，交付前再跑一遍质检。

## 三种用法

**1. 作为 Agent 技能（Claude / Codex / 任何读 `SKILL.md` 的 Agent）**

```bash
git clone https://github.com/lsr911/diagram-kit.git
cp -r diagram-kit/skill ~/.claude/skills/diagram-kit
python ~/.claude/skills/diagram-kit/scripts/check_env.py
```

装完直接提需求即可。技能里写清了：什么问法配哪种图、版式硬规则、出图后怎么自检。

**2. 作为 DSH 插件** —— 4 个工具：`diagram_render`、`diagram_templates`、`diagram_template`、
`diagram_check`；渲染时自动质检（`fail_on_error: true` 可变成硬门槛）。

```bash
dsh plugin install ./diagram-kit/plugin
```

**3. 命令行直接用**

```bash
python templates/c4_context.py --theme dark     # → c4_context-dark.png（2 倍图）
python templates/run_all.py --report report.md  # 全量渲染 + 质检报告
```

## 模板一览

**架构** — 分层架构 · C4 上下文 · C4 容器图 · 部署拓扑 · 一致性哈希环 · 组件依赖 · 数据流 DFD · 数据血缘 · 事件流 · RAG 链路 · 架构演进 ·
服务蓝图 · 表结构 · UML 类图 · ER 模型 · API 契约

![分层架构](examples/01-architecture.png)

**行为** — 泳道流程 · 链路时序 · UML 时序 · 通用流程图 · 发布流水线 · Agent 循环 · 测试金字塔 · 状态机 · 决策树 · 飞轮循环 ·
用户旅程 · 看板

![飞轮循环](examples/03-flywheel.png)

**数据** — 柱状对比 · 分组柱状 · 箱线图 · 瀑布 · 帕累托 · 桑基 · 斜率图 · 趋势折线 · 雷达 ·
雷达+基线 · 热力图 · 日历热力图 · 容量水位 · 容量规划曲线 · 错误预算燃尽 · 指标卡 · 矩形树图 · 环形占比 · 漏斗 · 鱼骨图

![桑基图](examples/02-sankey.png)

一格一天，一屏一个季度：

![日历热力图](examples/08-calendar-heatmap.png)

**规划** — 时间轴 · 版本演进 · 甘特 · 值班表 · 对比矩阵 · ADR 决策记录 · RACI 矩阵 · SWOT · 优先级矩阵 · 风险矩阵 · WBS · SIPOC · 用户故事地图 · 树状分类 · 组织架构

![架构演进](examples/04-architecture-delta.png)

目标 → 阶段 → 工作包，带人天：

![WBS 工作分解](examples/07-wbs.png)

浏览全部：`docs/map.html`（离线单文件，三主题缩略图 + 一键复制数据字典）。它是生成物——
`python tools/build_catalog.py` 重建（`--check` 只检查是否落后，不渲染）。

![图型地图](examples/00-map.png)

## 三套主题，一个参数

```bash
python templates/radar.py --theme blue   # 默认科技蓝
python templates/radar.py --theme red    # 朱砂红：封面与评审材料
python templates/radar.py --theme dark   # 深色：投影与深色 PPT
```

![三套主题](examples/05-themes.png)

同一张图换三套主题（这条动图用 `python tools/make_demo_gif.py` 生成，改完主题重新跑一次即可）：

![主题切换](examples/theme-switch.gif)

## 质检（图为什么看起来整齐）

```bash
python scripts/check_svg.py out/fig1.svg      # 无障碍 / 越界 / 斜线 / 文字压线 / 重叠 / 节点预算 / 字体
python scripts/check_svg.py out/*.svg --fix   # 先自动修，再复检
```

`--fix` 会把斜线连接改成正交折线、把越界文字拉回画布内——这两处正是"手工画的图"最容易显脏的地方：

![自动修复](examples/fix-before-after.gif)

当前状态：**全部模板 0 error / 0 warn。** 每张图都有脚注、只用一个强调色、连线一律正交折线。

## 人也一样好用

改模板顶部的数据字典再跑一遍即可，不需要设计功底：

```python
ROWS = [('Query', 71.0, 94.0), ('Docs', 68.4, 88.0), ('Search', 74.2, 95.0)]
```

`docs/map.html` 是离线目录：搜索、场景筛选、多图配方、三主题缩略图，一键复制命令或数据字典。

## 致谢

设计纪律（单一强调色、删减优先、复杂度预算、反模式清单）参考了
[cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design)（MIT）。
那个项目面向浏览器 HTML，本项目面向文档 PNG。

MIT，见 [LICENSE](LICENSE)。
