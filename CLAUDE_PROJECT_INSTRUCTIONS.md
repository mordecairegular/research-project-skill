# Claude Project / Claude Skill 使用说明

## 1. 推荐配置

把以下文件上传到 Claude Project：

- `SKILL.md`
- `rules/research_rules.md`
- `rules/incentive_rules.md`
- `rules/review_checklist.md`
- `rules/benchmark_search_rules.md`
- `examples/测风塔_review_comments.md`
- `examples/测风塔_before.md`
- `examples/测风塔_after.md`

Project Instructions 可写：

```text
请优先按 research-project-skill/SKILL.md 执行。用户输入科研成果、Demo、立项书或审查意见时，自动识别应使用 /挖掘科研题目、/审查立项书、/补强行业对标、/生成立项书草稿 或 /结题倒推。输出以 Markdown 为主。不要设计应用系统，不要建立成果资产库，不要编造来源、论文、专利、软著、查新结论或测试数据。
```

## 2. 常用调用

### 挖掘题目

```text
/挖掘科研题目

成果名称：……
已有基础：……
业务痛点：……
希望：判断是否适合科研立项，并给出题目候选。
```

### 审查立项书

```text
/审查立项书

请根据 rules 和 examples 审查这份立项书，重点看科研属性、行业背景、对标对象、成果等级、结题证据。
```

### 补强对标

```text
/补强行业对标

项目方向：……
请优先检索企业官网、产品页、年报/公告、标准、专利、论文、GitHub/Gitee，并输出可写入立项书的段落。
```

### 生成草稿

```text
/生成立项书草稿

题目：……
项目类型：一般科研
已有基础：……
对标材料：……
请生成完整立项书草稿。
```

### 结题倒推

```text
/结题倒推

请根据这份立项书倒推验收材料、过程留痕、软著/论文/专利规划、应用证明和经济效益证明。
```

## 3. Claude 使用注意

- 如果 Claude 当前环境不能联网，`/补强行业对标` 应输出检索方案和待核验来源，不得编造。
- 如果材料太长，先让 Claude 输出“问题清单 + 修改优先级”，再分章节生成。
- 如果要做正式 Word，建议先输出 Markdown，再交给 docx 模板工具处理。
