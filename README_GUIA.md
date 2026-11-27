# Guía de la plantilla agéntica (LangChain + LangGraph)

## 1. Para qué sirve

Plantilla base para prototipar sistemas agénticos: aplicaciones donde un LLM decide qué pasos dar y qué herramientas usar. LangChain aporta modelos y herramientas; LangGraph orquesta el flujo como un grafo con estado.

Incluye un agente ReAct funcional (LLM ↔ herramientas) con memoria por conversación, un chat por consola y una interfaz web local opcional.

## 2. Estructura

```
01_Template/
  pyproject.toml        # dependencias y empaquetado
  .env.example          # plantilla de variables de entorno
  src/agentic/
    config.py           # settings leídos de .env
    llm.py              # fábrica del modelo (único punto de acoplamiento al proveedor)
    state.py            # AgentState: estado compartido del grafo
    prompts/            # prompts de sistema
    tools/              # funciones @tool, registradas en TOOLS
    nodes/              # pasos del grafo (un archivo por nodo)
    graphs/             # ensamblado de grafos (react.py)
    main.py             # CLI interactivo
    web.py              # interfaz de demo local opcional (Gradio)
  tests/
```

Flujo: `START → agent → (¿pide herramienta?) → tools → agent → ... → END`.

### Agente único o multiagente

La plantilla contiene **un único agente**, no un workflow multiagente. El grafo de `graphs/react.py` tiene dos nodos:
- `agent`: llama al LLM con las herramientas enlazadas (`nodes/agent.py`).
- `tools`: un `ToolNode` que ejecuta las herramientas pedidas por el LLM (no es un agente).

El bucle `agent → tools → agent` se repite hasta que el LLM responde sin pedir más herramientas (patrón ReAct clásico).

Para evolucionar a multiagente, la estructura ya lo permite:
- **Supervisor:** un nodo que enruta a agentes especializados (investigador, redactor, etc.), cada uno con su prompt y sus herramientas.
- **Subgrafos:** cada agente como un grafo compilado usado como nodo del grafo padre.
- **Pipeline:** agentes en secuencia, por ejemplo planificador → ejecutor → revisor.

Cada agente nuevo tendría su prompt en `prompts/`, sus nodos en `nodes/` y el ensamblado en un archivo nuevo de `graphs/`.

## 3. Guía para el desarrollador

### Añadir una herramienta
1. Crea una función con `@tool` en `src/agentic/tools/` (la docstring es lo que ve el LLM, hazla clara).
2. Regístrala en la lista `TOOLS` de `src/agentic/tools/__init__.py`.

```python
from langchain_core.tools import tool

@tool
def sumar(a: int, b: int) -> int:
    """Suma dos enteros."""
    return a + b
```

### Cambiar el comportamiento del agente
Edita `SYSTEM_PROMPT` en `src/agentic/prompts/__init__.py`.

### Añadir un nodo
1. Crea `src/agentic/nodes/mi_nodo.py` con una función `(state: AgentState) -> dict` que devuelva solo las claves del estado a actualizar.
2. Regístralo en un grafo con `g.add_node("mi_nodo", mi_nodo)` y conéctalo con `add_edge` o `add_conditional_edges`.

### Ampliar el estado
Añade campos a `AgentState` en `state.py`. Para campos que se acumulan (listas), usa un reducer con `Annotated[..., reducer]`, como `add_messages`.

### Crear un grafo nuevo
Crea un archivo en `src/agentic/graphs/` con una función `build_graph()` basada en `react.py`. Para multi-agente, usa subgrafos (un grafo compilado como nodo) o un nodo supervisor que enrute entre agentes.

### Cambiar de proveedor LLM
El proveedor se elige con `LLM_PROVIDER` en `.env` (`openai`, `xai` o `groq`). Cada proveedor usa su propia clave y variable de modelo; así se pueden guardar varios proveedores y cambiar solo `LLM_PROVIDER`. Si su variable de modelo está vacía, se usa el modelo predeterminado. Para añadir otro proveedor, registra su enum, cliente y modelo predeterminado en `providers.py`, añade los campos de clave y modelo en `config.py`, declara la dependencia en `pyproject.toml` y actualiza `.env.example` y los tests parametrizados.

