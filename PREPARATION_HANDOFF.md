# 汉化准备阶段交接记录

本记录对应原始游戏目录中的 `We Belong Dead.pck`，仅描述可复现的准备工作，不把当前译文或 ZIP 视为最终发布版本。

## 已完成

- PCK 解析：554/554 条目提取，逐条 MD5 校验通过。
- 文本范围：扫描 554 个资源，得到 306 个文本候选文件；英文翻译资源提取 97 条候选。
- 工作集：`translation/workset.jsonl` 共 4918 条，结构和占位符校验通过；`tools/prepare.ps1` 可重新提取并保留已有译文。
- 动态方案：`patch/安装汉化.cmd`、`patch/卸载汉化.cmd` 和 PCK 重建器均已准备；不要求玩家输入参数。
- 字体素材：`translation/fonts/SourceHanSansSC-Regular.otf` 与许可证已归档，代表字符覆盖检查为 `CJK_OK`。
- 语言入口证据：主菜单存在 `LanguageOption`，当前选项为 English/Korean；项目尚未登记 `zh_CN`。

## 后续翻译对话必须完成

1. 以 `translation/TRANSLATION_RULES.md` 为准进行连续上下文、人物语气、术语和梗的专业审校。
2. 处理 `translation/TRANSLATION_QA_REPORT.json` 中的混合语言行；当前报告记录 2433 个审校目标。
3. 生成真正的 `zh_CN` 翻译资源，注册到 `project.binary`，并修改主菜单选项与 `main_menu.gdc` locale 索引映射。
4. 将 CJK 字体接入导出的 UI 主题、Dialogue Balloon 和存档界面；仅把字体文件放入 PCK 不会生效。
5. 审校完成后运行 `tools/build-patch.ps1 -RequireComplete`。当前 `build-release.ps1` 会在 QA 报告仍有混合语言行时主动阻止发布。

实机测试按用户要求留给后续验证；准备阶段只做文件级和结构级校验。
