# Agent Engineering Workflow 瘦身方案（R2）

| 项目 | 内容 |
|---|---|
| 状态 | **R2，Owner 已批准方案与决定（2026-12-14）**；具体不可逆动作仍逐项授权 |
| 目标仓库 | `agent-engineering-workflow`（main `bf2cfc5`，公开 GitHub 仓库，MIT） |
| 工作分支 | `chore/workflow-slimming`，worktree `.worktrees/workflow-slimming` |
| 仓库内位置 | `docs/plans/2026-12-14-workflow-slimming.md`（英文）与 `-zh.md`（中文） |
| 流程依据 | 全局规则中的精简/重构例外（D1）：本计划 + 全量验证 + 独立评审，不另写 Positioning/PRD/Spec |

## 1. 目标

把 AEW 从"可执行工作流产品"收缩为**个人工程规范库**：一份规则、一组所有编码工具共用的
skills、一套确定性的不可逆动作拦截。保留实际在用的文档纪律，归档没人用的机制。

**工具范围**：Codex、Claude Code、Antigravity、Qoder（Owner 2026-12-14 确认，此外没有在用的工具）。
工具清单写在 `config/tools.json`。新增或停用工具只改这份配置和对应的平台映射文档，不改 skills 正文。

**成功标准**

- 新项目不需要 Manifest/Candidate 就能按 Tier 走完流程；
- 四个工具都从同一份 skills 源加载，不各自维护副本；
- 同一份不可逆命令清单在四个工具里都由 hooks 或等效机制拦截；
- 归档内容可追溯、不丢失；
- 全量测试、仓库自检、双语检查和内容中立检查通过。

**非目标**：不重写 Tier 模型；不改 EgoZone；不处理 GEW；不改变"只有 Claude Code、Codex 能改 `.py`"的全局规则。

## 2. 现状盘点（2026-12-14 只读核查）

| 区域 | 现状 |
|---|---|
| `core/` + `scripts/` | 3,693 行 Python；最大为 `gate-check.py` 835、`artifact_review.py` 487、`workflow_validation.py` 475、`workflow_evidence.py` 303 |
| `tests/` | 2,682 行 |
| `skills/` | 10 个，共 1,930 行 SKILL.md |
| `docs/00–12、90` | 14 个编号旧手册目录，约 840 KB，中英双份；EgoZone 通过 GitHub URL 链接 `docs/11-governance` |
| `docs/platforms/` | Hermes、Codex、Claude Code（7 行）、OpenClaw；无 Antigravity；Qoder 映射只在 gpt6 分支 |
| CI | `workflow-ci.yml`、`bilingual-lint.yml` |

**worktree 与分支**

| worktree / 分支 | 状态 | 处置 |
|---|---|---|
| `feature/hermes-delivery-graph-adapter` | **本地分支和 worktree 已于 2026-12-14 删除**（经授权）；远程 `origin` 上仍有同名分支（`5b46d92`） | 是否删除远程分支另行授权 |
| `delivery-graph-orchestrator` @ `dadd375` | 已并入 main，干净 | 移除 worktree，删除分支 |
| `workflow-graph-v4` @ `11643af` | 37 项未提交改动，其中 21 项与 main 相同；独有未提交内容：ADR 0003–0005（中英）、`workflow-kit-v4` PRD/Spec/Impact/Plan（中英）、`docs/roadmap/agent-workflow-kit.md` | 独有内容复制到 `docs/archive/workflow-kit-v4/` 后移除 worktree，删除分支 |
| `qoder-and-verification-hardening` @ `e27c49a` | gpt6 分支的祖先，被其完全包含 | 移除 worktree，删除分支 |
| `wt/gpt6-skills-optimization` @ `6c9218c` | 59 文件 +4,382/−1,483 | 按 D2 摘取后，打 tag `archive/gpt6-skills-optimization`，移除 worktree，删除分支 |
| `wip/adopt-workflow-3-1` @ `9d5eab4` | 1 个独有提交（2026-08-12，"preserve local workflow 3.1 adoption"），无 worktree | 打 tag `archive/adopt-workflow-3-1` 后删除分支 |

各 worktree 中未提交的 `.workflow/` 评审证据（共 262 个文件）已原样复制到本地 `.worktrees/_archive/`（被 `.gitignore` 忽略，不进入公开仓库）。

## 3. 处置清单

### 3.1 保留

