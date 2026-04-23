import re

FORBIDDEN_TOKENS = {
    "alter",
    "copy",
    "create",
    "delete",
    "drop",
    "execute",
    "grant",
    "insert",
    "merge",
    "revoke",
    "truncate",
    "update",
}


def validate_select_template(sql: str) -> str:
    normalized = " ".join(sql.strip().split())
    lowered = normalized.lower()
    tokens = set(re.findall(r"[a-z_]+", lowered))

    if not lowered.startswith("select "):
        raise ValueError("Only SELECT templates are allowed")
    if tokens & FORBIDDEN_TOKENS:
        forbidden = ", ".join(sorted(tokens & FORBIDDEN_TOKENS))
        raise ValueError(f"Forbidden SQL token in template: {forbidden}")
    if normalized.count(";") > 1:
        raise ValueError("Only one SQL statement is allowed")
    if "--" in normalized or "/*" in normalized or "*/" in normalized:
        raise ValueError("SQL comments are not allowed in templates")

    return normalized.rstrip(";")
