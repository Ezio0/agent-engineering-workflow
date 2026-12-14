# ADR 0007：Qoder 插件打包

> 英文版本：[0007-qoder-plugin-packaging.md](0007-qoder-plugin-packaging.md)

## 状态

已采纳（2026-09-12；2026-12-14 随 4.0.0 规范库形态更新）。

## 背景

Qoder IDE 和 CLI 支持本地插件导入、用户级/项目级 Skills、自定义 agent 和
`PreToolUse` hooks。本仓库维护唯一一份在用 Skills 和两个只读评审 agent，由
Codex、Claude Code、Antigravity 和 Qoder 共用。在 `.qoder/` 下复制一份会导致漂移。

## 备选方案

1. 仅写文档映射：需要手工复制，容易漂移。
2. 在 `.qoder/` 下复制 Skills：破坏单一来源。
3. 根目录放置 `.qoder-plugin/plugin.json`，直接引用在用 Skill 目录和两个评审
   agent；用户级 hook 另通过 `scripts/install_skills.sh` 与
   `config/hooks/qoder-settings.example.json` 接入。

## 决定

使用 `.qoder-plugin/plugin.json`，仅导出 7 个在用 Skill 目录和 2 个只读评审
agent，排除归档 Skill。Hook 配置不打包进插件清单，保留在
`config/hooks/qoder-settings.example.json`，由用户显式合入 `~/.qoder/settings.json`。
本地插件导入、可选 CLI 校验及 symlink/项目级回退方式记录在
`docs/platforms/qoder-zh.md`。

## 后果

打包结构可审计，可通过 `tests/integration/test_qoder_plugin.py` 离线校验。在用
Skill 自带 `references/`，通过 symlink 或插件缓存加载时不依赖已归档的手册目录。
Qoder 原生加载和 hook 冒烟仍需在安装有 Qoder 的本机环境中单独验证。

## 参考

- [Qoder 平台映射](../platforms/qoder-zh.md)
- [工作流瘦身方案](../plans/2026-12-14-workflow-slimming-zh.md)
- [Qoder IDE 插件文档](https://docs.qoder.com/extensions/plugins)
- [插件格式文档](https://docs.qoder.com/cli/plugins-reference)
