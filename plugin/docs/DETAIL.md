# 配图工具（diagram-kit）

把"一张能贴进 Word / Wiki / PPT 的图"从手工排版压缩成"给一段 SVG，拿回一张 2x PNG"。

## 四个工具

| 工具 | 作用 |
|---|---|
| `diagram_render` | 传入 SVG（或 HTML 片段）+ 输出路径 → 用本机 Edge/Chrome 无头渲染成 2 倍分辨率 PNG，默认顺带质检 |
| `diagram_templates` | 列出内置的 50 个模板与三套配色主题 |
| `diagram_template` | 跑指定模板，产出 SVG + PNG（默认落在插件 assets/templates 下） |
| `diagram_check` | 单独质检已有 SVG：无障碍、越界、斜线、文字压线、重叠、节点预算、字体、深色主题浅色块 |

## 典型用法

1. 写图：用 `diagram_templates` 挑模板 → `diagram_template` 出初稿；或直接手写 SVG 交给 `diagram_render`。
2. 改数据：改模板文件顶部的数据字典（`LAYERS` / `ROWS` / `STEPS` …），再跑一次。
3. 换配色：`theme` 传 `blue`（默认）/ `red`（朱砂红）/ `dark`（深色底）。
4. 自检：渲染后必须**看一遍图**，检查文字溢出、标签压线、图例遮挡、右边界截断。

## 依赖

- 渲染：本机已安装的 Edge 或 Chrome（无需联网、无需 API Key）。
- 模板：Python 3（`diagram_render` 不依赖 Python）。

## 模板清单

共 50 种：架构（分层/C4/部署/依赖/数据流/事件流…）、行为（泳道/时序/流程图/状态机/决策树）、
数据（柱状/瀑布/帕累托/桑基/斜率/趋势/雷达/热力/树图…）、规划（时间轴/甘特/矩阵/风险/看板/旅程）。


## Schema safety

DSH validates tool output schemas against a restricted JSON Schema subset. The rule that bit us:

> **every `type: "object"` node must declare `additionalProperties: true|false` explicitly.**

Miss one and `defineTool()` throws `JsonSchemaError` while the plugin registers its tools, which
surfaces as *"new session fails"* — the plugin takes the whole agent creation down with it.

What this plugin does about it:

- every object schema declares `additionalProperties` (strict `false` for our fixed shapes);
- `check` is `oneOf [null, {…}]`, because the linter can be switched off;
- `diagram_template` declares `log`, which the runtime always returns;
- `apply()` catches registration failures and degrades to "no tools" with a warning instead of
  letting the exception escape — a plugin must never break the host session.

Two checks ship with the plugin:

```bash
node tools/check-schema.mjs   # authoring rules + the exact shapes the tools return
node tools/smoke-tools.mjs    # loads the plugin against a stub SDK; also proves a broken
                              # schema degrades instead of throwing
```
