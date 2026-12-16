---
name: python-standards
description: "Python language standards: typing, data modeling, errors, resources, async and concurrency, packaging with uv, testing, tooling. Use when writing or reviewing .py files, notebooks, or pyproject.toml."
---

# Python standards

Judgment calls `ruff` cannot make. The repository's config and established patterns win over this file.

## Version baseline (checked 2026-12-15)

- Read `requires-python` before using new syntax. Python 3.15 and 3.14 get bug fixes; 3.13, 3.12, and 3.11 get security fixes only; 3.10 and older are end of life.
- 3.15 adds `lazy` imports, `frozendict`, and UTF-8 as the default text encoding. On older versions always pass `encoding="utf-8"`.
- 3.14+ evaluates annotations lazily, so `from __future__ import annotations` is only needed for older versions.

## Project setup

- New projects: `uv` with `pyproject.toml` and a committed `uv.lock`; `src/` layout for packages. Keep pip, Poetry, or Conda where the repo already uses them.
- Never install into the system interpreter. One-off tools run with `uvx`; standalone scripts declare dependencies with inline metadata (`# /// script`) and run with `uv run`.
- No side effects at import time. Scripts expose `main()` behind `if __name__ == "__main__":` and return an exit code.

## Typing

- Annotate every function signature in new code; let locals infer.
- Built-in generics and unions: `list[str]`, `X | None`. `def f[T](x: T) -> T` and `type Alias = …` need 3.12+.
- Accept abstract types (`Iterable`, `Mapping`, `Sequence` from `collections.abc`), return concrete ones.
- `Protocol` for structural interfaces; `Literal` or `StrEnum` for closed sets; `assert_never` to close a `match`.
- Avoid `Any`: take `object` and narrow. `# type: ignore[code]` always names the code and the reason.
- Hints are not checked at runtime. Validate external data with Pydantic or the repo's equivalent at the boundary.

## Data modeling

- `@dataclass(frozen=True, slots=True)` for internal values; Pydantic at trust boundaries; `TypedDict` for dicts whose shape you do not own. Do not pass bare dicts between layers.
- Never use a mutable default argument; use `None` or `field(default_factory=list)`.
- `Decimal` built from strings, or integer minor units, for money.
- Datetimes are timezone-aware: `datetime.now(UTC)`, never `utcnow()`. Use `zoneinfo` for local time.

## Errors and resources

- Catch the narrowest exception, around the fewest lines. Never use a bare `except:`; `except Exception` belongs only at a top-level boundary that logs and re-raises or converts.
- Chain the cause: `raise InvoiceError("loading invoice 42") from err`.
- Give a library one base exception with specific subclasses.
- `assert` is for tests and internal invariants. It disappears under `-O`, so never use it to validate input.
- Use `with` for files, locks, connections, and transactions. Use `pathlib` over `os.path`.
- `subprocess.run([...], check=True, timeout=…)` with a list. If the child must not read the parent's stdin, pass `stdin=subprocess.DEVNULL`.

## Style

- Comprehensions for simple transforms; a loop once there are two conditions or a side effect. Generators for large streams.
- Keyword-only arguments (`*,`) for booleans and any call with several same-typed parameters.
- Functions before classes: a class with `__init__` and one method is usually a function. Prefer composition to inheritance.
- `snake_case` functions, `PascalCase` classes, `UPPER_CASE` constants, leading `_` for private. No `utils.py` dumping ground.
- Docstrings on public API explain the contract and the exceptions raised, not the types.

## Concurrency

- I/O-bound with async libraries: `asyncio`. I/O-bound with blocking libraries: threads. CPU-bound: processes, or a native library that releases the GIL.
- `asyncio.TaskGroup` over bare `create_task`: it cancels siblings and propagates errors. If you do use `create_task`, keep a reference or the task can be garbage-collected.
- Never block the event loop; move blocking calls to `asyncio.to_thread`. Bound waits with `asyncio.timeout` and fan-out with a semaphore.
- Never swallow `asyncio.CancelledError`.
- Free-threaded builds remove the GIL's accidental safety: guard shared mutable state with a lock.

## Security

- No `eval`/`exec`, and no `pickle` or `yaml.load` on untrusted data (`yaml.safe_load`).
- No `shell=True` with interpolated input. Parameterize SQL; never build it with f-strings.
- `secrets` for tokens, not `random`. Every network call sets a timeout.
- Extract untrusted archives with `filter="data"`, into an empty directory.

## Testing

- `pytest` with plain `assert`, fixtures for setup, and `parametrize` for cases. Use `tmp_path` and `monkeypatch` instead of touching real paths or env.
- Patch where a name is used, not where it is defined. Prefer a fake over a deep mock.
- Add Hypothesis for parsers, round trips, and numeric invariants.

## Gates

Use the repo's commands. For a new project:

```bash
uv run ruff format --check .
uv run ruff check .
uv run ty check        # or mypy --strict / pyright, whichever the repo uses
uv run pytest
uvx pip-audit
```

Suggested Ruff rules beyond the defaults: `I`, `UP`, `B`, `SIM`, `ASYNC`, `S`, `RUF`.

## Flag in review

- Mutable defaults; naive datetimes; floats for money.
- Broad `except` that hides the failure, or a missing `from err`.
- Untyped public functions, or `Any` spreading from one dependency.
- Requests or subprocesses without a timeout.
- Work at import time that makes the module slow or untestable.
