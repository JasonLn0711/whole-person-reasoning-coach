from pathlib import Path

FORBIDDEN_DOMAIN_IMPORTS = {
    "sqlalchemy",
    "alembic",
    "typer",
    "requests",
    "httpx",
    "hermes",
    "openai",
    "anthropic",
    "pathlib",
    "sqlite3",
}


def _imports(path: Path) -> set[str]:
    import ast

    found: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            found.add(node.module)
    return found


def _matches(module: str, forbidden: set[str]) -> bool:
    return any(module == prefix or module.startswith(f"{prefix}.") for prefix in forbidden)


def test_domain_has_no_outward_dependencies() -> None:
    domain = Path("src/reasoning_coach/domain")
    violations = {
        str(path): sorted(
            module for module in _imports(path) if _matches(module, FORBIDDEN_DOMAIN_IMPORTS)
        )
        for path in domain.rglob("*.py")
        if any(_matches(module, FORBIDDEN_DOMAIN_IMPORTS) for module in _imports(path))
    }
    assert violations == {}


def test_application_imports_only_domain_ports_or_standard_library() -> None:
    application = Path("src/reasoning_coach/application")
    forbidden = {
        "reasoning_coach.adapters",
        "reasoning_coach.cli",
        "sqlalchemy",
        "alembic",
        "typer",
        "hermes",
        "requests",
        "httpx",
        "openai",
        "anthropic",
        "pathlib",
        "sqlite3",
        "urllib.request",
        "socket",
    }
    violations = {
        str(path): sorted(module for module in _imports(path) if _matches(module, forbidden))
        for path in application.rglob("*.py")
        if any(_matches(module, forbidden) for module in _imports(path))
    }
    assert violations == {}