### Persistencia
`MemorySaver` guarda la memoria solo en RAM. Para persistir entre ejecuciones, pasa un checkpointer de SQLite o Postgres a `build_graph(checkpointer=...)`.

### Tests y estilo
```
ruff check src tests
```

Para los tests, consulta la sección 4 bis.

## 4 bis. Tests e informe

### Cómo ejecutarlos
```powershell
pytest                      # entorno + tests unitarios (sin red)
pytest -m environment       # solo diagnóstico del entorno
pytest -m integration       # solo conectividad (llama al LLM real)
pytest -m "integration or not integration"   # todos
pytest --collect-only -q    # lista los tests sin ejecutarlos
```

Los tests de `integration` están excluidos por defecto (`addopts` en `pyproject.toml`) para no consumir API en cada ejecución. Requieren `pip install -e .[dev]`.

En GitHub Actions, `.github/workflows/ci.yml` ejecuta Ruff y los tests offline en cada push a `main` y pull request hacia `main`, con Python 3.11 y 3.14. No requiere claves de API; el informe de pytest se conserva como artefacto. Las pruebas de integración con el LLM real no forman parte de esta CI.

### Qué prueba cada grupo
| Sección | Archivo | Marker | Qué comprueba |
|---|---|---|---|
| ENTORNO | `tests/test_environment.py` | `environment` | Versión de Python (`requires-python`), dependencias instaladas y con la versión mínima, importación del paquete y compilación del grafo, resolución del modelo y `LANGSMITH_API_KEY` si el tracing está activo. No requiere claves de proveedor para ejecutar la suite local. |
| CONECTIVIDAD | `tests/test_connectivity.py` | `integration` | Respuesta real del LLM y que el agente usa la herramienta `get_time`. Valida clave, modelo y red. |
| UNITARIOS | `tests/test_llm.py`, `tests/test_main.py`, `tests/test_tools.py`, `tests/test_web.py` | (sin marker) | Tests de proveedores, CLI, herramientas y demo; no llaman al LLM. El smoke test de Gradio se omite si no se instaló el extra `demo`. |

Un test sin marker se clasifica en UNITARIOS. Para añadir un grupo nuevo, regístralo en `markers` de `pyproject.toml` y en `SECTIONS` de `tests/conftest.py`.

### Informe
Al terminar, `tests/conftest.py` imprime un informe en consola y lo guarda en `test_report.txt` (raíz del proyecto, ignorado por git). Se sobrescribe en cada ejecución.

Contenido:
- **`[SESSION START]`** (solo en el txt): plataforma, versiones de Python, pytest y pluggy, `rootdir`, `configfile`, `testpaths`, plugins y número de tests recogidos, deseleccionados y seleccionados.
- **`[ENTORNO]`, `[CONECTIVIDAD]`, `[UNITARIOS]`**: cada test con su resultado (`PASSED` / `FAILED`) y un contador `PASSED | FAILED | TOTAL` por sección. Los errores en `setup` o `teardown` también cuentan como fallos. Si los tests de conectividad no se ejecutan, se indica cómo lanzarlos.
- **Total global:** `PASSED | FAILED | OTROS`.

### Código de salida
Por defecto, pytest ejecuta todos los tests seleccionados aunque alguno falle. Al finalizar, genera el informe y devuelve un código distinto de cero si hubo fallos, por lo que CI también puede detectarlos. Las opciones `-x` y `--maxfail` detienen la ejecución antes de completar todos los tests.

