# 配图工具（diagram-kit）

把"一张能贴进 Word / Wiki / PPT 的图"从手工排版压缩成"给一段 SVG，拿回一张 2x PNG"。

## 四个工具

| 工具 | 作用 |
|---|---|
| `diagram_render` | 传入 SVG（或 HTML 片段）+ 输出路径 → 用本机 Edge/Chrome 无头渲染成 2 倍分辨率 PNG |
| `diagram_templates` | 列出内置的 12 个模板与三套配色主题 |
| `diagram_template` | 跑指定模板，产出 SVG + PNG（默认落在插件 assets/templates 下） |

## 典型用法

1. 写图：用 `diagram_templates` 挑模板 → `diagram_template` 出初稿；或直接手写 SVG 交给 `diagram_render`。
2. 改数据：改模板文件顶部的数据字典（`LAYERS` / `ROWS` / `STEPS` …），再跑一次。
3. 换配色：`theme` 传 `blue`（默认）/ `red`（朱砂红）/ `dark`（深色底）。
4. 自检：渲染后必须**看一遍图**，检查文字溢出、标签压线、图例遮挡、右边界截断。

## 依赖

- 渲染：本机已安装的 Edge 或 Chrome（无需联网、无需 API Key）。
- 模板：Python 3（`diagram_render` 不依赖 Python）。

## 模板清单

共 40 种：架构（分层/C4/部署/依赖/数据流/事件流…）、行为（泳道/时序/状态机/决策树）、
数据（柱状/瀑布/桑基/趋势/雷达/热力/树图…）、规划（时间轴/甘特/矩阵/风险/看板/旅程）。
