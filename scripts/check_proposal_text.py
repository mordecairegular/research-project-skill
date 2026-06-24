#!/usr/bin/env python3
"""Check proposal JSON text quality without judging budget or high-tech rules.

This script is intentionally limited to writing-quality and form-safety checks.
It does not validate budget balance, high-tech qualification, auxiliary ledgers,
expense categories, or R&D cost collection rules.
"""

from __future__ import annotations

import argparse
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


TEXT_KEYS = {
    "background": ["background", "选题背景"],
    "main_content": ["main_content", "主要研究内容"],
    "goals_outputs": ["goals_outputs", "研究目标与成果"],
    "overview_basic": ["overview_basic", "研发项目概述", "基本情况"],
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

LENGTH_LIMITS = {
    "background": 600,
    "main_content": 900,
    "goals_outputs": 800,
}

EXAGGERATION_TERMS = [
    "国际领先",
    "国内领先",
    "国内首创",
    "行业领先",
    "首创",
    "填补空白",
    "颠覆",
    "最优",
    "彻底解决",
    "完全解决",
    "保证",
]

FUNCTION_WORDS = ["支持", "实现", "具备", "提供", "完成", "导入", "导出", "查询", "管理"]
RESEARCH_WORDS = ["针对", "问题", "研究", "形成", "验证", "通过", "机制", "方法"]
PLACEHOLDER_WORDS = ["待定", "待填", "TBD", "N/A"]
MANUAL_CONFIRM_PATTERNS = ["预算", "经费", "高新", "辅助账", "领料", "财务", "研发费用"]
APPROVAL_PATTERNS = ["审批意见", "科技信息部意见", "财务意见", "公司审查意见"]


@dataclass
class Finding:
    severity: str
    code: str
    field: str
    message: str


def canonical_value(data: dict, key: str) -> str:
    for alias in TEXT_KEYS[key]:
        item = data.get(alias)
        if item is None:
            continue
        if isinstance(item, list):
            text = "\n".join(str(x).strip() for x in item if str(x).strip())
        else:
            text = str(item).strip()
        if text:
            return text
    return ""


def iter_text_fields(data: dict) -> Iterable[tuple[str, str]]:
    for key in TEXT_KEYS:
        text = canonical_value(data, key)
        if text:
            yield key, text


def normalize(text: str) -> str:
    return re.sub(r"\s+", "", text)


def repeated_chunk(a: str, b: str, size: int = 20) -> str:
    left = normalize(a)
    right = normalize(b)
    if len(left) < size or len(right) < size:
        return ""
    chunks = {left[i : i + size] for i in range(0, len(left) - size + 1)}
    for i in range(0, len(right) - size + 1):
        chunk = right[i : i + size]
        if chunk in chunks:
            return chunk
    return ""


def check_lengths(data: dict) -> list[Finding]:
    findings: list[Finding] = []
    for key, limit in LENGTH_LIMITS.items():
        text = canonical_value(data, key)
        if len(text) > limit:
            findings.append(
                Finding(
                    "WARN",
                    "LONG_BASIC_FIELD",
                    key,
                    f"字段长度 {len(text)} 字，超过建议上限 {limit} 字；优先压缩或移入计划书正文。",
                )
            )
    return findings


def check_repetition(data: dict) -> list[Finding]:
    fields = list(iter_text_fields(data))
    findings: list[Finding] = []
    for index, (left_key, left_text) in enumerate(fields):
        for right_key, right_text in fields[index + 1 :]:
            chunk = repeated_chunk(left_text, right_text)
            if chunk:
                findings.append(
                    Finding(
                        "WARN",
                        "REPEATED_TEXT",
                        f"{left_key}/{right_key}",
                        f"发现连续重复片段：{chunk}",
                    )
                )
    return findings


def check_exaggeration(data: dict) -> list[Finding]:
    findings: list[Finding] = []
    for key, text in iter_text_fields(data):
        terms = [term for term in EXAGGERATION_TERMS if term in text]
        if terms:
            findings.append(
                Finding(
                    "WARN",
                    "EXAGGERATION",
                    key,
                    "存在需核验或降实的表达：" + "、".join(sorted(set(terms))),
                )
            )
    return findings


def check_function_list_risk(data: dict) -> list[Finding]:
    findings: list[Finding] = []
    for key, text in iter_text_fields(data):
        function_hits = sum(text.count(word) for word in FUNCTION_WORDS)
        research_hits = sum(text.count(word) for word in RESEARCH_WORDS)
        if function_hits >= 5 and research_hits < 3:
            findings.append(
                Finding(
                    "WARN",
                    "FUNCTION_LIST_RISK",
                    key,
                    "功能性动词较多但研究问题/方法/证据表达不足，可能像普通开发任务。",
                )
            )
    return findings


def check_placeholder_and_approval(data: dict) -> list[Finding]:
    findings: list[Finding] = []
    for key, item in data.items():
        text = "" if item is None else str(item).strip()
        if not text:
            continue
        if any(pattern in key for pattern in APPROVAL_PATTERNS):
            findings.append(
                Finding(
                    "ERROR",
                    "APPROVAL_FIELD_FILLED",
                    key,
                    "审批意见类字段不应由 Skill 代写，应保持空白。",
                )
            )
        if any(word in text for word in PLACEHOLDER_WORDS):
            findings.append(
                Finding(
                    "WARN",
                    "PLACEHOLDER_TEXT",
                    key,
                    "字段中包含占位词；正式 DOCX 中未确认信息应留空。",
                )
            )
    return findings


def check_manual_confirmation(data: dict) -> list[Finding]:
    findings: list[Finding] = []
    for key, item in data.items():
        text = "" if item is None else str(item).strip()
        if not text:
            continue
        joined = key + text
        if any(pattern in joined for pattern in MANUAL_CONFIRM_PATTERNS):
            findings.append(
                Finding(
                    "INFO",
                    "MANUAL_CONFIRM_ONLY",
                    key,
                    "该字段涉及预算/经费/高新/财务口径；脚本不判断，仅提示用户人工确认。",
                )
            )
    return findings


def run_checks(data: dict) -> list[Finding]:
    findings: list[Finding] = []
    findings.extend(check_lengths(data))
    findings.extend(check_repetition(data))
    findings.extend(check_exaggeration(data))
    findings.extend(check_function_list_risk(data))
    findings.extend(check_placeholder_and_approval(data))
    findings.extend(check_manual_confirmation(data))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Check R&D proposal text quality")
    parser.add_argument("--data", required=True, type=Path, help="Proposal JSON data file")
    parser.add_argument("--json", action="store_true", help="Emit findings as JSON")
    args = parser.parse_args()

    data = json.loads(args.data.read_text(encoding="utf-8-sig"))
    findings = run_checks(data)

    if args.json:
        print(json.dumps([finding.__dict__ for finding in findings], ensure_ascii=False, indent=2))
    else:
        if not findings:
            print("No text quality findings.")
        for finding in findings:
            print(f"[{finding.severity}] {finding.code} {finding.field}: {finding.message}")

    return 1 if any(finding.severity == "ERROR" for finding in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
