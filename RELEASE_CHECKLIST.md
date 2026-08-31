# 发布前门禁

最终 ZIP 生成前必须全部满足：

- `translation/TRANSLATION_RULES.md` 已遵守，所有工作项 `status=done`，且 `validate-workset.ps1 -RequireComplete` 通过。
- `build-overlay.ps1` 只生成实际修改的资源；overlay 中不得出现 `_pck_manifest.json`、提取缓存目录或完整游戏资源。游戏实际读取的 `.godot/imported/*.tres` 导入资源若被替换，必须列入 manifest 并保留其原始 PCK 路径。
- `patch-manifest.json` 的 `overlay` 清单与 overlay 文件一致，来源 PCK 名称和版本匹配。
- 中文字体覆盖正文、角色名、菜单和存档界面使用到的全部字符，并随补丁附带可再分发许可证。
- 已确认存在语言选择 UI；`zh_CN` 必须加入选项和项目翻译列表，并验证选项索引映射。若改用默认英文覆盖，必须记录为未完成语言入口的临时方案。
- `audit-translation.ps1` 生成的审校报告已人工处理；不得把混合中英或占位译文当作专业成稿。
- 在隔离副本上执行一次安装/卸载脚本的文件级检查：安装创建备份，卸载恢复原始 PCK；不要求用户输入参数。
- 发布 ZIP 根目录直接包含 `安装汉化.cmd`、`卸载汉化.cmd`、对应 PowerShell、`pck-repack.ps1` 和 `payload/`，解压到游戏根目录即可使用。
- ZIP 不包含开发者本机绝对路径、用户名、下载目录、提取缓存、完整游戏 PCK 或临时工具依赖。
