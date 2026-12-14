# 平台映射模板

> 英文版本：[mapping-template.md](mapping-template.md)

为规范库新增一个编码工具时使用本模板。映射只说明该工具如何加载共享 skills、评审
agent、规则和 hooks，绝不重新定义 Tier 规则或授权边界。

## 1. 新增工具检查单

- [ ] 在 `config/tools.example.json` 中登记该工具（skills 目录、agents 目录、
      规则文件、hook 配置路径、hook 模板、中英平台映射路径）。
- [ ] 在 `config/hooks/` 下新增 hook 或命令策略模板，调用
      `scripts/guard_irreversible.py` 读取 `config/guard/irreversible-commands.json`。
- [ ] 对照该工具官方文档核实 hook 的 stdin/stdout/退出码契约，并在
      `scripts/guard_irreversible.py` 与 `tests/unit/test_guard_irreversible.py`
      中补充协议支持和单元测试。
- [ ] 新增中英成对的 `docs/platforms/<tool>.md` 与 `docs/platforms/<tool>-zh.md`，
      保持 h1/h2/h3 标题结构一致。
- [ ] 运行 `scripts/install_skills.sh --tool <tool> --dry-run`、pytest、
      `bilingual_lint.py --strict .` 和 `check_content_neutrality.py`。
- [ ] 在本机执行冒烟检查：从 symlink 源加载 `prd-authoring`，并确认
      `git push --dry-run` 被拦下。

## 2. 加载共享 Skills、Agent 与规则

说明用户级与项目级路径、可选插件清单，以及如何以只读方式调用独立评审 agent。

## 3. 不可逆命令拦截

说明 hook 配置文件位置、匹配的工具名、stdin/stdout/退出码契约（特别说明失败时是
fail-open 还是 fail-closed），以及 `config/hooks/` 下的模板路径。

## 4. 权限边界

列出该工具特有的界面按钮、权限旗标或模式，明确它们绝不等同于 commit、push、merge、
deploy、release 或对外通信授权。
