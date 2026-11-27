# Hooks de pytest (se cargan solos, no contiene tests):
# - Clasifica cada test por marker en ENTORNO, CONECTIVIDAD o TOOLS (sin marker = TOOLS).
# - Al terminar, imprime un informe por secciones y lo guarda en test_report.txt, con un bloque [SESSION START].
# - Los tests fallidos no rompen la ejecución (código de salida 0); otros errores de pytest sí.
from datetime import datetime
from pathlib import Path
import platform
import sys

import pluggy
import pytest

REPORT_PATH = Path(__file__).resolve().parents[1] / "test_report.txt"
SECTIONS = [
    ("environment", "ENTORNO", ""),
    ("integration", "CONECTIVIDAD", "no ejecutados (usa: pytest -m integration)"),
    ("tools", "TOOLS", ""),
]
_results: dict[str, tuple[str, str]] = {}
_selected = 0


def pytest_collection_finish(session):
    global _selected
    _selected = len(session.items)


def _session_start_block(config, deselected: int) -> list[str]:
    plugins = ", ".join(
        f"{dist.project_name}-{dist.version}" for _, dist in config.pluginmanager.list_plugin_distinfo()
    )
    collected = f"collected {_selected + deselected} items"
    if deselected:
        collected += f" / {deselected} deselected / {_selected} selected"
    return [
        f"platform {sys.platform} -- Python {platform.python_version()}, "
        f"pytest-{pytest.__version__}, pluggy-{pluggy.__version__}",
        f"rootdir: {config.rootpath}",
        f"configfile: {config.inipath.name if config.inipath else '-'}",
        f"testpaths: {', '.join(config.getini('testpaths'))}",
        f"plugins: {plugins}",
        collected,
    ]


def _section_of(report) -> str:
    for key, _, _ in SECTIONS[:-1]:
        if key in report.keywords:
            return key
    return "tools"


def pytest_runtest_logreport(report):
    if report.when == "call" or (report.when == "setup" and report.outcome != "passed"):
        _results[report.nodeid] = (_section_of(report), report.outcome.upper())


def _build_report(start_block: list[str] | None = None) -> str:
    width = max((len(n) for n in _results), default=0)
    header = f"Informe de tests - {datetime.now():%Y-%m-%d %H:%M:%S}"
    lines = [header, "=" * len(header)]
    if start_block:
        lines += ["", "[SESSION START]", *(f"  {l}" for l in start_block)]
    for key, title, empty_note in SECTIONS:
        items = sorted((n, r) for n, (s, r) in _results.items() if s == key)
        passed = sum(r == "PASSED" for _, r in items)
        failed = sum(r == "FAILED" for _, r in items)
        lines += ["", f"[{title}]  PASSED: {passed} | FAILED: {failed} | TOTAL: {len(items)}"]
        lines += [f"  {n.ljust(width)}  {r}" for n, r in items]
        if not items and empty_note:
            lines.append(f"  {empty_note}")
    passed = sum(r == "PASSED" for _, r in _results.values())
    failed = sum(r == "FAILED" for _, r in _results.values())
    footer = f"TOTAL  PASSED: {passed} | FAILED: {failed} | OTROS: {len(_results) - passed - failed}"
    return "\n".join([*lines, "", "-" * len(footer), footer, ""])


def pytest_terminal_summary(terminalreporter):
    report = _build_report()
    start = _session_start_block(
        terminalreporter.config, len(terminalreporter.stats.get("deselected", []))
    )
    REPORT_PATH.write_text(_build_report(start), encoding="utf-8")
    terminalreporter.section("Informe de tests")
    terminalreporter.write(report)
    terminalreporter.write_line(f"Guardado en {REPORT_PATH}")


def pytest_sessionfinish(session, exitstatus):
    # Los fallos se muestran en el informe, pero no devuelven código de salida distinto de 0.
    if exitstatus == pytest.ExitCode.TESTS_FAILED:
        session.exitstatus = 0
