# Diagnóstico del entorno local, sin red (marker: environment, sección ENTORNO del informe):
# versión de Python, dependencias de pyproject.toml instaladas con su versión mínima,
# importación del paquete, compilación del grafo y variables de entorno obligatorias.
import sys
import tomllib
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import pytest
from packaging.requirements import Requirement
from packaging.specifiers import SpecifierSet

from agentic.config import Settings

pytestmark = pytest.mark.environment

PYPROJECT = tomllib.loads(
    (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text(encoding="utf-8")
)
DEPENDENCIES = [Requirement(d) for d in PYPROJECT["project"]["dependencies"]]


def test_python_version():
    spec = SpecifierSet(PYPROJECT["project"]["requires-python"])
    current = ".".join(map(str, sys.version_info[:3]))
    assert current in spec, f"Python {current} no cumple {spec}"


@pytest.mark.parametrize("req", DEPENDENCIES, ids=lambda r: r.name)
def test_dependency_installed(req):
    try:
        installed = version(req.name)
    except PackageNotFoundError:
        pytest.fail(f"{req.name} no está instalado (pip install -e .[dev])")
    assert req.specifier.contains(installed, prereleases=True), (
        f"{req.name}=={installed} no cumple {req.specifier}"
    )


def test_package_imports_and_graph_compiles():
    from agentic.graphs.react import build_graph

    build_graph()


def test_llm_api_key_filled():
    s = Settings()  # lee .env y variables de entorno reales
    assert s.api_key.strip(), f"{s.api_key_var} vacía (LLM_PROVIDER={s.llm_provider}): rellénala en .env"


def test_provider_model_resolved():
    settings = Settings()
    assert settings.model.strip(), f"{settings.model_var} vacío y sin modelo por defecto"


def test_langsmith_key_required_when_tracing():
    s = Settings()
    if s.langsmith_tracing:
        assert s.langsmith_api_key.strip(), "LANGSMITH_TRACING=true requiere LANGSMITH_API_KEY"
