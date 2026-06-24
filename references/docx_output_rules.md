# 研发项目立项书 DOCX 输出规则

本文件用于所有需要生成《研发项目立项书》的任务。目标是交付可编辑、可继续在 Word/OA 流转的 `.docx`，而不是只给 Markdown 文本。

## 1. 默认交付物

正式成稿默认交付：

- `.docx`：《研发项目立项书》；
- 可选 `.md`：同内容过程稿，便于用户预览和继续修改。

若用户只要求“给我段落”或“先帮我想内容”，可以只在对话中输出；一旦用户要求“生成立项书/立项书草稿/按模板写”，默认应落盘 `.docx`。

## 2. 模板与资源

优先使用 `assets/rd_project_proposal_template.docx` 作为 Word 模板。该模板由公司管理办法附件中的《研发项目立项书》格式转换而来。

若模板文件不可用，可按 `references/rd_project_proposal_format.md` 重建同名章节和表格，但须明确说明未使用原模板。

可用辅助脚本：

```powershell
python scripts/fill_rd_project_proposal.py --data proposal.json --output 研发项目立项书_项目简称.docx
python scripts/check_proposal_text.py --data proposal.json
```

`proposal.json` 只写用户已经提供或可根据材料稳健代拟的字段。常用键包括：

- `project_name`、`applicant_unit`、`project_leader`、`date_range`
- `project_category`、`research_mode`、`partner_unit`、`technical_field`
- `tech_economic_goal`、`achievement_form`
- `background`、`main_content`、`goals_outputs`
- `overview_basic`、`feasibility_background`、`state_of_art`、`necessity`、`feasibility`
- `rd_targets`、`detailed_content`、`technical_route`、`key_technologies`
- `benefit_analysis`、`application_prospect`、`business_value`、`conclusion`

缺失字段不要写入 JSON；脚本会保持模板对应位置为空。

`check_proposal_text.py` 只做正文质量和模板安全检查，包括字段长度、重复、夸大词、功能清单化、审批字段误填和人工确认提示。该脚本不检查预算平衡、高新认定、费用科目、辅助账、领料单或研发费用归集。

## 3. 空字段处理

模板中的人员、经费、进度、审批意见等字段，用户未提供时保持空白，不写“待填”“待定”“无”来占位，除非用户明确要求用占位符。

对话回复中用“待补充信息”列出缺口即可。

预算、高新认定、研发费用归集、辅助账、财务口径等由用户人工确认。本 Skill 只能转写用户已确认的字段或保持空白，不给金额建议、预算科目建议、高新口径判断或费用归集判断。

## 4. DOCX 质量要求

- 使用真实 Word 段落、标题和表格，不用截图替代表格。
- 表格内容要可编辑，不能把表格整页转成图片。
- 不要在正文中保留 AI 工作说明、提示词、内部检查清单、脚本路径或“本 skill”字样。
- 若涉及公式或符号，必须使用 Word 可编辑公式或普通可编辑文本；不得用公式图片，不得把 `B_{s,t}` 这类符号写成代码样式。
- 不编造项目负责人、项目组成员、经费、起止时间、应用单位、论文专利状态。
- “一、基本信息”必须像摘要页，不得写成完整论证报告。重点检查“选题背景”“主要研究内容”“研究目标与成果”是否过长，政策依据、参考文献、公式、图表、算法细节和详细出处是否误放入基本信息。
- 基本信息表格单元格内避免超长段落：超过 600 字应优先压缩或移入计划书正文，严禁生成 800 字以上长段落。
- “二、研发项目计划书”必须承接并展开基本信息，不能只是复制基本信息原文；若基本信息比计划书更详细，判定为需要重写。
- 生成后检查研究内容、目标成果、进度计划、成果形式和验收证据是否能相互对应。

## 5. 视觉 QA

生成 `.docx` 后尽量按 documents skill 规则执行渲染检查：

1. 将 DOCX 渲染为 PNG 或 PDF；
2. 检查标题、基本信息表、计划书起始页、图表页、经费/进度/审批相关页面、长段落和分页是否明显错乱；
3. 若渲染工具不可用，至少用 `python-docx`/OOXML 结构检查确认文档可打开、表格存在、关键字段已写入。

若没有完成视觉渲染 QA，最终回复中说明“已做结构检查，未做视觉渲染 QA”。

## 6. 文件命名

建议输出到用户当前项目或指定目录：

```text
研发项目立项书_{项目名称或短题}_{YYYYMMDDHHmmss}.docx
```

文件名去掉 Windows 非法字符，过长时截断。若用户指定路径或文件名，从其指定。
