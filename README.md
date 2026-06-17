# 科研立项挖掘与对标增强 Skill

版本：v0.1  
用途：针对一个已有成果、Demo、软件原型、工程方法或立项书草稿，按公司科研项目管理规则完成科研题目挖掘、立项书审查、行业/开源对标补强、立项书草稿生成和结题倒推。

## 1. 这个 Skill 做什么

它不是科研全过程管理系统，也不是成果资产库。它每次只处理用户当前提供的一个成果包或一份立项材料，临时完成：

1. 成果快照提取；
2. 科研属性判断；
3. 立项题目挖掘；
4. 立项书审查与修订；
5. 行业对标与开源参考检索；
6. 结题验收证据倒推；
7. 软著、专利、论文、专有技术、成果奖等规划建议。

核心转换链路：

> 业务痛点 → 技术问题 → 研究对象 → 技术路线 → 创新点 → 技术经济指标 → 成果形式 → 验收证据 → 激励/归档材料

## 2. 目录结构

```text
research-project-skill/
  SKILL.md
  README.md
  CLAUDE_PROJECT_INSTRUCTIONS.md
  CODEX_START_PROMPT.md
  source_notes.md
  rules/
    research_rules.md
    incentive_rules.md
    review_checklist.md
    benchmark_search_rules.md
  templates/
    output_formats.md
  examples/
    测风塔_review_comments.md
    测风塔_before.md
    测风塔_after.md
```

## 3. 推荐使用方式

### Claude / Claude Project

把整个目录作为项目材料上传，或把 `SKILL.md` 作为主指令，把 `rules/` 和 `examples/` 作为知识文件。首次对话中可直接使用：

```text
请按 research-project-skill 执行 /挖掘科研题目。
成果说明如下：……
```

### Codex

把整个目录放到仓库的 `docs/skills/research-project-skill/`，或直接把 `CODEX_START_PROMPT.md` 作为启动提示词。Codex 不需要实现 Python 应用，除非用户另行要求。

### ChatGPT

把 `SKILL.md` + 对应规则文件 + 成果材料一起发给模型；若只想快速使用，可以把 `科研立项挖掘与对标增强Skill_完整包.md` 复制进对话。

## 4. 五个主命令

- `/挖掘科研题目`：有成果或 Demo，但不知道怎么立项。
- `/审查立项书`：已有草稿，判断硬伤和修改优先级。
- `/补强行业对标`：需要国内外现状、发展趋势、对标对象、GitHub/Gitee/论文/专利线索。
- `/生成立项书草稿`：已有题目和基础材料，生成完整立项书文本。
- `/结题倒推`：已有立项书或项目已立项，倒推验收材料、过程留痕、成果规划。

## 5. 设计原则

1. 轻量：不做本地数据库、不做 UI、不做向量库、不做长期成果资产库。
2. 命令化：用户按需调用，不强制跑完整流水线。
3. 规则优先：公司管理办法和激励办法是硬约束。
4. 示例驱动：测风塔 before/after 是核心 few-shot 样例。
5. 对标增强：联网检索只在需要时触发，且必须保留来源、判断可信度。
6. 结题倒推：立项阶段就检查未来是否可验收、可归档、可申奖。

## 6. 使用边界

本 Skill 可以帮助形成更像科研项目的表达，但不能替代公司正式审批、科技信息部审核、主任师/副总工判断、专利代理意见、查新结论或财务合规审查。
