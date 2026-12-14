---
name: product-positioning
description: Evaluate a product idea or write its positioning memo using WHO, WHY, WHY NOW, mechanism and non-goals. Exclude ongoing implementation, routine maintenance and technical diagnosis.
license: MIT
metadata:
  version: 4.0.0
  author: Agent Engineering Workflow
  tags: [product, positioning, discovery, planning, gate]
  related_skills: [prd-authoring, spec-authoring, project-governance]
---

# Positioning Memo Authoring

用于明确要求的 Positioning Memo 文档或当前交付流程中的对应制品。先识别用户要的是
咨询、草稿评审还是正式交付；普通讨论不需要创建 Manifest 或审批流程。

## 确定当前任务

- 正式交付遵循目标项目规则、当前 Tier 和已批准范围；所需上游输入是
  目标用户、痛点和范围。引用有效上游，不复制已有内容或把已通过的任务从头重做。
- 草稿可以被分析并给出缺口反馈，不把一次文档咨询当作已通过交付 Gate。
  正式进入后续节点仍须满足项目规定的前置条件。
- 配置、文案、局部修复按项目适用路径处理，不因为使用本技能就补全套
  T2 制品。不把用户的格式偏好推断成范围或权限变化。

## 写作与检查

确认确实需要撰写或详细检查本制品时，读取
[写作指南](references/writing-guide.md) 和 [模板](references/template.md)，
使用对应章节和质量检查项。只加载相关上游及目标项目的目录规范；新文件位于
`docs/positioning/<feature>.md`，或目标项目明确规定的位置。

验收标准应可验证，数字和约束应有依据。不适用的章节说明原因；不编造
接口、用户数据、指标或审批。发现目标、范围或架构选择变化时，按当前
项目的授权规则处理，并只重新验证受影响的节点。

## Gate 与继续执行

Positioning 需要人类明确确认，或经人类事先批准后的独立评审 PASS；不能自我签字，
缺失授权时指出具体缺口。

本技能提供制品写作指导；它不授予 commit、push、merge、部署或外部发送权限。
生命周期与 Tier 规则见 `project-governance`；通过后进入 `prd-authoring`。
