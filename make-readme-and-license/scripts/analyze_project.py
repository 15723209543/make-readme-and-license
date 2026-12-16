#!/usr/bin/env python3
"""Build a privacy-conscious evidence index for a project directory or ZIP."""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from dataclasses import dataclass
from pathlib import Path, PurePosixPath


SKIP_PARTS = {
    ".git",
    ".hg",
    ".svn",
    ".vs",
    ".idea",
    ".vscode",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "node_modules",
    "bower_components",
    "vendor",
    "dist",
    "build",
    "out",
    "target",
    "debug",
    "release",
    "x64",
    "x86",
    "coverage",
    ".venv",
    "venv",
    "env",
}

TEXT_EXTENSIONS = {
    ".c",
    ".cc",
    ".cpp",
    ".cxx",
    ".h",
    ".hh",
    ".hpp",
    ".hxx",
    ".cs",
    ".java",
    ".kt",
    ".kts",
    ".go",
    ".rs",
    ".py",
    ".pyw",
    ".js",
    ".jsx",
    ".ts",
    ".tsx",
    ".vue",
    ".svelte",
    ".html",
    ".htm",
    ".css",
    ".scss",
    ".less",
    ".php",
    ".rb",
    ".swift",
    ".m",
    ".mm",
    ".sh",
    ".ps1",
    ".bat",
    ".cmd",
    ".sql",
    ".md",
    ".txt",
    ".rst",
    ".adoc",
    ".json",
    ".jsonc",
    ".xml",
    ".yaml",
    ".yml",
    ".toml",
    ".ini",
    ".cfg",
    ".conf",
    ".properties",
    ".gradle",
    ".cmake",
    ".sln",
    ".vcxproj",
    ".csproj",
    ".fsproj",
    ".props",
    ".targets",
    ".dev",
    ".ino",
    ".uvproj",
    ".uvprojx",
    ".gitignore",
    ".gitattributes",
}

LANGUAGE_EXTENSIONS = {
    "C": {".c"},
    "C++": {".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".hxx"},
    "C#": {".cs"},
    "Java": {".java"},
    "Kotlin": {".kt", ".kts"},
    "Go": {".go"},
    "Rust": {".rs"},
    "Python": {".py", ".pyw"},
    "JavaScript": {".js", ".jsx"},
    "TypeScript": {".ts", ".tsx"},
    "Vue": {".vue"},
    "Svelte": {".svelte"},
    "HTML": {".html", ".htm"},
    "CSS": {".css", ".scss", ".less"},
    "PHP": {".php"},
    "Ruby": {".rb"},
    "Swift/Objective-C": {".swift", ".m", ".mm"},
    "Shell": {".sh", ".ps1", ".bat", ".cmd"},
    "SQL": {".sql"},
}

MANIFEST_NAMES = {
    "package.json",
    "pyproject.toml",
    "requirements.txt",
    "pipfile",
    "poetry.lock",
    "cargo.toml",
    "go.mod",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "settings.gradle",
    "settings.gradle.kts",
    "cmakelists.txt",
    "makefile",
    "dockerfile",
    "docker-compose.yml",
    "docker-compose.yaml",
    "composer.json",
    "gemfile",
}

DOC_NAMES = {
    "readme",
    "license",
    "licence",
    "copying",
    "changelog",
    "changes",
    "history",
    "releases",
    "contributing",
}

ENTRY_NAMES = {
    "main.c",
    "main.cc",
    "main.cpp",
    "main.cxx",
    "main.py",
    "app.py",
    "server.py",
    "manage.py",
    "index.js",
    "index.ts",
    "app.js",
    "app.ts",
    "program.cs",
    "main.java",
    "main.go",
    "main.rs",
    "index.html",
}

SENSITIVE_PATTERNS = [
    ("email", re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)),
    ("mainland_phone", re.compile(r"(?<!\d)(?:\+?86[- ]?)?1[3-9]\d{9}(?!\d)")),
    (
        "windows_user_path",
        re.compile(r"\b[A-Za-z]:\\(?:Users|Documents and Settings)\\[^\\\s]+", re.I),
    ),
    ("unix_home_path", re.compile(r"(?:/Users|/home)/[^/\s]+")),
    (
        "private_key",
        re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    ),
    (
        "credential_assignment",
        re.compile(
            r"(?i)\b(?:api[_-]?key|access[_-]?token|secret|password|passwd)\b"
            r"\s*[:=]\s*[\"']?[^\s\"']{8,}"
        ),
    ),
    (
        "credential_url",
        re.compile(r"https?://[^/\s:@]+:[^@\s/]+@", re.I),
    ),
]

