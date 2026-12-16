#!/usr/bin/env python3
"""Validate one or more README files and exactly one LICENSE file."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path


README_TEMPLATES = {
    "skill": {
        "asset": "README模板-Skill项目.md",
        "secondary": "README_skill.md",
        "sha256": "B61DF781BB554A01D575E27D7D27DFF47685E707958EF928E7A601A46F666B87",
        "required_sections": (
            "版本与项目信息",
            "Skill 简介",
            "安装方法",
            "调用方式",
            "输入要求",
            "输出说明",
            "工作流程与核心规则",
            "已实现能力",
            "当前版本说明",
            "版权与使用声明",
            "联系方式",
        ),
        "date_rows": ("发布日期",),
    },
    "program": {
        "asset": "README模板-程序项目.md",
        "secondary": "README_program.md",
        "sha256": "78412EACFE46AA487924A7E26913FB295CA32451E42CF211FF1B18510CE366C8",
        "required_sections": (
            "版本与项目信息",
            "项目简介",
            "已实现功能",
            "运行环境",
            "运行方法",
            "当前版本说明",
            "版权与使用声明",
            "联系方式",
        ),
        "date_rows": ("代码写作日期", "发布日期"),
    },
    "website": {
        "asset": "README模板-网站项目.md",
        "secondary": "README_website.md",
        "sha256": "E1B163D3A98F650ACA8142FFA02B97BA8D5C3614A52B07A9762F450741EE6273",
        "required_sections": (
            "版本与项目信息",
            "网站简介",
            "核心功能",
            "技术栈与整体架构",
            "快速开始与部署",
            "当前版本说明",
            "版权与使用声明",
            "联系方式",
        ),
        "date_rows": ("发布日期",),
    },
    "education": {
        "asset": "README模板-AI 考试与学习复习资料.md",
        "secondary": "README_education.md",
        "sha256": "C37411A377E10C937AC17B06576D4B3AF2161426945B70A877C3B67BF02304A1",
        "required_sections": (
            "一、项目基本信息", "二、资料简介与制作目的", "三、资料内容及目录结构",
            "四、教材、教学材料及资料来源", "五、AI 生成方式与模型信息",
            "六、人工审核及内容可信度", "七、考试适用性及考点分析声明",
            "八、题目来源及原创性标注", "九、实际考试题目相似及完全一致特别说明",
            "十、题目争议、投诉及证据核验", "十一、学校及教育教学管理责任边界",
            "十二、人工智能生成内容标识", "十三、学术诚信与考试纪律",
            "十四、隐私、信息安全及文件管理", "十五、版本控制与更新记录",
            "十六、反馈、纠错及争议联系", "十七、使用许可与法律声明",
            "十八、法律依据及参考文献", "十九、最终声明",
        ),
        "date_rows": (),
    },
}

LICENSE_TEMPLATES = {
    "custom": {
        "asset": "LICENSE-自定义模版.md",
        "sha256": "1B9115C00ED3E3743A9018FB72ED7D47F328F2ED25994CA7D821BDB3C241358F",
    },
    "mit": {
        "asset": "LICENSE-MIT-中英双语模版.md",
        "sha256": "C21328ED3CF259F9BD584D98591F4620594B8E3A784B5686EBDBCA46A0DA5A15",
    },
    "apache-2.0": {
        "asset": "LICENSE-Apache-2.0-中英双语模版.md",
        "sha256": "879C4FAF611401572F3DE4A37D52A45962F9FC559D8CC42ECD756CA3D754673F",
    },
    "gpl-3.0": {
        "asset": "LICENSE-GPL-3.0-中英双语模版.md",
        "sha256": "D9D6709C35D4F5F9AF3ED4C0BF5BAF3FC35C9188EBBD62279BA3C6EDD169FEC8",
    },
    "education": {
        "asset": "LICENSE-AI考试复习资料生成模版.md",
        "sha256": "5F2881A46D28E4C7A79851DB12B8BE574B249202FC4AC27704E7C583E3AA9C94",
    },
}

README_ALIASES = {
    "skill": "skill",
    "skill-project": "skill",
    "skill项目": "skill",
    "program": "program",
    "code": "program",
    "程序": "program",
    "程序项目": "program",
    "website": "website",
    "web": "website",
    "网站": "website",
    "网站项目": "website",
    "education": "education",
    "study": "education",
    "exam-study": "education",
    "education-materials": "education",
    "考试复习资料": "education",
    "学习资料": "education",
    "教育学习资料": "education",
    "ai考试复习资料": "education",
    "ai考试与学习复习资料": "education",
    "考试与学习复习资料": "education",
    "ai学习复习资料": "education",
}

LICENSE_ALIASES = {
    "custom": "custom",
    "自定义": "custom",
    "mit": "mit",
    "apache": "apache-2.0",
    "apache-2.0": "apache-2.0",
    "apache2": "apache-2.0",
    "gpl": "gpl-3.0",
    "gpl-3.0": "gpl-3.0",
    "gpl3": "gpl-3.0",
    "education": "education",
    "study": "education",
    "exam-study": "education",
    "education-materials": "education",
    "考试复习资料": "education",
    "学习资料": "education",
    "教育学习资料": "education",
    "ai考试复习资料": "education",
    "ai考试复习资料专用": "education",
    "ai学习与考试复习资料使用许可协议": "education",
}

AI_LABELS = re.compile(
    r"AI\s*生成|人工智能生成|大模型生成|"
    r"由\s*(?:AI|人工智能|ChatGPT|Codex|大模型)\s*(?:生成|编写|制作)|"
    r"generated\s+by\s+(?:AI|ChatGPT|Codex)",
    re.I,
)
README_PLACEHOLDER = re.compile(r"【[^】\r\n]{1,300}】|\[作者邮箱号\]")
EDUCATION_PLACEHOLDER = re.compile(
    r"【[^】\r\n]{1,300}】|\[(?!\d+\])([^\]\r\n]{1,300})\](?!\()"
)
EMAIL = re.compile(r"^[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}$", re.I)
GITHUB = re.compile(
    r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:\.git)?/?$",
    re.I,
)
EMAIL_IN_TEXT = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
PHONE_IN_TEXT = re.compile(r"(?<!\d)(?:\+?86[- ]?)?1[3-9]\d{9}(?!\d)")
LOCAL_PATHS = [
    re.compile(r"\b[A-Za-z]:\\(?:Users|Documents and Settings)\\[^\s`\"<>|]+", re.I),
    re.compile(r"(?:/Users|/home)/[^/\s`]+"),
]
SECRET_PATTERNS = [
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|secret|password|passwd)\b"
        r"\s*[:=]\s*[\"']?[^\s\"']{8,}"
    ),
    re.compile(r"https?://[^/\s:@]+:[^@\s/]+@", re.I),
]
README_FORBIDDEN_PROMPT_PATTERNS = (
    ("填写要求或填写说明", re.compile(r"填写要求|填写说明")),
    ("模板提示", re.compile(r"模板提示|模板辅助内容")),
    (
        "填写要求标记说明条目",
        re.compile(r"(?m)^>\s*-\s+(?:\*\*)?(?:必填|条件必填|建议保留|可选|最终 README)"),
    ),
    (
        "删除或保留提示",
        re.compile(
            r"(?m)^.*(?:没有则删除|否则(?:可以|可)?删除|如为首次发布.*删除|"
            r"确认后删除|发布前.*删除|确实没有内容时可删除).*$"
        ),
    ),
    ("日期填写提示", re.compile(r"日期应优先依据源码")),
)
README_FILLER_PATTERNS = (
    re.compile(r"不适用"),
    re.compile(r"未在项目中发现"),
    re.compile(r"项目中未发现"),
    re.compile(r"无可核验历史版本"),
    re.compile(r"无历史版本"),
)
NUMBERED_H2 = re.compile(r"^## (?P<major>\d+)\. (?P<title>[^\r\n]+)(?P<eol>\r?\n)?$")
NUMBERED_H3 = re.compile(
    r"^### (?P<major>\d+)\.(?P<minor>\d+) (?P<title>[^\r\n]+)(?P<eol>\r?\n)?$"
)
NUMBERED_H4 = re.compile(r"^#### (?P<local>\d+)\. (?P<title>[^\r\n]+)(?P<eol>\r?\n)?$")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery", help="Completed folder")
    parser.add_argument("--project-name", default="")
    parser.add_argument("--english-name", default="")
    parser.add_argument("--current-version", default="")
    parser.add_argument("--author", default="")
    parser.add_argument("--contact", default="")
    parser.add_argument("--repository", default="")
    parser.add_argument(
        "--readme-templates",
        default="auto",
        help=(
            "Comma-separated ordered templates: skill, program, website, education. The first is "
            "README.md; later choices use README_<type>.md. auto validates one README."
        ),
    )
    parser.add_argument(
        "--license-template",
        default="custom",
        help="Exactly one of: custom, mit, apache-2.0, gpl-3.0, education",
    )
    parser.add_argument(
        "--generation-date",
        default=date.today().isoformat(),
        help="Local generation date in YYYY-MM-DD form; defaults to today",
    )
    parser.add_argument("--year", help="Copyright year; defaults to generation-date year")
    parser.add_argument("--templates", help="Asset directory; defaults to <skill-dir>/assets")
    parser.add_argument("--json-output", help="Optional machine-readable validation report")
    return parser.parse_args()


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def read_utf8(path: Path, errors: list[str]) -> str | None:
    try:
        data = path.read_bytes()
    except OSError as exc:
        errors.append(f"cannot read {path.name}: {exc}")
        return None
    if b"\x00" in data:
        errors.append(f"{path.name} contains NUL bytes")
        return None
    try:
        return data.decode("utf-8-sig").replace("\r\n", "\n")
    except UnicodeDecodeError as exc:
        errors.append(f"{path.name} is not strict UTF-8: {exc}")
        return None


def normalized_version(value: str) -> str:
    return value.strip().lstrip("vV")


def normalize_readme_key(value: str) -> str | None:
    normalized = re.sub(r"\s+", "", value.strip().lower())
    return README_ALIASES.get(normalized)


def parse_readme_keys(raw: str, errors: list[str]) -> tuple[list[str], bool]:
    value = raw.strip()
    if value.lower() in {"auto", "自动", "自动识别"}:
        return [], True
    items = [item.strip() for item in re.split(r"[,，]", value) if item.strip()]
    if not items:
        errors.append("readme-templates must name at least one template")
        return [], False
    result: list[str] = []
    for item in items:
        key = normalize_readme_key(item)
        if key is None:
            errors.append(f"unknown README template: {item}")
            continue
        if key in result:
            errors.append(f"duplicate README template: {key}")
            continue
        result.append(key)
    return result, False


def normalize_license_key(raw: str, errors: list[str]) -> str:
    normalized = re.sub(r"\s+", "", raw.strip().lower())
    key = LICENSE_ALIASES.get(normalized)
    if key is None:
        errors.append(f"unknown LICENSE template: {raw}")
        return "custom"
    return key


def readme_output_map(keys: list[str]) -> dict[str, str]:
    outputs: dict[str, str] = {}
    for index, key in enumerate(keys):
        outputs["README.md" if index == 0 else README_TEMPLATES[key]["secondary"]] = key
    return outputs


def replace_license_fields(template: str, args: argparse.Namespace) -> str:
    replacements = {
        "[项目名称]": args.project_name,
        "[项目英文名称]": args.english_name,
        "[项目仓库地址]": args.repository,
        "[作者]": args.author,
        "[年份]": args.year,
        "[作者邮箱号]": args.contact,
    }
    result = template
    for placeholder, value in replacements.items():
        result = result.replace(placeholder, value)
    return result


def normalize_heading_number(line: str) -> str:
    match = NUMBERED_H2.fullmatch(line)
    if match:
        return f"## <NUMBER>. {match.group('title')}{match.group('eol') or ''}"
    match = NUMBERED_H3.fullmatch(line)
    if match:
        return f"### <NUMBER> {match.group('title')}{match.group('eol') or ''}"
    match = NUMBERED_H4.fullmatch(line)
    if match:
        return f"#### <NUMBER>. {match.group('title')}{match.group('eol') or ''}"
    return line


def placeholder_pattern_for_readme(key: str) -> re.Pattern[str]:
    return EDUCATION_PLACEHOLDER if key == "education" else README_PLACEHOLDER


def template_line_matches(
    template_line: str,
    result_line: str,
    placeholder_pattern: re.Pattern[str] = README_PLACEHOLDER,
) -> bool:
    template_line = normalize_heading_number(template_line).rstrip("\r\n")
    result_line = normalize_heading_number(result_line).rstrip("\r\n")
    matches = list(placeholder_pattern.finditer(template_line))
    if not matches:
        return result_line == template_line
    cursor = 0
    parts = [r"\A"]
    for match in matches:
        parts.append(re.escape(template_line[cursor : match.start()]))
        parts.append(r"[^\r\n]*?")
        cursor = match.end()
    parts.append(re.escape(template_line[cursor:]))
    parts.append(r"\Z")
    return re.fullmatch("".join(parts), result_line) is not None


def readme_matches_template(
    template: str,
    result: str,
    placeholder_pattern: re.Pattern[str] = README_PLACEHOLDER,
) -> bool:
    template_lines = template.splitlines(keepends=True)
    result_lines = result.splitlines(keepends=True)
    template_index = 0
    for result_line in result_lines:
        while template_index < len(template_lines):
            template_line = template_lines[template_index]
            template_index += 1
            if template_line_matches(template_line, result_line, placeholder_pattern):
                break
        else:
            return False
    return True


def template_matches_with_optional_placeholder_lines(
    template: str, result: str, placeholder_pattern: re.Pattern[str]
) -> bool:
    """Require every fixed template line; only placeholder-bearing lines may be omitted."""
    template_lines = template.splitlines(keepends=True)
    result_lines = result.splitlines(keepends=True)
    result_index = 0
    for template_line in template_lines:
        if result_index < len(result_lines) and template_line_matches(
            template_line, result_lines[result_index], placeholder_pattern
        ):
            result_index += 1
            continue
        if placeholder_pattern.search(template_line):
            continue
        return False
    return result_index == len(result_lines)


def infer_main_readme_template(
    readme: str | None, templates: dict[str, str | None], errors: list[str]
) -> list[str]:
    if readme is None:
        errors.append("auto README validation requires a primary README.md")
        return []
    matches = [
        key
        for key, template in templates.items()
        if template is not None
        and readme_matches_template(template, readme, placeholder_pattern_for_readme(key))
    ]
    if len(matches) != 1:
        errors.append(
            "auto README validation could not identify exactly one template; pass "
            "--readme-templates with the resolved template key"
        )
        return []
    return matches


def heading_numbering_errors(text: str, filename: str) -> list[str]:
    errors: list[str] = []
    expected_major = 1
    current_major: int | None = None
    expected_minor = 1
    expected_local = 1
    for line_number, line in enumerate(text.splitlines(), start=1):
        match = NUMBERED_H2.fullmatch(line)
        if match:
            actual_major = int(match.group("major"))
            if actual_major != expected_major:
                errors.append(
                    f"{filename} line {line_number} heading number is {actual_major}; "
                    f"expected {expected_major}"
                )
            current_major = expected_major
            expected_major += 1
            expected_minor = 1
            expected_local = 1
            continue
        match = NUMBERED_H3.fullmatch(line)
        if match:
            actual_major = int(match.group("major"))
            actual_minor = int(match.group("minor"))
            if current_major is None:
                errors.append(
                    f"{filename} line {line_number} has a numbered subsection before "
                    "any numbered main section"
                )
            elif actual_major != current_major or actual_minor != expected_minor:
                errors.append(
                    f"{filename} line {line_number} subsection number is "
                    f"{actual_major}.{actual_minor}; expected {current_major}.{expected_minor}"
                )
            expected_minor += 1
            expected_local = 1
            continue
        if line.startswith("### "):
            expected_local = 1
            continue
        match = NUMBERED_H4.fullmatch(line)
        if match:
            actual_local = int(match.group("local"))
            if actual_local != expected_local:
                errors.append(
                    f"{filename} line {line_number} fourth-level heading number is "
                    f"{actual_local}; expected {expected_local}"
                )
            expected_local += 1
    return errors


def numbered_h2_titles(text: str) -> set[str]:
    titles: set[str] = set()
    for line in text.splitlines():
        match = NUMBERED_H2.fullmatch(line)
        if match:
            titles.add(match.group("title"))
    return titles


def chinese_numeral_value(value: str) -> int | None:
    simple = {"一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
    if value == "十":
        return 10
    if value.startswith("十") and len(value) == 2:
        return 10 + simple.get(value[1], 0)
    if value.endswith("十") and len(value) == 2:
        return simple.get(value[0], 0) * 10
    if "十" in value and len(value) == 3:
        return simple.get(value[0], 0) * 10 + simple.get(value[2], 0)
    return simple.get(value)


def education_heading_errors(text: str, filename: str) -> list[str]:
    errors: list[str] = []
    current_major: int | None = None
    expected_major = 1
    expected_minor = 1
    for line_number, line in enumerate(text.splitlines(), start=1):
        major_match = re.match(r"^## ([一二三四五六七八九十]+)、", line)
        if major_match:
            actual = chinese_numeral_value(major_match.group(1))
            if actual != expected_major:
                errors.append(
                    f"{filename} line {line_number} chapter number is {major_match.group(1)}; "
                    f"expected {expected_major}"
                )
            current_major = expected_major
            expected_major += 1
            expected_minor = 1
            continue
        minor_match = re.match(r"^### (\d+)\.(\d+)\s+", line)
        if minor_match:
            major, minor = int(minor_match.group(1)), int(minor_match.group(2))
            if current_major is None or major != current_major or minor != expected_minor:
                errors.append(
                    f"{filename} line {line_number} subsection number is {major}.{minor}; "
                    f"expected {current_major}.{expected_minor}"
                )
            expected_minor += 1
    if expected_major == 1:
        errors.append(f"{filename} contains no numbered education chapters")
    return errors


def valid_iso_date(value: str) -> bool:
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) is None:
        return False
    try:
        return date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def scan_shared(
    name: str,
    text: str,
    contact: str,
    errors: list[str],
    warnings: list[str],
    allowed_template_emails: set[str] | None = None,
    allow_ai_disclosure: bool = False,
) -> None:
    if not allow_ai_disclosure and AI_LABELS.search(text):
        errors.append(f"{name} contains a prohibited generation-source label")
    for pattern in LOCAL_PATHS:
        if pattern.search(text):
            errors.append(f"{name} contains a local user-home path")
            break
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(f"{name} contains a possible secret or credential")
            break
    allowed = {contact.lower()} | (allowed_template_emails or set())
    found_emails = {value.lower() for value in EMAIL_IN_TEXT.findall(text)}
    unexpected = sorted(value for value in found_emails if value not in allowed)
    if unexpected:
        errors.append(
            f"{name} contains email address(es) other than authorized/template text: "
            + ", ".join("<redacted>" for _ in unexpected)
        )
    if PHONE_IN_TEXT.search(text):
        errors.append(f"{name} contains a mainland China phone number")
    if "\ufffd" in text:
        errors.append(f"{name} contains Unicode replacement characters")
    if text and not text.endswith("\n"):
        warnings.append(f"{name} does not end with a newline")


def validate_readme(
    filename: str,
    key: str,
    text: str,
    template: str,
    args: argparse.Namespace,
    generation_date_is_valid: bool,
    errors: list[str],
    warnings: list[str],
    checks: list[str],
) -> None:
    placeholder_pattern = placeholder_pattern_for_readme(key)
    placeholders = placeholder_pattern.findall(text)
    if placeholders:
        errors.append(f"{filename} contains {len(placeholders)} unresolved placeholder(s)")
    if not readme_matches_template(template, text, placeholder_pattern):
        errors.append(
            f"{filename} does not preserve the selected {key} README template; only "
            "whole-placeholder replacement, evidence-based line/section deletion, and "
            "numeric heading-prefix renumbering are allowed"
        )
    else:
        checks.append(f"retained-line template comparison OK: {filename} ({key})")
    if key == "education":
        numbering_errors = education_heading_errors(text, filename)
        if numbering_errors:
            errors.extend(numbering_errors)
        else:
            checks.append(f"education chapter numbering consecutive: {filename}")
        for title in README_TEMPLATES[key]["required_sections"]:
            if f"## {title}" not in text:
                errors.append(f"{filename} is missing required core section: {title}")
    else:
        numbering_errors = heading_numbering_errors(text, filename)
        if numbering_errors:
            errors.extend(numbering_errors)
        else:
            checks.append(f"heading numbering consecutive: {filename}")
        present_titles = numbered_h2_titles(text)
        for title in README_TEMPLATES[key]["required_sections"]:
            if title not in present_titles:
                errors.append(f"{filename} is missing required core section: {title}")
    if "## README 使用检查清单" in text or re.search(r"(?m)^- \[ \] ", text):
        errors.append(f"{filename} still contains the final template checklist")
    retained_labels = [
        label for label, pattern in README_FORBIDDEN_PROMPT_PATTERNS if pattern.search(text)
    ]
    if retained_labels:
        errors.append(
            f"{filename} still contains template authoring prompts: "
            + "；".join(retained_labels)
        )
    if key != "education":
        filler_count = sum(len(pattern.findall(text)) for pattern in README_FILLER_PATTERNS)
        if filler_count > 2:
            errors.append(
                f"{filename} contains excessive 不适用/未发现 filler ({filler_count}); "
                "delete irrelevant template rows or sections"
            )
    if args.contact and args.contact not in text:
        errors.append(f"{filename} does not contain the authorized contact email")
    if args.repository and args.repository not in text:
        errors.append(f"{filename} does not contain the GitHub repository URL")
    if key == "education":
        if "LICENSE" not in text:
            errors.append(f"{filename} does not contain the template LICENSE reference")
    elif "LICENSE.md" not in text:
        errors.append(f"{filename} does not contain the template LICENSE.md reference")
    version = normalized_version(args.current_version)
    if version and version not in text:
        errors.append(f"{filename} does not contain the current version")
    if key != "education" and version and f"### v{version}" not in text:
        errors.append(f"{filename} does not contain the required current-version heading")
    if generation_date_is_valid and key != "education":
        for label in README_TEMPLATES[key]["date_rows"]:
            row = f"| {label} | {args.generation_date} |"
            if row not in text:
                errors.append(f"{filename} must use the generation date in row: {row}")
        version_history = re.search(
            r"(?ms)^### 版本历史\s*\n(?P<body>.*?)(?=^#{2,3} |\Z)", text
        )
        if version_history is not None:
            history_body = version_history.group("body")
            if version not in history_body or args.generation_date not in history_body:
                errors.append(
                    f"{filename} retained version history must include the current "
                    "version and generation date"
                )
    scan_shared(
        filename, text, args.contact, errors, warnings,
        allow_ai_disclosure=(key == "education"),
    )


def main() -> int:
    args = parse_args()
    delivery = Path(args.delivery).expanduser().resolve()
    skill_dir = Path(__file__).resolve().parent.parent
    templates_dir = (
        Path(args.templates).expanduser().resolve() if args.templates else skill_dir / "assets"
    )
    errors: list[str] = []
    warnings: list[str] = []
    checks: list[str] = []
    readme_keys, auto_readme = parse_readme_keys(args.readme_templates, errors)
    license_key = normalize_license_key(args.license_template, errors)
    standard_license = license_key != "education"
    if standard_license:
        required_values = {
            "project-name": args.project_name,
            "english-name": args.english_name,
            "current-version": args.current_version,
            "author": args.author,
            "contact": args.contact,
            "repository": args.repository,
        }
        for label, value in required_values.items():
            if not value.strip():
                errors.append(f"--{label} is required for the selected standard LICENSE template")
    generation_date = args.generation_date.strip()
    args.generation_date = generation_date
    generation_date_is_valid = valid_iso_date(generation_date)
    if not generation_date_is_valid:
        errors.append("generation-date must be a real date in YYYY-MM-DD form")
    expected_year = generation_date[:4] if generation_date_is_valid else ""
    args.year = (args.year or expected_year).strip()

    if not delivery.is_dir():
        print(f"ERROR: delivery folder does not exist: {delivery}", file=sys.stderr)
        return 2

    all_assets: dict[str, str] = {}
    all_assets.update(
        {spec["asset"]: spec["sha256"] for spec in README_TEMPLATES.values()}
    )
    all_assets.update(
        {spec["asset"]: spec["sha256"] for spec in LICENSE_TEMPLATES.values()}
    )
    for name, expected_hash in all_assets.items():
        path = templates_dir / name
        if not path.is_file():
            errors.append(f"missing template asset: {name}")
            continue
        actual_hash = sha256(path)
        if actual_hash != expected_hash:
            errors.append(
                f"template hash mismatch for {name}: expected {expected_hash}, got {actual_hash}"
            )
        else:
            checks.append(f"template hash OK: {name}")

    readme_templates = {
        key: read_utf8(templates_dir / spec["asset"], errors)
        for key, spec in README_TEMPLATES.items()
        if (templates_dir / spec["asset"]).is_file()
    }
    main_readme_path = delivery / "README.md"
    main_readme = read_utf8(main_readme_path, errors) if main_readme_path.is_file() else None
    if auto_readme:
        readme_keys = infer_main_readme_template(main_readme, readme_templates, errors)
    output_map = readme_output_map(readme_keys)

    expected_entries = set(output_map) | {"LICENSE.md"}
    actual_entries = {item.name for item in delivery.iterdir()}
    missing = sorted(expected_entries - actual_entries)
    extras = sorted(actual_entries - expected_entries)
    if missing:
        errors.append("missing required file(s): " + ", ".join(missing))
    if extras:
        errors.append("unexpected entry/entries in delivery folder: " + ", ".join(extras))
    license_like = sorted(
        name for name in actual_entries if name.lower().startswith("license") and name != "LICENSE.md"
    )
    if license_like:
        errors.append(
            "a project may contain exactly one license file named LICENSE.md; remove: "
            + ", ".join(license_like)
        )

    if standard_license:
        if not EMAIL.fullmatch(args.contact.strip()):
            errors.append("contact must be an email address because the selected LICENSE template says 联系邮箱")
        if not GITHUB.fullmatch(args.repository.strip()):
            errors.append("repository must be an HTTPS GitHub repository URL")
        if not re.fullmatch(r"\d{4}", args.year):
            errors.append("year must be four digits")
        elif generation_date_is_valid and args.year != expected_year:
            errors.append("year must match the generation-date year")

    for filename, key in output_map.items():
        path = delivery / filename
        if not path.is_file():
            continue
        text = main_readme if filename == "README.md" else read_utf8(path, errors)
        template = readme_templates.get(key)
        if text is not None and template is not None:
            validate_readme(
                filename,
                key,
                text,
                template,
                args,
                generation_date_is_valid,
                errors,
                warnings,
                checks,
            )

    license_path = delivery / "LICENSE.md"
    license_text = read_utf8(license_path, errors) if license_path.is_file() else None
    license_spec = LICENSE_TEMPLATES[license_key]
    license_template_path = templates_dir / license_spec["asset"]
    license_template = (
        read_utf8(license_template_path, errors) if license_template_path.is_file() else None
    )
    if license_text is not None and license_template is not None:
        if license_key == "education":
            if EDUCATION_PLACEHOLDER.search(license_text):
                errors.append("LICENSE.md contains unresolved education-template placeholders")
            if not template_matches_with_optional_placeholder_lines(
                license_template, license_text, EDUCATION_PLACEHOLDER
            ):
                errors.append(
                    "LICENSE.md does not preserve the education LICENSE template; "
                    "only placeholder substitution and omission of placeholder-bearing "
                    "optional lines/rows are allowed"
                )
            else:
                checks.append("education LICENSE fixed-text comparison OK")
        else:
            expected_license = replace_license_fields(license_template, args)
            if license_text != expected_license:
                errors.append(
                    f"LICENSE.md differs from the selected {license_key} template beyond "
                    "the six permitted metadata substitutions"
                )
            else:
                checks.append(f"LICENSE exact-template comparison OK: {license_key}")
        template_emails = {
            value.lower() for value in EMAIL_IN_TEXT.findall(license_template)
        }
        scan_shared(
            "LICENSE.md",
            license_text,
            args.contact,
            errors,
            warnings,
            template_emails,
            allow_ai_disclosure=(license_key == "education"),
        )

    report = {
        "status": "PASS" if not errors else "FAIL",
        "delivery": str(delivery),
        "readme_templates": readme_keys,
        "readme_outputs": output_map,
        "license_template": license_key,
        "checks": checks,
        "warnings": warnings,
        "errors": errors,
    }
    if args.json_output:
        output = Path(args.json_output).expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
    for item in checks:
        print(f"OK: {item}")
    for item in warnings:
        print(f"WARNING: {item}")
    for item in errors:
        print(f"ERROR: {item}")
    print(f"Validation: {report['status']}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
