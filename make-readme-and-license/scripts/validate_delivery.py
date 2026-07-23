#!/usr/bin/env python3
"""Validate a README/LICENSE delivery against the bundled fixed templates."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path


EXPECTED_TEMPLATE_HASHES = {
    "README模板.md": "27373C4615E78D828F37C25E96C43F199754BFF1C491BCF6D659DF01BDF7B436",
    "LICENSE模版.md": "1B9115C00ED3E3743A9018FB72ED7D47F328F2ED25994CA7D821BDB3C241358F",
}

AI_LABELS = re.compile(
    r"AI\s*生成|由\s*AI\s*生成|人工智能生成|ChatGPT|Codex|大模型生成|generated\s+by\s+AI",
    re.I,
)
README_PLACEHOLDER = re.compile(r"【[^】\r\n]{1,240}】|\[作者邮箱号\]")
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
README_REQUIRED_SECTION_TITLES = (
    "版本与项目信息",
    "项目简介",
    "已实现功能",
    "运行环境",
    "运行方法",
    "当前版本说明",
    "版权与使用声明",
    "联系方式",
)
README_FORBIDDEN_INSTRUCTIONS = (
    "例如：多个子项目共用统一前置代码",
    "日期应优先依据源码",
    "普通单项目可以删除本章",
    "没有计时或排名功能时可删除本节",
    "没有机器人或自动控制功能时可删除本节",
    "没有测试文件时可删除本节",
    "不支持命令行编译时删除本节",
    "没有网站版时删除本节",
    "非嵌入式项目删除本节",
    "请根据真实代码填写",
    "数据结构较少时可以缩短本章",
    "没有外部引擎或异步任务时删除本节",
    "没有第三方组件时可缩短本章",
    "正式发布前检查",
)
README_FORBIDDEN_PROMPT_PATTERNS = (
    ("填写要求提示", re.compile(r"填写要求")),
    ("填写要求标记说明条目", re.compile(r"(?m)^>\s*-\s+")),
)
README_FILLER_PATTERNS = (
    re.compile(r"不适用"),
    re.compile(r"未在项目中发现"),
    re.compile(r"项目中未发现"),
    re.compile(r"无可核验历史版本"),
    re.compile(r"无历史版本"),
)
NUMBERED_H2 = re.compile(
    r"^## (?P<major>\d+)\. (?P<title>[^\r\n]+)(?P<eol>\r?\n)?$"
)
NUMBERED_H3 = re.compile(
    r"^### (?P<major>\d+)\.(?P<minor>\d+) "
    r"(?P<title>[^\r\n]+)(?P<eol>\r?\n)?$"
)
NUMBERED_H4 = re.compile(
    r"^#### (?P<local>\d+)\. (?P<title>[^\r\n]+)(?P<eol>\r?\n)?$"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("delivery", help="Completed folder containing README.md and LICENSE.md")
    parser.add_argument("--project-name", required=True)
    parser.add_argument("--english-name", required=True)
    parser.add_argument("--current-version", required=True)
    parser.add_argument("--author", required=True)
    parser.add_argument("--contact", required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument(
        "--generation-date",
        default=date.today().isoformat(),
        help="Local generation date in YYYY-MM-DD form; defaults to today",
    )
    parser.add_argument(
        "--year",
        help="LICENSE copyright year; defaults to the generation-date year",
    )
    parser.add_argument(
        "--templates",
        help="Template asset directory; defaults to <skill-dir>/assets",
    )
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
    """Hide an allowed heading-number change while preserving its title and level."""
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


def template_line_matches(template_line: str, result_line: str) -> bool:
    """Match a retained line after permitted placeholder and heading-number changes."""
    template_line = normalize_heading_number(template_line)
    result_line = normalize_heading_number(result_line)
    matches = list(README_PLACEHOLDER.finditer(template_line))
    if not matches:
        return result_line == template_line
    cursor = 0
    parts = [r"\A"]
    for match in matches:
        parts.append(re.escape(template_line[cursor : match.start()]))
        parts.append(r"[^\r\n]+?")
        cursor = match.end()
    parts.append(re.escape(template_line[cursor:]))
    parts.append(r"\Z")
    return re.fullmatch("".join(parts), result_line) is not None


def readme_matches_template(template: str, result: str) -> bool:
    """Allow deleted lines and renumbered headings while preserving text and order."""
    template_lines = template.splitlines(keepends=True)
    result_lines = result.splitlines(keepends=True)
    template_index = 0
    for result_line in result_lines:
        while template_index < len(template_lines):
            template_line = template_lines[template_index]
            template_index += 1
            if template_line_matches(template_line, result_line):
                break
        else:
            return False
    return True


def heading_numbering_errors(text: str) -> list[str]:
    """Return errors when retained numeric headings are not consecutive by level."""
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
                    f"README.md line {line_number} heading number is {actual_major}; "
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
                    f"README.md line {line_number} has a numbered subsection before "
                    "any numbered main section"
                )
            elif (
                actual_major != current_major
                or actual_minor != expected_minor
            ):
                errors.append(
                    f"README.md line {line_number} subsection number is "
                    f"{actual_major}.{actual_minor}; expected "
                    f"{current_major}.{expected_minor}"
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
                    f"README.md line {line_number} fourth-level heading number is "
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
) -> None:
    if AI_LABELS.search(text):
        errors.append(f"{name} contains a prohibited generation-source label")
    for pattern in LOCAL_PATHS:
        if pattern.search(text):
            errors.append(f"{name} contains a local user-home path")
            break
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            errors.append(f"{name} contains a possible secret or credential")
            break
    found_emails = {value.lower() for value in EMAIL_IN_TEXT.findall(text)}
    unexpected = sorted(value for value in found_emails if value != contact.lower())
    if unexpected:
        errors.append(
            f"{name} contains email address(es) other than the authorized contact: "
            + ", ".join("<redacted>" for _ in unexpected)
        )
    if PHONE_IN_TEXT.search(text):
        errors.append(f"{name} contains a mainland China phone number")
    if "\ufffd" in text:
        errors.append(f"{name} contains Unicode replacement characters")
    if text and not text.endswith("\n"):
        warnings.append(f"{name} does not end with a newline")


def main() -> int:
    args = parse_args()
    delivery = Path(args.delivery).expanduser().resolve()
    skill_dir = Path(__file__).resolve().parent.parent
    templates = (
        Path(args.templates).expanduser().resolve()
        if args.templates
        else skill_dir / "assets"
    )
    errors: list[str] = []
    warnings: list[str] = []
    checks: list[str] = []
    generation_date = args.generation_date.strip()
    generation_date_is_valid = valid_iso_date(generation_date)
    if not generation_date_is_valid:
        errors.append("generation-date must be a real date in YYYY-MM-DD form")
    expected_year = generation_date[:4] if generation_date_is_valid else ""
    args.year = (args.year or expected_year).strip()

    if not delivery.is_dir():
        print(f"ERROR: delivery folder does not exist: {delivery}", file=sys.stderr)
        return 2
    expected_entries = {"README.md", "LICENSE.md"}
    actual_entries = {item.name for item in delivery.iterdir()}
    missing = sorted(expected_entries - actual_entries)
    extras = sorted(actual_entries - expected_entries)
    if missing:
        errors.append("missing required file(s): " + ", ".join(missing))
    if extras:
        errors.append("unexpected entry/entries in delivery folder: " + ", ".join(extras))

    for name, expected_hash in EXPECTED_TEMPLATE_HASHES.items():
        path = templates / name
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

    readme_path = delivery / "README.md"
    license_path = delivery / "LICENSE.md"
    readme = read_utf8(readme_path, errors) if readme_path.exists() else None
    license_text = read_utf8(license_path, errors) if license_path.exists() else None
    readme_template = read_utf8(templates / "README模板.md", errors)
    license_template = read_utf8(templates / "LICENSE模版.md", errors)

    if not EMAIL.fullmatch(args.contact.strip()):
        errors.append("contact must be an email address because the fixed template says 联系邮箱")
    if not GITHUB.fullmatch(args.repository.strip()):
        errors.append("repository must be an HTTPS GitHub repository URL")
    if not re.fullmatch(r"\d{4}", args.year):
        errors.append("year must be four digits")
    elif generation_date_is_valid and args.year != expected_year:
        errors.append("year must match the generation-date year")

    if readme is not None and readme_template is not None:
        placeholders = README_PLACEHOLDER.findall(readme)
        if placeholders:
            errors.append(
                f"README.md contains {len(placeholders)} unresolved permitted placeholder(s)"
            )
        if not readme_matches_template(readme_template, readme):
            errors.append(
                "README.md adds, reorders, or changes fixed template text; deleted template "
                "lines and numeric heading-prefix changes are allowed, but every retained "
                "line may otherwise only replace complete 【...】 and [作者邮箱号] placeholders"
            )
        else:
            checks.append("README retained-line template comparison OK")
        numbering_errors = heading_numbering_errors(readme)
        if numbering_errors:
            errors.extend(numbering_errors)
        else:
            checks.append("README heading numbering is consecutive")
        present_titles = numbered_h2_titles(readme)
        for title in README_REQUIRED_SECTION_TITLES:
            if title not in present_titles:
                errors.append(f"README.md is missing required core section: {title}")
        if "## README 使用检查清单" in readme or re.search(
            r"(?m)^- \[ \] ", readme
        ):
            errors.append("README.md still contains the final template checklist")
        retained_instructions = [
            value for value in README_FORBIDDEN_INSTRUCTIONS if value in readme
        ]
        retained_prompt_labels = [
            label
            for label, pattern in README_FORBIDDEN_PROMPT_PATTERNS
            if pattern.search(readme)
        ]
        if retained_instructions or retained_prompt_labels:
            errors.append(
                "README.md still contains template authoring/deletion instructions: "
                + "；".join(retained_instructions + retained_prompt_labels)
            )
        filler_count = sum(
            len(pattern.findall(readme)) for pattern in README_FILLER_PATTERNS
        )
        if filler_count > 2:
            errors.append(
                "README.md contains excessive 不适用/未发现 filler; delete irrelevant "
                f"template rows or sections instead (found {filler_count})"
            )
        if args.contact not in readme:
            errors.append("README.md does not contain the authorized contact email")
        if args.repository not in readme:
            errors.append("README.md does not contain the GitHub repository URL")
        if "LICENSE.md" not in readme:
            errors.append("README.md does not contain the template LICENSE.md reference")
        version = normalized_version(args.current_version)
        if version and version not in readme:
            errors.append("README.md does not contain the current version")
        if version and f"### v{version}" not in readme:
            errors.append(
                "README.md does not contain the required current-version heading"
            )
        if generation_date_is_valid:
            required_date_rows = (
                f"| 代码写作日期 | {generation_date} |",
                f"| 发布日期 | {generation_date} |",
            )
            for row in required_date_rows:
                if row not in readme:
                    errors.append(
                        "README.md must use the generation date in row: " + row
                    )
            version_history = re.search(
                r"(?ms)^### 版本历史\s*\n(?P<body>.*?)(?=^#{2,3} |\Z)",
                readme,
            )
            if version_history is not None:
                history_body = version_history.group("body")
                if version not in history_body or generation_date not in history_body:
                    errors.append(
                        "README.md retained version-history section must include the "
                        "current version and generation date"
                    )
        scan_shared("README.md", readme, args.contact, errors, warnings)

    if license_text is not None and license_template is not None:
        expected_license = replace_license_fields(license_template, args)
        if license_text != expected_license:
            errors.append(
                "LICENSE.md differs from the fixed template beyond the six permitted "
                "placeholder substitutions"
            )
        else:
            checks.append("LICENSE exact-template comparison OK")
        scan_shared("LICENSE.md", license_text, args.contact, errors, warnings)

    report = {
        "status": "PASS" if not errors else "FAIL",
        "delivery": str(delivery),
        "checks": checks,
        "warnings": warnings,
        "errors": errors,
    }
    if args.json_output:
        output = Path(args.json_output).expanduser().resolve()
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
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
