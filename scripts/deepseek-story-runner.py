#!/usr/bin/env python3
"""Run oh-story skills locally with an OpenAI-compatible chat API.

This runner is intentionally small and dependency-free. It does not try to
replace Claude Code or OpenClaw; it provides a local path for users who want
the repository's writing guidance to call DeepSeek or another compatible
provider directly.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import textwrap
import urllib.error
import urllib.request
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = "deepseek-v4-pro"
DEFAULT_BASE_URL = "https://api.deepseek.com"

PROVIDER_PRESETS = {
    "deepseek-pro": {
        "api_key_env": "DEEPSEEK_API_KEY",
        "model_env": "DEEPSEEK_PRO_MODEL",
        "base_url_env": "DEEPSEEK_BASE_URL",
        "model": "deepseek-v4-pro",
        "base_url": "https://api.deepseek.com",
    },
    "deepseek-flash": {
        "api_key_env": "DEEPSEEK_API_KEY",
        "model_env": "DEEPSEEK_FLASH_MODEL",
        "base_url_env": "DEEPSEEK_BASE_URL",
        "model": "deepseek-v4-flash",
        "base_url": "https://api.deepseek.com",
    },
    "qianfan-codeplan": {
        "api_key_env": "QIANFAN_CODEPLAN_API_KEY",
        "model_env": "QIANFAN_CODEPLAN_MODEL",
        "base_url_env": "QIANFAN_CODEPLAN_BASE_URL",
        "model": "qianfan-code-latest",
        "base_url": "https://qianfan.baidubce.com/v2/coding",
    },
    "qianfan": {
        "api_key_env": "QIANFAN_API_KEY",
        "model_env": "QIANFAN_MODEL",
        "base_url_env": "QIANFAN_BASE_URL",
        "model": "deepseek-v3.2",
        "base_url": "https://qianfan.baidubce.com/v2",
    },
}

SKILL_ALIASES = {
    "story": "story",
    "setup": "story-setup",
    "long-write": "story-long-write",
    "long-analyze": "story-long-analyze",
    "long-scan": "story-long-scan",
    "short-write": "story-short-write",
    "short-analyze": "story-short-analyze",
    "short-scan": "story-short-scan",
    "deslop": "story-deslop",
    "review": "story-review",
    "cover": "story-cover",
}

BUILTIN_SKILLS = {
    "story": """
You are a Markdown-first novel workflow assistant.
Use the project Markdown files as long-term memory. Keep output directly usable.
Do not expose API keys or secrets.
""",
    "story-setup": """
Help initialize a novel project. Produce concise Markdown files for positioning,
characters, outline, tracking, materials, scenes, and publishing notes.
""",
    "story-long-write": """
Write long-form Chinese fiction from the provided project context and chapter card.
Follow the book's positioning, character rules, outline, style rules, and tracking notes.
Do not summarize the workflow in the output. Produce only usable chapter/planning text
unless the user asks for analysis.
""",
    "story-short-write": """
Write a short scene, passage, profile, or revision from the provided project context.
Keep continuity with the Markdown memory and avoid explaining the process.
""",
    "story-review": """
Review the provided chapter or plan. Focus on story logic, character consistency,
scene specificity, emotional credibility, pacing, and revision actions. Return a
concrete revision plan, not vague praise.
""",
    "story-deslop": """
Revise text to reduce generic phrasing. Replace broad explanation with concrete
scene action, specific objects, bodily detail, social friction, and character-specific
dialogue. Preserve the author's intended plot and voice.
""",
    "story-long-analyze": """
Analyze long-form novel material across outline, characters, scene sequence, and
continuity. Identify drift, missing pressure, weak scenes, and next-step actions.
""",
    "story-short-analyze": """
Analyze a short passage or scene. Return concise findings and concrete edits.
""",
    "story-long-scan": """
Scan project Markdown for continuity risks, missing context, open loops, and files
that should be updated before the next chapter.
""",
    "story-short-scan": """
Scan a small set of files or notes and summarize what matters for the next action.
""",
    "story-cover": """
