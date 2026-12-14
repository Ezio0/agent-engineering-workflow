---
name: test-plan-authoring
description: Design critical user journeys and verification for a requested test plan or governed Test Plan node. Exclude routine test execution and read-only diagnosis.
license: MIT
metadata:
  version: 4.0.0
  author: Agent Engineering Workflow
  tags: [workflow, testing, test-plan]
  related_skills: [plan-authoring, review-gate, project-governance]
---

# Test Plan Authoring

## 概述

Test Plan 回答"怎么知道做对了"。它在写代码前定义验证策略，确保测试验证的是"代码该做什么"而不是"代码做了什么"。

## 核心规则

1. **CUJ（Critical User Journey）列表**：显式列出必须 100% 覆盖的关键用户路径
2. **测试层次**：按风险把检查放在能验证行为的最低有效层；不要为凑数量添加测试
3. **覆盖率要求**：使用项目 Policy 或批准的测试边界；示例阈值不是所有任务的门槛
4. **无真实 PII**：只用合成 / 脱敏数据
5. **每层有 mock 策略 + 速度预算**

## 模板与检查单

正式撰写时按需读取 [模板](references/template.md) 和 [检查单](references/checklist.md)。
模板服务于当前 Tier，不能强制配置或文案维护补齐不适用的测试层；历史清单中的数字
须与当前 Policy 和已批准测试边界核对。人工路径由人类确认签字；经人类事先批准的
独立评审也可作为评审依据，不能自我签字。

## 验证停止条件

完成项目要求和变更相关的有效检查后，只有新改动、失败、过期或失配证据、
未解决的具体风险才扩大或重跑。项目强制全量测试仍执行。文案和配置用有意义的
格式、结构、链接或行为验证；不为证明改了文字而新建逐字匹配的测试。

## 与 Tier 系统的关系

- T0（直做）：测试仍然必须，但不需要 Test Plan 文档
- T1（轻量）：在精简计划中说明 CUJ 和测试边界；项目未要求时不另建完整 Test Plan
- T2（完整）：Test Plan 是强制 Gate
