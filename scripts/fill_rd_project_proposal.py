#!/usr/bin/env python3
"""Fill the HEPDI R&D project proposal DOCX template from JSON data.

The script intentionally fills only user-provided values. Missing personnel,
budget, schedule, and approval fields remain blank.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEMPLATE = ROOT / "assets" / "rd_project_proposal_template.docx"


KEY_ALIASES = {
    "project_name": ["project_name", "研发项目名称", "项目名称"],
    "applicant_unit": ["applicant_unit", "申报单位"],
    "project_leader": ["project_leader", "研发项目负责人", "项目负责人"],
    "date_range": ["date_range", "起止年限", "研究起止年月"],
    "cover_date": ["cover_date", "落款年月"],
    "project_category": ["project_category", "研发项目类别"],
    "research_mode": ["research_mode", "研发模式"],
    "partner_unit": ["partner_unit", "委托合作单位"],
    "technical_field": ["technical_field", "项目所属技术领域"],
    "tech_economic_goal": ["tech_economic_goal", "项目技术经济目标"],
    "achievement_form": ["achievement_form", "项目成果形式"],
    "background": ["background", "选题背景"],
    "main_content": ["main_content", "主要研究内容"],
    "goals_outputs": ["goals_outputs", "研究目标与成果"],
    "overview_basic": ["overview_basic", "研发项目概述", "基本情况"],
    "leader_achievements": ["leader_achievements", "项目负责人业绩"],
    "feasibility_background": ["feasibility_background", "项目提出的背景"],
    "state_of_art": ["state_of_art", "国内外技术现状", "发展趋势及现有工作基础"],
    "necessity": ["necessity", "项目实施的意义与必要性"],
    "feasibility": ["feasibility", "项目实施的可行性分析"],
    "rd_targets": ["rd_targets", "主要研发目标"],
    "detailed_content": ["detailed_content", "具体内容"],
    "technical_route": ["technical_route", "技术路线"],
    "key_technologies": ["key_technologies", "技术关键"],
    "benefit_analysis": ["benefit_analysis", "技术经济效益分析"],
    "application_prospect": ["application_prospect", "推广应用前景分析"],
    "business_value": ["business_value", "提高经营业绩的作用"],
    "conclusion": ["conclusion", "主要结论"],
}


PLAN_SECTION_MAP = {
    "feasibility_background": "项目提出的背景",
    "state_of_art": "项目领域国内外技术现状、发展趋势及现有工作基础",
    "necessity": "项目实施的意义与必要性",
    "feasibility": "项目实施的可行性分析(技术、人员、经费)",
    "rd_targets": "项目实施的主要研发目标(预期总目标、阶段性目标)",
    "detailed_content": "项目与开发的具体内容(详细描述)",
    "technical_route": "项目研究技术路线",
    "key_technologies": "项目的技术关键(包括技术难点、创新点)",
    "benefit_analysis": "技术经济效益分析(经济、社会、环境)",
    "application_prospect": "推广应用前景分析(产业化可行性)",
    "business_value": "对公司提高经营业绩的作用",
}


def value(data: dict, key: str) -> str:
    for alias in KEY_ALIASES[key]:
        item = data.get(alias)
        if item is None:
            continue
        if isinstance(item, list):
            return "\n".join(str(x).strip() for x in item if str(x).strip())
        text = str(item).strip()
        if text:
            return text
    return ""


def set_cell_text(cell, text: str) -> None:
    if not text:
        return
    cell.text = text


def first_nonempty_cells(row) -> list:
    cells = []
    seen = set()
    for cell in row.cells:
        if id(cell._tc) in seen:
            continue
        seen.add(id(cell._tc))
        cells.append(cell)
    return cells


def fill_basic_info_table(doc: Document, data: dict) -> None:
    if len(doc.tables) < 2:
        return
    table = doc.tables[1]
    row_map = {
        "研发项目名称": "project_name",
        "研发项目类别": "project_category",
        "研发模式": "research_mode",
        "委托合作单位": "partner_unit",
        "项目所属": "technical_field",
        "项目技术": "tech_economic_goal",
        "项目成果形式": "achievement_form",
        "选题背景": "background",
        "主要研究内容": "main_content",
        "研究目标与": "goals_outputs",
        "研究起止年月": "date_range",
    }
    for row in table.rows:
        cells = first_nonempty_cells(row)
        if len(cells) < 2:
            continue
        label = cells[0].text.replace("\n", "").strip()
        for prefix, key in row_map.items():
            if label.startswith(prefix):
                set_cell_text(cells[1], value(data, key))
                break


def fill_cover(doc: Document, data: dict) -> None:
    replacements = {
        "研发项目名称：": value(data, "project_name"),
        "申 报 单 位：": value(data, "applicant_unit"),
        "研发项目负责人：": value(data, "project_leader"),
        "起止年限：": value(data, "date_range"),
    }
    for paragraph in doc.paragraphs:
        text = paragraph.text
        for prefix, item in replacements.items():
            if item and prefix in text:
                paragraph.text = prefix + item


def insert_paragraph_after(paragraph: Paragraph, text: str) -> Paragraph:
    new_p = OxmlElement("w:p")
    paragraph._p.addnext(new_p)
    inserted = Paragraph(new_p, paragraph._parent)
    for line in text.splitlines():
        if inserted.text:
            inserted.add_run().add_break()
        inserted.add_run(line)
    return inserted


def fill_plan_sections(doc: Document, data: dict) -> None:
    for key, heading in PLAN_SECTION_MAP.items():
        text = value(data, key)
        if not text:
            continue
        for paragraph in doc.paragraphs:
            if paragraph.text.strip() == heading:
                insert_paragraph_after(paragraph, text)
                break

    overview = value(data, "overview_basic")
    if overview:
        for paragraph in doc.paragraphs:
            if "本研发项目名称为：" in paragraph.text:
                paragraph.text = overview
                break

    conclusion = value(data, "conclusion")
    if conclusion:
        for paragraph in doc.paragraphs:
            if paragraph.text.strip() == "(七)  主要结论":
                insert_paragraph_after(paragraph, conclusion)
                break


def main() -> int:
    parser = argparse.ArgumentParser(description="Fill R&D project proposal DOCX")
    parser.add_argument("--data", required=True, type=Path, help="JSON data file")
    parser.add_argument("--output", required=True, type=Path, help="Output DOCX path")
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE)
    args = parser.parse_args()

    data = json.loads(args.data.read_text(encoding="utf-8-sig"))
    doc = Document(args.template)
    fill_cover(doc, data)
    fill_basic_info_table(doc, data)
    fill_plan_sections(doc, data)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    doc.save(args.output)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
