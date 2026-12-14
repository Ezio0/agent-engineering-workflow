# Agent Engineering Workflow

> 一套平台无关的工程规范库：一份规则、一组所有编码工具共用的 Skills，以及一套
> 确定性的不可逆命令拦截。

[English](README.md) · [快速开始](QUICKSTART.zh.md) ·
[核心生命周期](docs/workflow/core-lifecycle-zh.md) ·
[Policy](config/workflow-policy.json)

## 提供什么

- 唯一、机器可读的 T0–T3 Tier 规则（`config/workflow-policy.json`）。
- 7 个自包含的在用 Skills（`skills/`）与 2 个只读评审 agent（`agents/`），由
  Codex、Claude Code、Antigravity 和 Qoder 共用。
- 配置驱动的 Skill 安装（`config/tools.example.json` +
  `scripts/install_skills.sh`）以及 Qoder 插件打包（`.qoder-plugin/plugin.json`）。
- 唯一的不可逆命令拦截清单（`config/guard/irreversible-commands.json` +
  `scripts/guard_irreversible.py`），以及各工具的 hook 模板（`config/hooks/`）。
- 可选的 Manifest、Candidate、Review 与 Commit Receipt CLI 工具
  （`scripts/check_workflow.py`），供需要防篡改提交记录的项目按需启用。
- 可直接运行的 T1、T2 示例（`examples/`）。

## 快速验证

```bash
python3 -B -m pytest -p no:cacheprovider -q
python3 scripts/check_workflow.py check --project-root examples/minimal-t1
python3 scripts/check_workflow.py check --project-root examples/full-t2
python3 scripts/check_workflow.py check --project-root .
python3 scripts/bilingual_lint.py --strict .
python3 scripts/check_content_neutrality.py
```

## 规范工作流

规范生命周期见[平台无关核心生命周期](docs/workflow/core-lifecycle-zh.md)。
Tier 规则和阈值只存放在 [`config/workflow-policy.json`](config/workflow-policy.json)。

```text
Positioning → PRD → Spec → Plan → Test Plan
→ Implementation → Verification → Independent Review
→ Authorized Commit → Retro
```

T0、T1 使用 Policy 声明的精简路径；T3 是从结构化事故记录开始的紧急通道。4.0.0 起
Candidate 与 Commit Receipt 改为可选项。

## 平台映射

- [Codex](docs/platforms/codex-zh.md)
- [Claude Code](docs/platforms/claude-code-zh.md)
- [Antigravity](docs/platforms/antigravity-zh.md)
- [Qoder](docs/platforms/qoder-zh.md)

新增其他工具见[平台映射模板](docs/platforms/mapping-template-zh.md)。平台映射只说明
工具集成方式，不能重新定义 Tier 规则或审批边界。

## 仓库结构

| 路径 | 用途 |
|---|---|
| `skills/` | 7 个自包含的在用 Skills（已归档的位于 `skills/archive/`） |
| `agents/` | 2 个只读独立评审 agent |
| `config/` | Workflow Policy、工具登记表示例、不可逆命令拦截清单、hook 模板 |
| `core/` | 平台无关的策略、分级、校验与可选证据模块（归档的 delivery-graph 代码在 `core/legacy/`） |
| `scripts/` | 工作流 CLI、不可逆命令拦截、Skill 安装脚本与检查工具（旧版 `gate-check.py` 在 `scripts/archive/`） |
| `docs/workflow/` | 规范生命周期（中英双语） |
| `docs/platforms/` | 工具映射（中英双语）；已停用平台归档在 `docs/archive/platforms/` |
| `docs/archive/` | 已归档的 v2 手册（`handbook-v2/`）与历史设计记录 |
| `examples/` | 可执行 T1、T2 fixtures |
| `tests/` | 单元和集成测试（归档测试位于 `tests/legacy/`，默认不收集） |

## 当前版本

工作流模型：**4.0.0**（规范库形态）。

## License

MIT，见 [LICENSE](LICENSE)。法律署名和事实性的仓库归属会保留。
