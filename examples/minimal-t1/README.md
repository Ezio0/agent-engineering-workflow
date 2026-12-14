# examples/minimal-t1

一个跑通 T1 门控的最小项目骨架。假设背景：给内部团队做个 **Slack 每日站会 Bot**。

## 结构

```text
minimal-t1/
├── .kanban/README.md              # Kanban 注册
├── .workflow/
│   ├── manifest.json              # T1 任务清单、角色与产物路径
│   └── tier                       # 历史 Tier 说明
├── docs/
│   ├── lean-scope.md              # T1 精简范围（范围、验收、关键旅程与边界）
│   └── 00-positioning/
│       └── slack-standup-bot_positioning_v1.0_2026-07-15.{en,zh}.md
└── README.md                      # 本文件
```

## 验证

在仓库根目录执行：

```bash
python3 scripts/check_workflow.py check --project-root examples/minimal-t1
```

预期以 `PASS` 结束。

## 学到什么

- T1 只需一份 `docs/lean-scope.md` 覆盖范围、验收标准、关键旅程和测试/评审/提交边界
- `.workflow/manifest.json` 显式声明任务、Tier、角色与产物路径
- Kanban 可以是一个 `README.md`，不需要复杂系统

## 下一步

想升级到 T2？看 [`../full-t2/`](../full-t2/)。
