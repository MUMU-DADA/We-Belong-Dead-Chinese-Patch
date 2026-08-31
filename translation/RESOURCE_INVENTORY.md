# 玩家可见资源清单

提取基线：`_pck_manifest.json`，共 554 个 PCK 条目；文本扫描报告当前标记 306 个文本候选文件。以下是汉化实际需要关注的资源；其余为音频、图片、导入缓存、脚本字节码或插件内部文件，不应翻译。

完整原始条目和 SHA-256 基线保存在 `extracted/pck/_pck_manifest.json`；该目录仅供开发审计，发布 ZIP 必须排除。

| 类别 | 资源 | 处理方式 |
|---|---|---|
| 主线对话 | `.godot/imported/WeBelongDead.dialogue-*.tres` | 从 `text`、`character` 字段建立连续剧情工作项 |
| 其他剧情/测试 | `GogoDatingSim.dialogue-*.tres`、`ToxicYuri2025.dialogue-*.tres`、`Test.dialogue-*.tres` | 逐项确认是否由正式流程可达；可达内容必须翻译 |
| 字符名 | `Translations/CharNames.en.translation` | 生成中文角色名资源并保持键不变 |
| UI/系统文本 | `Translations/WeBelongDead.en.translation`、场景资源中的可见字符串 | 优先生成 `zh_CN`；无法注册时覆盖默认英文资源 |
| 插件界面 | `addons/dialogue_manager/l10n/*.po` | 仅翻译运行时会显示给玩家的文本；编辑器专用字符串不进入发布补丁 |
| 字体 | `fonts/` 下现有 DOS VGA、OpenDyslexic、Foxlite、Arial | 现有字体没有可靠中文覆盖，必须准备 CJK 字体替换/回退 |
| 图片内文字 | `Images/` 下 Logo、CG、背景和 UI 图片 | 逐张人工检查；只有玩家实际看到的文字图像才重绘，文件名不翻译 |

提取脚本保留了所有条目以便审计，但最终补丁不得打包 `.godot/` 导入缓存、完整原始资源或开发者本机路径。
