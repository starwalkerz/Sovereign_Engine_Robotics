"""Skill-shaped user scopes. A deliberately small YAML-frontmatter subset avoids deps."""
from __future__ import annotations
import re
from pathlib import Path
from .contracts import ScopeMode, ScopeProfile

MAX_SCOPE_BYTES = 256 * 1024
_KEY = re.compile(r"^([a-z_]+):\s*(.*?)\s*$")


def _parse_frontmatter(text: str) -> tuple[dict[str, object], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("scope file must begin with YAML frontmatter")
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration as exc:
        raise ValueError("scope frontmatter is not closed") from exc
    data: dict[str, object] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        match = _KEY.match(line)
        if not match:
            raise ValueError("scope frontmatter supports simple key/value fields only")
        key, value = match.groups()
        if key in data:
            raise ValueError(f"duplicate scope field: {key}")
        value = value.strip().strip("\"'")
        if key in {"allowed_clades", "excluded_clades", "allowed_sessions", "excluded_sessions"}:
            if value in {"", "[]"}:
                data[key] = ()
            elif value.startswith("[") and value.endswith("]"):
                data[key] = tuple(part.strip().strip("\"'") for part in value[1:-1].split(",") if part.strip())
            else:
                raise ValueError(f"{key} must be a YAML inline list")
        elif key == "max_records":
            data[key] = int(value)
        else:
            data[key] = value
    body = "\n".join(lines[end + 1:]).strip()
    if not body:
        raise ValueError("scope instructions cannot be empty")
    return data, body


def load_scope(path: str | Path, role: str) -> ScopeProfile:
    path = Path(path)
    if path.is_symlink() or not path.is_dir():
        raise ValueError("scope directory must be a real directory")
    file = path / "SKILL.md"
    if file.is_symlink() or not file.is_file():
        raise ValueError("scope must contain a regular SKILL.md")
    if file.stat().st_size > MAX_SCOPE_BYTES:
        raise ValueError("scope file exceeds size limit")
    metadata, instructions = _parse_frontmatter(file.read_text(encoding="utf-8"))
    name = metadata.get("name")
    description = metadata.get("description")
    declared_role = metadata.get("role", role)
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        raise ValueError("scope name must be lowercase kebab-case")
    if not isinstance(description, str) or not description.strip():
        raise ValueError("scope description is required")
    if declared_role != role:
        raise ValueError(f"scope role must be {role}")
    allowed = {"name", "description", "role", "allowed_clades", "excluded_clades", "allowed_sessions", "excluded_sessions", "max_records"}
    unknown = set(metadata) - allowed
    if unknown:
        raise ValueError(f"unsupported scope fields: {sorted(unknown)}")
    return ScopeProfile(
        name=name, role=role, description=description, instructions=instructions,
        **{key: metadata[key] for key in allowed - {"name", "description", "role"} if key in metadata},
    )


def resolve_scopes(mode: ScopeMode, scope_root: str | Path | None = None) -> tuple[ScopeProfile, ScopeProfile]:
    if mode is ScopeMode.SYNTHESIS:
        return (
            ScopeProfile("synthesis-llm", "llm", "Default LLM perspective", "Interpret only the authorized evidence. Identify recurring task patterns, uncertainty and falsifiable propositions."),
            ScopeProfile("synthesis-transformer", "transformer", "Default transformer perspective", "Inspect only the authorized evidence. Attend to structural, representational and transition patterns without inferring unsupported semantics."),
        )
    if scope_root is None:
        raise ValueError("independent mode requires a scope root with llm/ and transformer/ SKILL.md files")
    root = Path(scope_root)
    return load_scope(root / "llm", "llm"), load_scope(root / "transformer", "transformer")