VERSION_PATTERN = re.compile(
    r"(?i)(?<![A-Za-z0-9])v?(\d+\.\d+(?:\.\d+)?(?:[-+][0-9A-Za-z.-]+)?)"
)

WEB_CONFIG_NAMES = {
    "angular.json",
    "astro.config.js",
    "astro.config.mjs",
    "next.config.js",
    "next.config.mjs",
    "next.config.ts",
    "nuxt.config.js",
    "nuxt.config.ts",
    "svelte.config.js",
    "vercel.json",
    "vite.config.js",
    "vite.config.ts",
    "vue.config.js",
}
WEB_EXTENSIONS = {".html", ".htm", ".css", ".scss", ".less", ".jsx", ".tsx", ".vue", ".svelte"}

EDUCATION_DOCUMENT_EXTENSIONS = {
    ".pdf", ".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx",
    ".odt", ".ods", ".odp", ".rtf", ".md", ".txt", ".csv",
}
EDUCATION_CODE_EXTENSIONS = set().union(*LANGUAGE_EXTENSIONS.values())
EDUCATION_STRONG_TOKENS = (
    "考试复习", "学习资料", "课程资料", "课程笔记", "课程学习", "课程复习",
    "模拟试卷", "模拟题", "题库", "知识点", "错题", "答案解析",
    "历年试题", "教学大纲", "课程课件",
    "期末复习", "期中复习", "复习计划", "课程总结", "教材", "习题",
    "试卷", "试题", "讲义", "课件", "考点", "学习笔记",
    "exam-prep", "exam-preparation", "exam-material", "exam-notes",
    "mock-exam", "question-bank", "study-material", "study-guide",
    "study-notes", "revision", "textbook", "lecture-notes",
    "course-materials", "course-notes",
    "syllabus", "practice-questions",
)
EDUCATION_CONTEXT_TOKENS = (
    "考试", "复习", "学习", "课程", "教材", "题目", "试题", "试卷",
    "知识点", "答案", "解析", "考点", "exam", "study", "course",
    "textbook", "revision", "practice", "lecture",
)


@dataclass
class ProjectFile:
    path: str
    size: int
    mtime: str | None
    data: bytes | None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", help="Project directory or ZIP file")
    parser.add_argument("--output", required=True, help="Evidence JSON output path")
    parser.add_argument("--max-files", type=int, default=6000)
    parser.add_argument("--max-text-bytes", type=int, default=1_500_000)
    return parser.parse_args()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def is_skipped(path: PurePosixPath) -> bool:
    return any(part.lower() in SKIP_PARTS for part in path.parts[:-1])


def safe_zip_member(name: str) -> bool:
    normalized = name.replace("\\", "/")
    pure = PurePosixPath(normalized)
    return (
        bool(normalized)
        and not normalized.startswith("/")
        and not re.match(r"^[A-Za-z]:", normalized)
        and ".." not in pure.parts
    )


def format_zip_time(info: zipfile.ZipInfo) -> str | None:
    try:
        value = dt.datetime(*info.date_time, tzinfo=dt.timezone.utc)
        return value.isoformat()
    except (TypeError, ValueError):
        return None


def looks_textual(path: PurePosixPath) -> bool:
    name = path.name.lower()
    suffix = Path(name).suffix.lower()
    return (
        suffix in TEXT_EXTENSIONS
        or name in MANIFEST_NAMES
        or name.startswith(("readme", "license", "licence", "changelog"))
    )


def iter_directory(
    root: Path, max_files: int, max_text_bytes: int
) -> tuple[list[ProjectFile], int]:
    files: list[ProjectFile] = []
    skipped = 0
    for current, dirs, names in os.walk(root):
        current_path = Path(current)
        dirs[:] = sorted(
            d for d in dirs if d.lower() not in SKIP_PARTS and not d.startswith(".git")
        )
        for name in sorted(names):
            path = current_path / name
            relative = PurePosixPath(path.relative_to(root).as_posix())
            if is_skipped(relative) or path.is_symlink():
                skipped += 1
                continue
            if len(files) >= max_files:
                skipped += 1
                continue
            try:
                stat = path.stat()
                data = (
                    path.read_bytes()
                    if stat.st_size <= max_text_bytes and looks_textual(relative)
                    else None
                )
                files.append(
                    ProjectFile(
                        relative.as_posix(),
                        stat.st_size,
                        dt.datetime.fromtimestamp(
                            stat.st_mtime, tz=dt.timezone.utc
                        ).isoformat(),
                        data,
                    )
                )
            except OSError:
                skipped += 1
    return files, skipped


