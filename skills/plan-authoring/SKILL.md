---
name: plan-authoring
description: Write an implementation plan for approved requirements and design, or revise the Plan node of governed delivery. Exclude general advice and routine maintenance checklists.
license: MIT
metadata:
  version: 4.0.0
  author: Agent Engineering Workflow
  tags: [workflow, planning, plan]
  related_skills: [spec-authoring, test-plan-authoring, project-governance]
---

# Plan Authoring

## 概述

Plan 是 Spec 到可执行代码之间的桥梁。Spec 回答"做什么"，Plan 回答"怎么做、分几步、谁做"。

## 核心规则

1. **每个 task 必须是 XS/S/M**（L 要拆）。XS ≈ 30min，S ≈ 1-2h，M ≈ 半天
2. **每个 task 有 checkbox 验收标准**——能通过跑代码或脚本验证
3. **依赖图无环**——T-NNN 被 T-MMM 阻塞时必须显式声明
4. **预估耗时 + 实际耗时**——Retro 时回填，校准未来预估

## 模板与检查单

正式撰写时按需读取 [模板](references/template.md) 和 [检查单](references/checklist.md)。
模板的阶段数量和示例不得取代当前任务的实际依赖与批准范围。
人工路径由人类确认签字；经人类事先批准的独立评审也可作为评审依据，不能自我签字。

## 与 Tier 系统的关系

- T0（直做）：不需要 Plan
- T1（轻量）：一页计划即可，覆盖范围、验收、关键用户旅程和测试/评审/提交边界
- T2（完整）：完整 Plan 是强制 Gate，通过后进入 `test-plan-authoring`
