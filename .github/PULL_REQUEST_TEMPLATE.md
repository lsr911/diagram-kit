## 这次改了什么

<!-- 一句话说清动机；如果是新图型，写清用它替代/补充了哪个现有图型 -->

## 检查清单

命令分两个工作目录，别在错的目录里跑（`templates/` 只在 `skill/` 下）：

```bash
# skill/
cd skill
python templates/run_all.py --theme dark
python scripts/check_svg.py "templates/*.svg" --strict

# 仓库根
cd ..
python tools/sync_assets.py
python tools/gen_descriptions.py      # 生成 plugin/lib/templates.js（不要手改它）
python tools/build_catalog.py         # 生成 docs/map.html（需 Edge/Chrome；--only xxx 更快）
python tools/check_registry.py
```

- [ ] `check_registry.py` 通过（模板 / catalog_meta / 速查表 / 文档数量一致）
- [ ] `sync_assets.py --check` 通过（`skill/` 与 `plugin/assets/` 逐字节一致）
- [ ] 新模板在 `tools/catalog_meta.py` 里补了 CARDS 与 DESC，且**没有手改** `templates.js` / `map.html`
- [ ] 三套主题都能出图（`--theme` 依次取 `blue` / `red` / `dark`）
- [ ] `check_svg.py --strict` → 0 error / 0 warn
- [ ] 新模板：有脚注、只用 1–2 个强调色、连线正交
- [ ] 文档同步：README / SKILL.md / DETAIL / locale / 模板数量
- [ ] 没有提交 `*.svg`、`*.png` 等生成物（`examples/` 里的演示素材除外）

## 截图 / 输出

<!-- 贴一张出图效果，或贴 check_svg 的结论 -->