### Interpretar fallos habituales
| Test fallido | Causa |
|---|---|
| `test_provider_model_resolved` | Variable de modelo del proveedor activa vacía y sin modelo predeterminado. |
| `test_dependency_installed[...]` | Falta una dependencia o su versión es inferior a la mínima: `pip install -e .[dev]`. |
| `test_python_version` | Python inferior al exigido en `requires-python`. |
| `test_langsmith_key_required_when_tracing` | `LANGSMITH_TRACING=true` sin `LANGSMITH_API_KEY`. |
| `test_llm_responds` / `test_agent_uses_time_tool` | Clave incorrecta, modelo no disponible o sin red/proxy. |

## 4. Migrar a otro equipo y ejecutar

### Qué copiar
Copia la carpeta del proyecto **sin** `.venv/`, `.env`, `__pycache__/` ni `*.egg-info/`. El entorno virtual no es portable y `.env` contiene secretos. Lo más limpio es usar git (`.gitignore` ya los excluye).

### Requisitos en el equipo destino
- Python 3.11 o superior (`python --version`).
- Acceso a internet para instalar paquetes y llamar a la API del LLM.
- Una clave de API del proveedor (por defecto OpenAI).

### Pasos (Windows PowerShell)
```powershell
cd <ruta>\01_Template
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e .[dev]
copy .env.example .env
# edita .env: elige LLM_PROVIDER y rellena su clave (OPENAI_API_KEY, XAI_API_KEY o GROQ_API_KEY)
python -m agentic.main
```

Si PowerShell bloquea la activación del entorno:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### Pasos (Linux / macOS)
```bash
cd <ruta>/01_Template
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python -m agentic.main
```

### Variables de entorno (`.env`)
| Variable | Descripción | Por defecto |
|---|---|---|
| `LLM_PROVIDER` | Proveedor activo: `openai`, `xai` o `groq` | `openai` |
| `OPENAI_API_KEY` | Clave de OpenAI | obligatoria si el proveedor es `openai` |
| `XAI_API_KEY` | Clave de xAI (Grok) | obligatoria si el proveedor es `xai` |
| `GROQ_API_KEY` | Clave de Groq | obligatoria si el proveedor es `groq` |
| `OPENAI_MODEL` | Modelo opcional de OpenAI | vacío = `gpt-4o-mini` |
| `XAI_MODEL` | Modelo opcional de xAI | vacío = `grok-4` |
| `GROQ_MODEL` | Modelo opcional de Groq | vacío = `openai/gpt-oss-20b` |
| `TEMPERATURE` | Temperatura del modelo | `0` |
| `LANGSMITH_TRACING` / `LANGSMITH_API_KEY` | Trazabilidad opcional con LangSmith | desactivado |

### Verificación
1. `pytest` y revisa el informe: no debe haber `FAILED` (ver sección 4 bis).
2. `python -m agentic.main` y escribe, por ejemplo, "¿qué hora es?". El agente debe invocar la herramienta `get_time`. Para salir, escribe `exit` o deja la línea vacía.
3. Para ver cuándo solicita herramientas y qué resultados reciben, ejecuta `python -m agentic.main --verbose`. Esto muestra eventos del grafo, no razonamientos internos del modelo.
4. Para la demo visual local, instala `pip install -e ".[demo]"` y ejecuta `python -m agentic.web`. La interfaz escucha solo en `localhost`, conserva la conversación en memoria y ofrece un botón para empezar otra.

### Problemas frecuentes
| Síntoma | Causa / solución |
|---|---|
| `ModuleNotFoundError: agentic` | No se instaló con `pip install -e .` o el entorno no está activo. |
| Error de autenticación 401 | Clave vacía o incorrecta para el proveedor activo en `.env`. |
| `.env` no se lee | Comprueba que `.env` esté junto a `pyproject.toml`; `config.py` resuelve esa ruta desde su propia ubicación, no desde el directorio actual. |
| Red corporativa bloquea pip o la API | Configura el proxy (`HTTPS_PROXY`) o un índice interno de pip. |

### Reproducibilidad
`pyproject.toml` fija solo versiones mínimas. Para clonar un entorno exacto, ejecuta `pip freeze > requirements.lock` en el equipo origen e instala con `pip install -r requirements.lock` en el destino.