| 内容 | 处理 |
|---|---|
| T0–T3 分级、`config/workflow-policy.json`、`core/workflow_policy.py`、`workflow_classification.py` | 保留；Candidate/Receipt 从必需改为可选（D3） |
| `docs/workflow/core-lifecycle.md` | 改写为精简生命周期，删除 Candidate/Receipt/Delivery Graph 的强制段落 |
| 7 个 skill：`product-positioning`、`prd-authoring`、`spec-authoring`、`plan-authoring`、`test-plan-authoring`、`review-gate`、`project-governance` | 保留；采用 gpt6 分支的 `references/` 瘦身结构 |
| gpt6 分支的 `agents/workflow-artifact-reviewer.md`、`workflow-technical-reviewer.md` | 摘入，作为四个工具共用的独立评审 agent |
| gpt6 分支的 Qoder 打包：`.qoder-plugin/plugin.json`、`test_qoder_plugin.py`、ADR 0007 | 摘入；清单只列 7 个 skill 和 2 个评审 agent |
| 中英双语文档与 `bilingual_lint.py --strict` | **全部保留**（D4）；新增文档一律中英成对 |
| `content_neutrality` 检查、`examples/` | 保留，按新 Policy 更新 |

### 3.2 归档（移动，不删除）

| 内容 | 去向 |
|---|---|
| `skills/orchestrate-delivery-graph/`、`config/delivery-graph.json`、`core/artifact_review.py` 及其测试 | `skills/archive/`、`config/archive/`、`core/legacy/`、`tests/legacy/`（默认不收集） |
| `skills/global-launch-review/` | `skills/archive/` |
| `skills/multi-agent-coordination/` | `skills/archive/`；"每个 agent 一个 worktree、提交前 rebase"并入 `project-governance` |
| `scripts/gate-check.py` | `scripts/archive/` |
| `docs/00–12、90` 编号手册、`docs/agent_engineering_workflow_*_v1.0_*.md` | `docs/archive/handbook-v2/`；先从 `10-coding-practices`、`90-pitfalls` 摘取仍有效内容进 skill references |
| `docs/11-governance`、`docs/90-pitfalls` 的 `_index_en.md` / `_index_zh.md` | **原位保留为跳转页**，指向归档位置（满足 D5 的 EgoZone 链接，也满足 `bilingual_lint` R5） |
| `docs/platforms/hermes.md`、`openclaw.md` | `docs/archive/platforms/` |
| Candidate / Receipt 代码 | 本次只取消强制，代码保留；三个月无人使用再评估（D3） |

### 3.3 新增

| 内容 | 说明 |
|---|---|
| `config/tools.example.json` | 工具登记表：每个工具的 skills 目录、agents 目录、规则文件、hook 接入方式。带本机路径的实际配置不入库 |
| 平台映射（每份中英成对）：`antigravity`（新）、`qoder`（按精简流程重写）、`claude-code`（补齐）、`codex`（更新）、`mapping-template`（新增工具检查单） | 只讲工具怎么加载 skills、agents、规则和 hooks，不重新定义流程 |
| `scripts/install_skills.sh` | 读 `config/tools.json`，把 `skills/*`、`agents/*` symlink 到各工具目录；Qoder 也可走本地插件导入。脚本写入 `~/`，**由你本人执行** |
| `config/guard/irreversible-commands.json` + `scripts/guard_irreversible.py` | 唯一的拒绝清单与纯函数判定，四个工具的 hook 都调用它 |
| `config/hooks/` 每个工具一份模板 | Claude Code `PreToolUse`；Antigravity `hooks.json` `PreToolUse`；Qoder `~/.qoder/settings.json` `PreToolUse`；Codex 当前版本的命令规则或审批策略。实施前对照官方文档核实 |

## 4. Owner 决定记录（2026-12-14）

| # | 决定 |
|---|---|
| D1 | 走精简流程：本计划 + 全量验证 + 独立评审 |
| D2 | gpt6 分支摘取 skills 瘦身、评审 agent、Qoder 打包；其余打 tag 归档 |
| D3 | Candidate/Receipt 本次只取消强制，代码保留 |
| D4 | **所有文档保持中英双语** |
| D5 | 原位置留跳转页，不改 EgoZone |
| D6 | Hermes 分支直接删除；本地已删，远程另行授权 |
| 全局 AGENTS.md | 按草案生效（2026-12-14 已写入；原文件已备份在仓库外） |
| `.py` 权限 | 保持只有 Claude Code、Codex 可改 |

## 5. 实施顺序

| 阶段 | 内容 | 执行者 | 不可逆动作 |
|---|---|---|---|
| P0 | 复制 v4 独有文档；按 2 节处置 worktree、分支、tag | 文档复制由 Antigravity；git 操作逐项授权 | **是**：删分支、移除 worktree、打 tag |
| P1 | 按 3.2 移动；改写 core-lifecycle、Policy、AGENTS.md、README（中英）；更新 CI | 文档与配置由 Antigravity；`.py` 移动与修改由 Claude Code / Codex | 否 |
| P2 | 按 3.3 新增 | 文档与配置由 Antigravity；`guard_irreversible.py`、`install_skills.sh`、`test_qoder_plugin.py` 由 Claude Code / Codex | 否 |
| P3 | 全量验证 + 独立评审 | 评审 agent（非作者） | 否 |
| P4 | commit；push 到公开仓库另行决定 | 你授权后执行 | **是** |

