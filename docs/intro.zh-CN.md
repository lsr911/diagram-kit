# 一句话介绍（可直接复制）

> **diagram-kit**：用代码画“能进汇报”的技术图。50+ 个手写 SVG 模板（架构 / 流程 / 时序 / 数据图表 /
> 规划决策）、3 套主题、一条命令出 2 倍 PNG；自带质检器（无障碍、越界、斜线、文字压线、重叠、节点预算），
> 还能一键自动修。改一个 Python 字典就能换数据，图是源码不是二进制，可 diff、可评审、可重生成。
> 同时提供 Agent Skill 和 DSH 插件两种形态，MIT 开源：
> https://github.com/lsr911/diagram-kit

## 200 字版（发群 / 内部论坛）

写方案、做评审、画架构，最费时间的往往不是想清楚，而是把图画得像样：线条粗细不一、文字压线、
图例乱放、改一版数据要重画半天。diagram-kit 把这些变成“改一个字典 + 跑一条命令”：
50+ 个手写模板覆盖架构、流程、时序、数据图表与规划决策，3 套主题一键切换，输出 2 倍 PNG 直接贴进
Word / PPT / Wiki。它自带质检器，能查无障碍、越界、斜线、文字压线、节点超额，还能自动修；
图是源码，可 diff、可评审、可批量重生成。装上即用，也能作为 Agent 技能让 AI 直接出图。MIT 开源。

## 三段式版本（发布会 / 邮件）

1. **痛点**：图比文难改——数据一变就要重画，风格每次都不一样。
2. **做法**：把每种图做成一个 Python 模板，数据是字典、版式是代码、主题是参数；
   配一个质检器，把“文字压线、斜线穿框、节点过多”这些评审雷点自动查出来并修掉。
3. **结果**：50+ 种图、3 套主题、一条命令出图；同一份数据换主题只需改一个参数。

## 使用示例

```bash
# 1) 直接用现成模板
git clone https://github.com/lsr911/diagram-kit.git
cd diagram-kit/skill
python templates/arch_layers.py                 # → arch_layers.png（2 倍图）

# 2) 换主题
python templates/bars_compare.py --theme dark   # → bars_compare-dark.png

# 3) 批量渲染 + 质检报告
python templates/run_all.py --report report.md

# 4) 画自己的图：复制模板，改字典
cp templates/bars_compare.py templates/my_chart.py
python templates/my_chart.py
python scripts/check_svg.py templates/my_chart.svg
```

## 作为 Agent 技能

```bash
cp -r skill ~/.claude/skills/diagram-kit
```

之后直接说“画一张问答链路的时序图，深色主题”，Agent 会调模板、渲染、跑质检，再交付 PNG。

## 什么时候适合用

- 要进方案 / 评审 / 汇报材料，需要“看起来像设计过”的图；
- 同一张图会反复改数据（月度、版本、批次），希望改一处就重生成；
- 团队里多个人画图，希望风格统一、结构可评审。

## 什么时候不适合

- 随手草图、白板讨论 —— 用纸笔或 Mermaid 更快；
- 需要拖拽精修的自由版式 —— 用 Figma / draw.io。

## 许可

MIT。设计纪律参考 [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design)（MIT）。