def iter_zip(
    archive: Path, max_files: int, max_text_bytes: int
) -> tuple[list[ProjectFile], int, list[str]]:
    files: list[ProjectFile] = []
    skipped = 0
    unsafe: list[str] = []
    with zipfile.ZipFile(archive) as handle:
        for info in sorted(handle.infolist(), key=lambda item: item.filename):
            if info.is_dir():
                continue
            if not safe_zip_member(info.filename):
                unsafe.append(info.filename)
                skipped += 1
                continue
            relative = PurePosixPath(info.filename.replace("\\", "/"))
            if is_skipped(relative) or len(files) >= max_files:
                skipped += 1
                continue
            data = None
            if info.file_size <= max_text_bytes and looks_textual(relative):
                try:
                    data = handle.read(info)
                except (OSError, RuntimeError, zipfile.BadZipFile):
                    skipped += 1
                    continue
            files.append(
                ProjectFile(
                    relative.as_posix(),
                    info.file_size,
                    format_zip_time(info),
                    data,
                )
            )
    return files, skipped, unsafe


def decode_text(data: bytes | None) -> str | None:
    if data is None or b"\x00" in data[:8192]:
        return None
    for encoding in ("utf-8-sig", "gb18030", "utf-16", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return None


def classify_file(path: str) -> set[str]:
    pure = PurePosixPath(path)
    lower_name = pure.name.lower()
    stem = Path(lower_name).stem
    suffix = Path(lower_name).suffix.lower()
    categories: set[str] = set()
    if lower_name in MANIFEST_NAMES or suffix in {
        ".sln",
        ".vcxproj",
        ".csproj",
        ".fsproj",
        ".dev",
        ".uvproj",
        ".uvprojx",
    }:
        categories.add("build_or_manifest")
    if lower_name in ENTRY_NAMES:
        categories.add("entrypoint_candidate")
    if stem in DOC_NAMES or any(lower_name.startswith(f"{name}.") for name in DOC_NAMES):
        categories.add("documentation")
    if "test" in lower_name or any(part.lower() in {"test", "tests"} for part in pure.parts):
        categories.add("test")
    if lower_name.startswith(".env") or "config" in lower_name or "settings" in lower_name:
        categories.add("configuration")
    if "license" in lower_name or "licence" in lower_name or lower_name == "copying":
        categories.add("license")
    if suffix in EDUCATION_DOCUMENT_EXTENSIONS and any(
        token in pure.as_posix().lower() for token in EDUCATION_STRONG_TOKENS
    ):
        categories.add("education_material")
    return categories


def line_number(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def scan_sensitive(path: str, text: str) -> list[dict[str, object]]:
    findings: list[dict[str, object]] = []
    for kind, pattern in SENSITIVE_PATTERNS:
        for match in pattern.finditer(text):
            findings.append(
                {
                    "path": path,
                    "line": line_number(text, match.start()),
                    "kind": kind,
                    "value": "<redacted>",
                }
            )
            if len(findings) >= 30:
                return findings
    return findings


def collect_versions(path: str, text: str) -> list[dict[str, object]]:
    if not (
        any(token in path.lower() for token in ("readme", "change", "history", "release"))
        or Path(path).name.lower() in MANIFEST_NAMES
    ):
        return []
    evidence: list[dict[str, object]] = []
    for match in VERSION_PATTERN.finditer(text):
        evidence.append(
            {
                "version": match.group(0),
                "path": path,
                "line": line_number(text, match.start()),
            }
        )
        if len(evidence) >= 20:
            break
    return evidence


def language_counts(extension_counts: collections.Counter[str]) -> dict[str, int]:
    result: dict[str, int] = {}
    for language, extensions in LANGUAGE_EXTENSIONS.items():
        count = sum(extension_counts.get(extension, 0) for extension in extensions)
        if count:
            result[language] = count
    return dict(sorted(result.items(), key=lambda item: (-item[1], item[0])))


def recommend_readme_template(
    files: list[ProjectFile],
    extension_counts: collections.Counter[str],
    root_name: str = "",
) -> dict[str, object]:
    """Recommend one README template from the repository's primary deliverable."""
    paths = [PurePosixPath(item.path) for item in files]
    lower_paths = [path.as_posix().lower() for path in paths]
    names = [path.name.lower() for path in paths]

    skill_hits = sorted(
        path.as_posix()
        for path in paths
        if path.name.lower() == "skill.md"
        or path.as_posix().lower().endswith("/agents/openai.yaml")
    )
    if any(path.name.lower() == "skill.md" for path in paths):
        return {
            "template": "skill",
            "confidence": "high",
            "reason_codes": ["skill_md_present", *skill_hits[:5]],
        }

    # Education materials are selected only when they appear to be the primary
    # deliverable, not merely because a software project mentions courses or exams.
    education_name_hits = sorted(
        path.as_posix()
        for path in paths
        if any(token in path.as_posix().lower() for token in EDUCATION_STRONG_TOKENS)
    )
    root_name_lower = root_name.lower()
    root_education_signal = any(token in root_name_lower for token in EDUCATION_STRONG_TOKENS)
    document_count = sum(
        count for extension, count in extension_counts.items()
        if extension in EDUCATION_DOCUMENT_EXTENSIONS
    )
    code_count = sum(
        count for extension, count in extension_counts.items()
        if extension in EDUCATION_CODE_EXTENSIONS
    )
    web_file_count_for_education = sum(
        extension_counts.get(extension, 0) for extension in WEB_EXTENSIONS
    )
    education_content_hits: list[str] = []
    for item in files:
        if item.data is None:
            continue
        text = decode_text(item.data) or ""
        lower_text = text.lower()
        token_hits = sum(1 for token in EDUCATION_CONTEXT_TOKENS if token in lower_text)
        if token_hits >= 3:
            education_content_hits.append(item.path)
    education_dominates = document_count > max(code_count, web_file_count_for_education)
    education_primary = document_count >= 1 and (
        (root_education_signal and education_dominates)
        or (root_education_signal and document_count == 1 and code_count == 0 and web_file_count_for_education == 0)
        or (len(education_name_hits) >= 2 and education_dominates)
        or (len(education_content_hits) >= 2 and education_dominates)
    )
    if education_primary:
        confidence = "high" if root_education_signal or len(education_name_hits) >= 3 else "medium"
        return {
            "template": "education",
            "confidence": confidence,
            "reason_codes": [
                f"education_document_count={document_count}",
                f"code_file_count={code_count}",
                f"root_education_signal={str(root_education_signal).lower()}",
                *education_name_hits[:8],
                *(f"content_signal:{item}" for item in education_content_hits[:5]),
            ],
        }

    web_hits: list[str] = []
    for path, lower in zip(paths, lower_paths):
        if path.name.lower() in WEB_CONFIG_NAMES:
            web_hits.append(path.as_posix())
        elif path.name.lower() == "index.html":
            web_hits.append(path.as_posix())
        elif any(part in {"pages", "public", "routes", "views"} for part in lower.split("/")):
            web_hits.append(path.as_posix())
    web_file_count = sum(extension_counts.get(extension, 0) for extension in WEB_EXTENSIONS)
    has_web_config = any(name in WEB_CONFIG_NAMES for name in names)
    has_html_entry = any(name == "index.html" for name in names)
    if has_web_config or has_html_entry or web_file_count >= 3:
        return {
            "template": "website",
            "confidence": "high" if has_web_config or has_html_entry else "medium",
            "reason_codes": [
                f"web_file_count={web_file_count}",
                *sorted(set(web_hits))[:8],
            ],
        }

    entry_hits = sorted(
        path.as_posix() for path in paths if path.name.lower() in ENTRY_NAMES
    )
    manifest_hits = sorted(
        path.as_posix() for path in paths if path.name.lower() in MANIFEST_NAMES
    )
    return {
        "template": "program",
        "confidence": "high" if entry_hits or manifest_hits else "medium",
        "reason_codes": [
            "program_is_conservative_fallback",
            *entry_hits[:5],
            *manifest_hits[:5],
        ],
    }


def run_git(root: Path, args: list[str]) -> str | None:
    try:
        completed = subprocess.run(
            ["git", "-C", str(root), *args],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        return completed.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None


def sanitize_remote(value: str | None) -> str | None:
    if not value:
        return None
    return re.sub(r"(https?://)[^/@\s]+@", r"\1<redacted>@", value)


def git_evidence(root: Path) -> dict[str, object] | None:
    if not (root / ".git").exists():
        return None
    tags_raw = run_git(
        root,
        [
            "tag",
            "--sort=-creatordate",
            "--format=%(refname:short)%09%(creatordate:short)%09%(subject)",
        ],
    )
    log_raw = run_git(
        root,
        [
            "log",
            "-n",
            "30",
            "--date=short",
            "--pretty=format:%h%09%ad%09%s",
        ],
    )
    remote = sanitize_remote(run_git(root, ["remote", "get-url", "origin"]))
    return {
        "origin": remote,
        "tags": tags_raw.splitlines()[:50] if tags_raw else [],
        "recent_commits": log_raw.splitlines() if log_raw else [],
    }


def main() -> int:
    args = parse_args()
    project = Path(args.project).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    if not project.exists():
        print(f"ERROR: project does not exist: {project}", file=sys.stderr)
        return 2

    unsafe_members: list[str] = []
    if project.is_dir():
        files, skipped = iter_directory(project, args.max_files, args.max_text_bytes)
        source_kind = "directory"
        input_hash = None
        git = git_evidence(project)
        root_name = project.name
    elif project.is_file() and zipfile.is_zipfile(project):
        files, skipped, unsafe_members = iter_zip(
            project, args.max_files, args.max_text_bytes
        )
        source_kind = "zip"
        input_hash = sha256_file(project)
        git = None
        root_name = project.stem
    else:
        print("ERROR: project must be a directory or readable ZIP", file=sys.stderr)
        return 2

    extensions: collections.Counter[str] = collections.Counter()
    categories: dict[str, list[str]] = collections.defaultdict(list)
    sensitive: list[dict[str, object]] = []
    versions: list[dict[str, object]] = []
    top_level: set[str] = set()
    decoded_files = 0

    for item in files:
        pure = PurePosixPath(item.path)
        if pure.parts:
            top_level.add(pure.parts[0])
        suffix = Path(pure.name).suffix.lower() or "<no-extension>"
        extensions[suffix] += 1
        for category in classify_file(item.path):
            if len(categories[category]) < 200:
                categories[category].append(item.path)
        text = decode_text(item.data)
        if text is None:
            continue
        decoded_files += 1
        if len(sensitive) < 500:
            sensitive.extend(scan_sensitive(item.path, text))
            sensitive = sensitive[:500]
        if len(versions) < 300:
            versions.extend(collect_versions(item.path, text))
            versions = versions[:300]

    report = {
        "schema_version": 2,
        "generated_at": dt.datetime.now(tz=dt.timezone.utc).isoformat(),
        "source": {
            "kind": source_kind,
            "name": project.name,
            "root_name": root_name,
            "sha256": input_hash,
        },
        "limits": {
            "max_files": args.max_files,
            "max_text_bytes_per_file": args.max_text_bytes,
        },
        "counts": {
            "indexed_files": len(files),
            "decoded_text_files": decoded_files,
            "skipped_files": skipped,
        },
        "top_level_entries": sorted(top_level),
        "extension_counts": dict(
            sorted(extensions.items(), key=lambda item: (-item[1], item[0]))
        ),
        "language_file_counts": language_counts(extensions),
        "readme_template_recommendation": recommend_readme_template(files, extensions, root_name),
        "key_files": {key: sorted(value) for key, value in sorted(categories.items())},
        "version_evidence": versions,
        "git_evidence": git,
        "privacy_or_secret_indicators": sensitive,
        "unsafe_zip_members": unsafe_members,
        "review_notice": (
            "This is a triage index, not proof that a feature works. Review cited source "
            "files before writing README claims. Sensitive values are intentionally redacted."
        ),
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Evidence report: {output}")
    print(
        f"Indexed {len(files)} files; decoded {decoded_files}; "
        f"privacy/secret indicators {len(sensitive)}; unsafe ZIP members {len(unsafe_members)}"
    )
    return 1 if unsafe_members else 0


if __name__ == "__main__":
    raise SystemExit(main())