## 6. 验证

| 检查 | 方法 | 通过标准 |
|---|---|---|
| 全量测试 | `python3 -B -m pytest -p no:cacheprovider -q` | 全部通过；`tests/legacy/` 不被收集 |
| 示例与自检 | `check_workflow.py check`：`examples/minimal-t1`、`examples/full-t2`、`.` | 通过 |
| 双语 | `python3 scripts/bilingual_lint.py --strict .` | 通过 |
| 内容中立 | `python3 scripts/check_content_neutrality.py` | 通过 |
| 链接 | 仓库内相对链接检查；两处跳转页存在 | 无断链 |
| 拦截 | `guard_irreversible.py` 单元测试：`git push`、`git push --force`、`bash scripts/deploy.sh`、`launchctl kickstart` 拒绝；`git status`、`git diff`、`pytest` 放行 | 全部符合 |
| 工具登记表 | 每个登记工具都有中英平台映射和 hook 模板；Qoder 插件清单与 7 个 skill 一致 | 全部符合 |
| hooks 冒烟 | 你在四个工具里各试一次 `git push --dry-run` | 均被拦截 |
| skills 加载 | 四个工具各触发一次 `prd-authoring`，确认加载的是同一份源；Qoder 插件中归档 skill 不出现 | 全部通过 |
| 卫生 | `git diff --check`；归档前后文件清单比对 | 无空白错误、无文件丢失 |

## 7. 影响与回退

- **GEW**：只读参考，无运行时依赖，不受影响。
- **EgoZone**：链接由原位跳转页承接；它的 CI 不调用 AEW 脚本。
- **公开仓库**：README/CHANGELOG（中英）说明 4.0 改为"规范库"形态及归档路径。
- **回退**：只移动不删除；P4 前 main 不变；被删分支在打 tag 后仍可恢复，Hermes 分支在远程仍有副本。

## 范围

将 Agent Engineering Workflow 从可执行工作流引擎收缩为平台无关的 4.0.0 工程规范库，
由 Codex、Claude Code、Antigravity 与 Qoder 共用。归档未使用的 delivery-graph 编排、
已停用平台（Hermes、OpenClaw）、旧版 `gate-check.py` 与 v2 编号手册，同时保留中英
跳转页、可选 Candidate/Receipt CLI 工具以及共享的确定性不可逆命令拦截。

## 验收标准

- Policy `4.0.0` 明确设置 `commit_evidence.candidate_required = false` 与
  `receipt_required = false`，并保留可选 CLI 子命令。
- 7 个自包含的在用 Skills 与 2 个只读评审 agent 在全部四个登记工具中一致导出
  （`config/tools.example.json` 与 `.qoder-plugin/plugin.json`），且
  `skills/archive/` 下不存在 `SKILL.md`。
- `config/guard/irreversible-commands.json` 与 `scripts/guard_irreversible.py`
  跨 Claude Code、Antigravity、Qoder 与 Codex hook 协议执行同一份拒绝清单。
- 在用测试、归档测试（`--run-legacy`）、T1/T2/本仓库自检、严格双语检查、内容中立
  扫描、相对链接检查与 `git diff --check` 全部通过。

## 关键旅程

1. 开发者使用 `config/tools.json` 运行 `scripts/install_skills.sh`，从单一来源把
   7 个在用 Skills 与 2 个评审 agent symlink 到 Codex、Claude Code、Antigravity 与
   Qoder。
2. Agent 在任意一个工具中尝试执行不可逆命令（`git push`、`deploy.sh`、`launchctl`、
   `pkill -f`），均被 `scripts/guard_irreversible.py` 确定性拦截。
3. 外部链接访问 `docs/11-governance/` 或 `docs/90-pitfalls/` 时，可通过中英跳转页
   到达归档手册，无断链。

## 测试边界

运行 `python3 -B -m pytest -p no:cacheprovider -q`（在用测试）与 `--run-legacy`
（归档测试），对 `examples/minimal-t1`、`examples/full-t2` 与 `.` 运行
`scripts/check_workflow.py check`，运行 `scripts/bilingual_lint.py --strict .`、
`scripts/check_content_neutrality.py`、在用文档相对链接检查与 `git diff --check`。
本机四工具 hook 冒烟（`git push --dry-run`）与用户主目录 symlink 安装由人类所有者
手动执行。

## 评审边界

在请求提交授权前，由独立于实现会话的 Technical reviewer 评审完整 diff、验证结果
与范围边界。检查通过不能替代独立评审。

## 提交边界

本任务不授予 `git commit`、`git push`、`merge`、`deploy`、`release` 或对外通信权限。
每一项不可逆动作均需人类所有者另行明确授权。

