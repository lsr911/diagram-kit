# diagram-kit

[English](README.md) | [简体中文](README.zh-CN.md)

**用代码画“能进汇报”的技术图 —— 40 个手写 SVG 模板、3 套主题，一条命令出 2× PNG。**

没有 Mermaid 味、没有阴影渐变、没有拖拽编辑器。你只改一个 Python 字典、跑一条命令，
就能拿到一张像设计过的 2 倍图。

![改一个字典 → 跑一条命令 → 拿到 2 倍 PNG](examples/demo.gif)

![图型总览](examples/00-map.png)

---

## 为什么要再造一个画图工具

Mermaid / PlantUML 适合随手画草图，但很难直接放进要给领导看的材料：所有元素一个粗细、
一个灰度、一个方框。这个项目反过来押注：

- **每种图都手工调过版式**，40 个模板里每个方框的位置都是有理由的；
- **一处强调色，最多两个注释**；颜色有语义：绿=正向、橙=风险、红=阻断；
- **标签带白底衬**，连线从文字后面穿过去也不会糊；
- **图就是源码**，可 diff、可评审、可重生成，不会出现二进制文件漂移。

## 你能拿到什么

| 能力 | 说明 |
|---|---|
| **40 个模板** | 架构、流程、时序、数据图表、规划与决策 |
| **3 套主题** | 科技蓝 / 朱砂红 / 深色，语义色在三套里含义不变 |
| **PNG + SVG** | 默认 2 倍分辨率，中文字体回退链内置，不依赖外部资源 |
| **质量门禁** | `check_svg.py`：无障碍契约、越界、斜线、文字压线、重叠、节点预算、中文字体 |
| **自动修复** | `check_svg.py --fix`：斜线改正交折线、越界文字拉回画布 |
| **可点目录** | `docs/map.html`：搜索、场景筛选、多图配方、三主题缩略图 |
| **Agent 就绪** | 同时提供 Claude 风格 **Skill** 与 **DSH 插件**（4 个工具） |

## 安装

### 作为 Agent Skill

```bash
git clone https://github.com/lsr911/diagram-kit.git
cp -r diagram-kit/skill ~/.claude/skills/diagram-kit
python ~/.claude/skills/diagram-kit/scripts/check_env.py   # 检查 Python 与无头浏览器
```

依赖：Python 3.9+、Chrome / Chromium / Edge（无头）。Linux 建议装 `fonts-noto-cjk`。

### 作为 DSH 插件

```bash
git clone https://github.com/lsr911/diagram-kit.git
dsh plugin install ./diagram-kit/plugin     # 或在 Plugins → Add plugin 里选目录
```

提供 4 个工具：`diagram_render`、`diagram_templates`、`diagram_template`、`diagram_check`。
`diagram_render` 渲染后会自动质检并返回 `check: {errors, warnings, passed}`；
传 `fail_on_error: true` 可以把质检变成硬门槛。

## 40 个模板

**架构与系统** — 分层架构 · C4 上下文 · 部署拓扑 · 组件依赖 · 数据流 DFD · 事件流 ·
架构演进 · 服务蓝图 · 表结构 · UML 类图 · ER 模型

**行为与流程** — 泳道流程 · 链路时序 · UML 时序 · 状态机 · 决策树 · 飞轮循环 ·
用户旅程 · 看板

**数据与图表** — 柱状对比 · 分组柱状 · 瀑布 · 桑基 · 趋势折线 · 雷达图 · 雷达+基线 ·
热力图 · 容量水位 · 指标卡 · 矩形树图 · 漏斗 · 鱼骨图

**规划与决策** — 时间轴 · 版本演进 · 甘特 · 对比矩阵 · 优先级矩阵 · 风险矩阵 ·
树状分类 · 组织架构

## 主题

```bash
python templates/radar.py --theme blue   # 默认科技蓝
python templates/radar.py --theme red    # 朱砂红，适合封面与评审材料
python templates/radar.py --theme dark   # 深色，适合投影与深色 PPT
```

![三套主题](examples/05-themes.png)

## 质量门禁

```bash
python scripts/check_svg.py out/fig1.svg              # 7 类规则，有 error 返回非 0
python scripts/check_svg.py out/*.svg --fix           # 先自动修，再复检
python templates/run_all.py --report report.md        # 全量渲染 + markdown 报告
```

当前状态：**40 个模板，0 error / 0 warn。**

## 新增一个模板

```bash
cp templates/bars_compare.py templates/my_chart.py
# 改数据字典，然后：
python templates/my_chart.py
python scripts/check_svg.py templates/my_chart.svg
```

最后在 `SKILL.md`（4.1 节）和 `plugin/lib/templates.js` 里登记，Agent 才能发现它。

## 几条值得记住的排版规则

- 中文宽度约等于 `字号` px/字；贴 Wiki 的画布建议 ≤ 1500px；
- 只走正交折线，绕开方框时给一个明确的走廊 x/y；
- 每张图都要有脚注（口径 / 单位 / 来源），图要能离开正文自解释；
- 图例离第一个元素 ≥ 40px；宽度不足 42px 的柱段把数值列在右侧。

## 可点目录

`docs/map.html` 是一个自包含的单文件（约 3 MB，缩略图全部内联）：双击即可打开。
支持搜索、按场景筛选（讲架构 / 讲效果 / 讲排期 / 讲根因 / 讲体验 / 讲取舍 / 讲数据模型 /
讲迁移）、多图组合推荐、三套主题预览，以及一键复制生成命令或模板的数据字典。

## 致谢

设计纪律（单一强调色、删减优先、复杂度预算、反模式清单）参考了
[cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design)（MIT）。
那个项目面向浏览器里的自包含 HTML；本项目面向文档里的 PNG，所以渲染器、无障碍层与质检器
都是另一套实现。

## 许可

MIT，见 [LICENSE](LICENSE)。