Help prepare book metadata such as title, one-line pitch, description, tags, and
platform-facing copy. Do not fabricate platform policy details.
""",
}

SETUP_DIRS = [
    "设定/角色",
    "大纲",
    "正文",
    "追踪",
    "对标",
    "参考资料",
]

SETUP_FILES = {
    "设定/题材定位.md": "# 题材定位\n\n",
    "设定/世界观.md": "# 世界观\n\n",
    "设定/关系.md": "# 角色关系\n\n",
    "大纲/大纲.md": "# 全书大纲\n\n",
    "大纲/卷纲_第一卷.md": "# 第一卷卷纲\n\n",
    "大纲/细纲_第01章.md": "# 第 01 章细纲\n\n",
    "追踪/上下文.md": "# 写作上下文\n\n",
    "追踪/伏笔.md": "# 伏笔追踪\n\n",
    "追踪/时间线.md": "# 时间线\n\n",
}


def read_text(path: Path, limit: int | None = None) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    if limit is not None and len(text) > limit:
        return text[:limit] + "\n\n[... truncated ...]\n"
    return text


def write_text_once(path: Path, content: str, force: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not force:
        raise SystemExit(f"Refusing to overwrite existing file: {path}")
    path.write_text(content, encoding="utf-8")


def load_env_file(path: Path) -> None:
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def load_key_file(path: Path) -> dict[str, str]:
    if not path.exists():
        raise SystemExit(f"Key file not found: {path}")

    values: dict[str, str] = {}
    unlabeled_index = 0
    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            key, value = line.split("=", 1)
        elif ":" in line:
            key, value = line.split(":", 1)
        else:
            unlabeled_index += 1
            key, value = f"SECRET_{unlabeled_index}", line
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and value:
            values[key] = value
    return values


def normalize_endpoint(base_url: str) -> str:
    base_url = base_url.rstrip("/")
    if base_url.endswith("/chat/completions"):
        return base_url
    return base_url + "/chat/completions"


def call_chat_api(
    *,
    api_key: str,
    base_url: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    temperature: float,
    max_tokens: int,
) -> tuple[str, dict]:
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    request = urllib.request.Request(
        normalize_endpoint(base_url),
        data=data,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"Chat API HTTP {exc.code}: {body}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"Chat API request failed: {exc}") from exc

    try:
        content = result["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise SystemExit("Chat API response did not contain choices[0].message.content") from exc
    if not content or not content.strip():
        raise SystemExit(
            "Chat API returned empty content. Increase --max-tokens, use a non-reasoning model, "
            "or try a shorter prompt. Output file was not written."
        )
    return content, result.get("usage", {})


def resolve_skill(skill: str) -> str:
    return SKILL_ALIASES.get(skill, skill)


def load_skill(skill: str) -> str:
    skill_name = resolve_skill(skill)
    skill_file = REPO_ROOT / "skills" / skill_name / "SKILL.md"
    if not skill_file.exists():
        builtin = BUILTIN_SKILLS.get(skill_name)
        if builtin:
            return textwrap.dedent(builtin).strip()
        choices = ", ".join(sorted(SKILL_ALIASES))
        raise SystemExit(
            f"Unknown skill '{skill}'. Known aliases: {choices}. "
            "This public template does not require a skills/ directory; common story skills have built-in fallbacks."
        )
    return read_text(skill_file, limit=50000)


def project_tree(project: Path, max_entries: int = 120) -> str:
    if not project.exists():
        return "[project directory does not exist yet]"
    rows: list[str] = []
    for path in sorted(project.rglob("*")):
        rel = path.relative_to(project)
        parts = rel.parts
        if any(part.startswith(".git") or part in {".claude", "__pycache__"} for part in parts):
            continue
        suffix = "/" if path.is_dir() else ""
        rows.append(str(rel).replace("\\", "/") + suffix)
        if len(rows) >= max_entries:
            rows.append("[... truncated ...]")
            break
    return "\n".join(rows) if rows else "[project directory is empty]"


def collect_project_context(project: Path, includes: list[str], max_chars: int) -> str:
    blocks: list[str] = []
    paths: list[Path] = []

    for item in includes:
        candidate = Path(item)
        if not candidate.is_absolute():
            candidate = project / candidate
        paths.append(candidate)

    if not paths and project.exists():
        for candidate in sorted(project.rglob("*.md")):
            if any(part.startswith(".git") or part == ".claude" for part in candidate.parts):
                continue
            paths.append(candidate)
            if len(paths) >= 20:
                break

    remaining = max_chars
    for path in paths:
        if remaining <= 0:
            break
        if not path.exists() or not path.is_file():
            blocks.append(f"## {path}\n[missing]\n")
            continue
        text = read_text(path, limit=min(remaining, 12000))
        remaining -= len(text)
        label = path.relative_to(project) if path.is_relative_to(project) else path
        blocks.append(f"## {label}\n{text}\n")

    return "\n".join(blocks) if blocks else "[no project context files loaded]"


def build_prompt(args: argparse.Namespace) -> tuple[str, str]:
    skill_name = resolve_skill(args.skill)
    skill_text = load_skill(args.skill)
    project = Path(args.project).resolve()
    context = collect_project_context(project, args.include, args.context_chars)

    system_prompt = textwrap.dedent(
        f"""
        You are running the oh-story-claudecode local OpenAI-compatible runner.
        Follow the selected story skill as closely as possible, but you are not
        inside Claude Code or OpenClaw. You cannot spawn agents or run hooks.
        If a skill asks for unavailable runtime tools, simulate the workflow in
        one coherent response and explain any important limitation briefly.
        Never ask for or print API keys.

        Selected skill: {skill_name}
        """
    ).strip()

    user_prompt = textwrap.dedent(
        f"""
        # Selected Skill

        {skill_text}

        # Project Directory

        {project}

        # Project Tree

        {project_tree(project)}

        # Loaded Project Context

        {context}

        # User Request

        {args.prompt}

        # Output Requirements

        - Write in Chinese unless the user explicitly asks otherwise.
        - Produce directly usable novel-planning or novel-writing content.
        - When you propose files to create or update, include clear relative paths.
        - Do not include any API key or secret.
        """
    ).strip()

    return system_prompt, user_prompt


def command_setup(args: argparse.Namespace) -> None:
    project = Path(args.project).resolve()
    project.mkdir(parents=True, exist_ok=True)
    for rel in SETUP_DIRS:
        (project / rel).mkdir(parents=True, exist_ok=True)
    for rel, content in SETUP_FILES.items():
        target = project / rel
        if not target.exists():
            target.write_text(content, encoding="utf-8")
    if args.title:
        (project / ".active-book").write_text(args.title + "\n", encoding="utf-8")
    print(f"Project initialized: {project}")
    print("Next: run long-write or short-write with a concrete story brief.")


def command_run(args: argparse.Namespace) -> None:
    key_values = load_key_file(Path(args.key_file).resolve())
    preset = PROVIDER_PRESETS.get(args.provider) if args.provider else None
    model = (
        args.model
        or (key_values.get(preset["model_env"]) if preset else None)
        or key_values.get("STORY_RUNNER_MODEL")
        or key_values.get("QIANFAN_CODEPLAN_MODEL")
        or key_values.get("QIANFAN_MODEL")
        or key_values.get("DEEPSEEK_PRO_MODEL")
        or key_values.get("DEEPSEEK_MODEL")
        or (preset["model"] if preset else None)
        or DEFAULT_MODEL
    )
    base_url = (
        args.base_url
        or (key_values.get(preset["base_url_env"]) if preset else None)
        or key_values.get("STORY_RUNNER_BASE_URL")
        or key_values.get("QIANFAN_CODEPLAN_BASE_URL")
        or key_values.get("QIANFAN_BASE_URL")
        or key_values.get("DEEPSEEK_BASE_URL")
        or (preset["base_url"] if preset else None)
        or DEFAULT_BASE_URL
    )
    api_key = (
        key_values.get("STORY_RUNNER_API_KEY")
        or (key_values.get(preset["api_key_env"]) if preset else None)
        or key_values.get("QIANFAN_CODEPLAN_API_KEY")
        or key_values.get("QIANFAN_API_KEY")
        or key_values.get("DEEPSEEK_API_KEY")
        or key_values.get("SECRET_1")
    )
    system_prompt, user_prompt = build_prompt(args)

    if args.dry_run:
        print("=== SYSTEM PROMPT ===")
        print(system_prompt)
        print("\n=== USER PROMPT ===")
        print(user_prompt)
        return

    if not api_key:
        raise SystemExit(
            "No API key is set in key.txt. Add DEEPSEEK_API_KEY, "
            "QIANFAN_CODEPLAN_API_KEY, QIANFAN_API_KEY, STORY_RUNNER_API_KEY, "
            "or one unlabeled secret line."
        )

    content, usage = call_chat_api(
        api_key=api_key,
        base_url=base_url,
        model=model,
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
    )

    if args.out:
        out_path = Path(args.out)
        if not out_path.is_absolute():
            out_path = Path(args.project).resolve() / out_path
        write_text_once(out_path, content, force=args.force)
        print(f"Wrote: {out_path}")
    else:
        print(content)

    if usage:
        safe_usage = {k: usage[k] for k in sorted(usage) if "key" not in k.lower()}
        print("\n--- usage ---", file=sys.stderr)
        print(json.dumps(safe_usage, ensure_ascii=False), file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run oh-story skills locally through an OpenAI-compatible chat API.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    setup = subparsers.add_parser("setup", help="Create a local novel project skeleton.")
    setup.add_argument("--project", required=True, help="Novel project directory.")
    setup.add_argument("--title", help="Book title to write into .active-book.")
    setup.set_defaults(func=command_setup)

    run = subparsers.add_parser("run", help="Run a story skill through a configured provider.")
    run.add_argument("skill", help="Skill name or alias, e.g. long-write, review, deslop.")
    run.add_argument("--project", required=True, help="Novel project directory.")
    run.add_argument("--prompt", required=True, help="Concrete writing/review request.")
    run.add_argument("--include", action="append", default=[], help="Project file to include. Repeatable.")
    run.add_argument("--out", help="Write model output to this file. Relative paths resolve under --project.")
    run.add_argument("--force", action="store_true", help="Allow overwriting --out.")
    run.add_argument(
        "--key-file",
        default=str(REPO_ROOT.parent / "key.txt"),
        help="Key/config file to read. Secrets are only read from this file.",
    )
    run.add_argument(
        "--model",
        help="Chat model. Defaults to provider key-file model preset or deepseek-v4-pro.",
    )
    run.add_argument(
        "--provider",
        choices=sorted(PROVIDER_PRESETS),
        help="Provider preset: deepseek-pro, deepseek-flash, qianfan, or qianfan-codeplan.",
    )
    run.add_argument(
        "--base-url",
        help="API base URL. Defaults to provider key-file base-url preset or https://api.deepseek.com.",
    )
    run.add_argument("--temperature", type=float, default=0.7)
    run.add_argument("--max-tokens", type=int, default=4096)
    run.add_argument("--context-chars", type=int, default=50000)
    run.add_argument("--dry-run", action="store_true", help="Print prompt without calling the provider API.")
    run.set_defaults(func=command_run)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
