# diagram-kit · 快速上手（人看版）

> 一句话：**用 Python 描述图的结构，一条命令渲染成 2x PNG**，风格统一、可批量重出，不依赖任何画图软件或文生图模型。

## 装在哪

| 使用环境 | 放到这个目录 |
|---|---|
| DeepSeek Harness（DSH） | `%USERPROFILE%\.dsh\skills\diagram-kit\`（本机已装） |
| Claude Code | `~/.claude/skills/diagram-kit/` |
| 其它支持 Agent Skills 的工具 | `~/.agents/skills/diagram-kit/` |

放进去即生效，新开会话就能用。同事拿走整个文件夹即可，无外部依赖（只要本机有 Edge 或 Chrome）。

## 30 秒自检

```powershell
cd $env:USERPROFILE\.dsh\skills\diagram-kit
python scripts\render_svg.py --demo
```

看到 `OK ... _diagram_kit_demo.png (900x420 @2.0x, 27 KB)` 且图片里有中文和卡片，就说明渲染链路正常。

## 跑一个模板（51 个，按需选）

```powershell
python templates\arch_layers.py      # 分层架构图
python templates\swimlane.py         # 泳道流程图（角色 × 阶段）
python templates\bars_compare.py     # 柱状对比 + 堆叠占比
python templates\waterfall.py        # 瀑布图（贡献拆解）
python templates\timeline.py         # 竖向时间轴（里程碑）
python templates\sequence.py         # 链路时序（步骤 + 耗时 + 问题标注）
python templates\state_machine.py    # 状态机（显式边路径，不穿框）
python templates\matrix_compare.py   # 对比矩阵（✓/✗/△ 自动上色）
python templates\kpi_cards.py        # 关键指标数字卡
python templates\gantt.py            # 甘特条（阶段排期）
python templates\radar.py            # 雷达图（多维评分）
python templates\heatmap.py          # 热力图（矩阵分布）
```

批量出图 + 换主题：

```powershell
python templates\run_all.py                      # 全部模板 + 自动质检（有 error 返回 1）
python templates\run_all.py --theme red          # 朱砂红版（输出 *-red.png）
python templates\run_all.py --theme dark         # 深色版（投屏/暗色 PPT）
python templates\run_all.py --only radar,heatmap # 只跑指定模板
```

每个模板跑完会在同目录生成 `.svg` 和 `.png`，直接拖进 Word / Wiki 就能用。

## 换机器 / 同事用 Linux

先跑一次自检，它会告诉你缺什么、用什么命令补：

```bash
python scripts/check_env.py
```

**Linux 上的常见情况**：

| 现象 | 原因 | 处理 |
|---|---|---|
| 中文变成方块 | 缺中文字体 | `sudo apt install fonts-noto-cjk` |
| `未找到 Chrome` | 只装了 snap/flatpak 版 | 已自动搜索 `/snap/bin/chromium` 等路径；仍找不到就 `--browser /snap/bin/chromium` |
| `no usable sandbox` | 容器/root 环境 | 已自动加 `--no-sandbox`；也可以 `export DSH_DIAGRAM_NO_SANDBOX=1` |
| 白屏 / 截图超时 | `/dev/shm` 太小 | 已自动加 `--disable-dev-shm-usage` |
| Chrome 版本很旧（<109） | 没有 `--headless=new` | **自动**退回 `--headless`，无需处理；也可 `--legacy-headless` 强制 |

指定浏览器（优先级最高的是环境变量）：

```bash
export DSH_DIAGRAM_BROWSER=/usr/bin/google-chrome-stable
python scripts/render_svg.py fig.svg
```

## 换配色主题

三套内置主题：`blue`（默认）/ `red`（朱砂红）/ `dark`（深色底）。

```powershell
python templates\arch_layers.py --theme red
```

写自己的图时颜色一律用 `C['blue'] / C['dark'] / C['light'] / C['line'] / C['bg']`，不要硬编码，
这样换主题时整张图跟着变；语义色（绿/橙/红）保持不动。

## 做一张自己的图

1. 复制最像的模板，改文件里的数据字典；
2. 渲染：`python scripts\render_svg.py my.svg -o my.png`；
3. 打开 PNG 检查有没有文字溢出/箭头穿字，改坐标重跑（通常 1–3 轮）。

或者**直接跟会话说**：

> 用 diagram-kit 画一张架构图：三层（采集 / 处理 / 展示），每层 3 个模块，数据从上往下流，公司蓝配色。

## 目录

```
diagram-kit/
├── SKILL.md                     # 给 AI 看的执行细则（触发词、工作流、硬规则）
├── README.md                    # 本文件
├── scripts/
│   ├── diagram_lib.py           # 原语库：text/box/hbox/arrow/callout/legend/hbars/stacked/waterfall
│   └── render_svg.py            # SVG/HTML → PNG（自动找 Edge/Chrome，2x）
├── templates/                   # 43 个可直接跑的模板（场景速查表见 SKILL.md）
└── references/style-guide.md    # 配色、字号、留白、返工点清单
```

## 分享给同事

打包发过去即可（对方解压后按上表放到对应目录）：

```powershell
Compress-Archive -Path "$env:USERPROFILE\.dsh\skills\diagram-kit\*" -DestinationPath diagram-kit.zip -Force
```

## 常见问题

| 现象 | 原因 / 处理 |
|---|---|
| `未找到 Edge/Chrome` | 用 `--browser "C:\...\msedge.exe"` 指定路径 |
| 中文变成方块/乱码 | 系统缺微软雅黑；SVG 里 `font-family` 换成 `SimHei` 或 `Source Han Sans` |
| 图在 Word 里字很小 | 画布别超过 1500px 宽，或把字号整体调大 1–2px（Word 按 16cm 宽铺满） |
| 渲染出来是空白 | SVG 缺 `width`/`height`，或用了 `<foreignObject>`（不兼容） |
| 图被截断 | `--width/--height` 比 SVG 实际小；去掉这两个参数让它自动读取 |
