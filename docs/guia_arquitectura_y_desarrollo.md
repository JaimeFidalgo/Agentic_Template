# Entender y ampliar Agentic Template

## Guía práctica de Python, LangChain y LangGraph

**Nivel:** primeros pasos en Python e IA  
**Fecha:** 30 de noviembre de 2026  
**Proyecto de referencia:** Agentic Template

---

## Índice

1. [El mapa general](#1-el-mapa-general)
2. [Un poco de Python aplicado al repositorio](#2-un-poco-de-python-aplicado-al-repositorio)
3. [Qué aporta LangChain](#3-qué-aporta-langchain)
4. [Qué aporta LangGraph](#4-qué-aporta-langgraph)
5. [Un mensaje de principio a fin](#5-un-mensaje-de-principio-a-fin)
6. [Dónde empezar a cambiar el proyecto](#6-dónde-empezar-a-cambiar-el-proyecto)
7. [Cómo se prueba](#7-cómo-se-prueba)
8. [De esta plantilla a un sistema multiagente](#8-de-esta-plantilla-a-un-sistema-multiagente)
9. [Glosario](#9-glosario)

## Para qué sirve esta guía

Esta guía explica cómo se conectan las piezas que ya existen en el repositorio y cómo empezar a modificarlas. No presupone experiencia previa con agentes ni con LangGraph. La idea es seguir una pregunta desde que se escribe hasta que el agente responde, y después relacionar ese recorrido con los archivos.

El proyecto actual es una **plantilla con un agente que puede usar herramientas**. No es todavía un sistema multiagente. Tiene una interfaz de consola, una demo web opcional con Gradio, varios proveedores de modelos y un grafo ReAct construido con LangGraph.

> **Idea central:** LangChain proporciona los componentes del mundo LLM —modelos, mensajes y herramientas—; LangGraph conecta esos componentes en un flujo con estado. Python es el lenguaje que implementa tanto los componentes como el flujo.

## 1. El mapa general

La estructura usa el patrón `src`: el código fuente vive en `src/agentic/`, y `pyproject.toml` le dice a Python y al sistema de empaquetado dónde encontrarlo.

```text
Agentic_Template/
|-- pyproject.toml             dependencias, paquete y configuración de pytest
|-- .env.example               ejemplo de configuración (sin claves reales)
|-- src/
|   `-- agentic/
|       |-- config.py          lectura y resolución de configuración
|       |-- providers.py       proveedores y modelos predeterminados
|       |-- llm.py             fábrica que construye el cliente LLM activo
|       |-- state.py           forma del estado del grafo
|       |-- prompts/
|       |   `-- __init__.py    instrucciones del sistema
|       |-- tools/
|       |   |-- __init__.py   registro de herramientas
|       |   `-- example.py    herramienta get_time
|       |-- nodes/
|       |   `-- agent.py      nodo que llama al modelo
|       |-- graphs/
|       |   `-- react.py      ensamblado y rutas del grafo
|       |-- main.py            interfaz de consola
|       `-- web.py             interfaz web local opcional
|-- tests/                     pruebas unitarias, de entorno e integración
`-- .github/workflows/ci.yml   lint y tests automáticos en GitHub Actions
```

El recorrido principal se puede resumir así:

```text
CLI o Gradio
     |
     v
build_graph() ------------------------------ graphs/react.py
     |
     v
agente (LLM decide qué hacer) -------------- nodes/agent.py
     |
     +-- respuesta final -------------------> vuelve a CLI o Gradio
     |
     `-- solicitud de herramienta
              |
              v
         ToolNode ejecuta TOOLS
              |
              `----------------------------> regresa al agente
```

Las interfaces (`main.py` y `web.py`) recogen y muestran mensajes. No contienen la lógica central del agente: ambas llaman al mismo `build_graph()`.

### Responsabilidad por archivo

| Archivo | Responsabilidad |
|---|---|
| `config.py` | Lee valores de `.env` y del entorno; resuelve el proveedor, la clave y el modelo activo. |
| `providers.py` | Asocia cada proveedor con su cliente de LangChain y un modelo predeterminado. |
| `llm.py` | Comprueba que haya clave para el proveedor elegido y crea el cliente concreto. |
| `state.py` | Define los datos que circulan entre nodos; ahora contiene los mensajes. |
| `prompts/__init__.py` | Define las instrucciones iniciales enviadas al modelo. |
| `tools/` | Implementa las funciones que el modelo puede solicitar. |
| `nodes/agent.py` | Envía el estado conversacional y el prompt al LLM; devuelve su mensaje. |
| `graphs/react.py` | Conecta agente y herramientas, compila el grafo y añade memoria en RAM. |
| `main.py` | Bucle de consola; también puede mostrar eventos con `--verbose`. |
| `web.py` | Construye la demo Gradio y llama al mismo grafo. |

## 2. Un poco de Python aplicado al repositorio

### Paquetes, módulos e imports

Un archivo `.py` es un **módulo**. Una carpeta con módulos relacionados forma un **paquete**. Por ejemplo, `src/agentic/tools/example.py` se importa como `agentic.tools.example`, no como `src.agentic.tools.example`.

La configuración de empaquetado en `pyproject.toml` declara que los paquetes se buscan bajo `src`. Al instalar el proyecto en modo editable:

```powershell
python -m pip install -e ".[dev]"
```

Python puede importar `agentic` sin cambiar el directorio a `src`. `-e` hace que los cambios en el código local se reflejen sin reinstalar el paquete.

Un `__init__.py` marca una carpeta como paquete y puede servir para exponer nombres cómodos. Aquí `tools/__init__.py` importa `get_time` y publica la lista `TOOLS`.

### Funciones y tipos

Una función agrupa instrucciones bajo un nombre. Las anotaciones después de `:` y `->` documentan el tipo esperado:

```python
def ejemplo(texto: str) -> str:
    return texto.upper()
```

Las anotaciones ayudan a quien lee el código y a herramientas como Pylance; Python no las usa por sí solas para validar todos los valores en tiempo de ejecución.

El estado del agente está definido como un `TypedDict`: es un diccionario cuya forma se describe con tipos. En este proyecto tiene una clave, `messages`.

### Decoradores

Un decorador modifica o registra una función. `@tool` de LangChain convierte una función de Python en una herramienta con nombre, esquema de argumentos y descripción:

```python
@tool
def get_time() -> str:
    """Return the current UTC time in ISO format."""
    ...
```

La docstring es importante: el modelo la recibe como explicación de para qué sirve la herramienta.

### Entorno virtual y configuración

Un entorno virtual (`.venv`) mantiene separadas las dependencias de este proyecto. `pyproject.toml` lista las dependencias principales y los extras opcionales:

- Dependencias base: LangChain, conectores OpenAI/xAI/Groq, LangGraph y configuración con Pydantic.
- Extra `dev`: pytest, Ruff y `packaging`.
- Extra `demo`: Gradio.

Las claves viven en `.env`, que no debe subirse al repositorio. `config.py` carga ese archivo desde la raíz del proyecto y `get_settings()` reutiliza una instancia mediante `lru_cache`.

## 3. Qué aporta LangChain

LangChain evita que la aplicación tenga que hablar directamente con la API particular de cada proveedor. El código de la plantilla usa una interfaz común para construir un modelo de chat, enviar mensajes y describir herramientas.

### Fábrica de modelos y proveedores

`providers.py` mantiene una tabla `PROVIDERS`:

| Valor de `LLM_PROVIDER` | Cliente de LangChain | Modelo predeterminado actual |
|---|---|---|
| `openai` | `ChatOpenAI` | `gpt-4o-mini` |
| `xai` | `ChatXAI` | `grok-4` |
| `groq` | `ChatGroq` | `openai/gpt-oss-20b` |

`config.py` lee `LLM_PROVIDER`, la clave específica y el modelo opcional. Si el modelo configurado está vacío, obtiene el predeterminado de la tabla. `llm.py` usa esa información para devolver un modelo compatible con `BaseChatModel`.

Esta separación permite que `agent_node` no tenga que contener condicionales del tipo “si es OpenAI… si es xAI…”. El nodo pide un LLM, y la fábrica selecciona el cliente.

### Mensajes de chat

Las conversaciones de LangChain se representan como mensajes con roles:

- `SystemMessage`: reglas e instrucciones para el comportamiento del agente.
- Mensaje de usuario: la petición.
- `AIMessage`: salida del modelo; puede contener texto o una solicitud de herramienta.
- `ToolMessage`: resultado que devuelve una herramienta ejecutada.

El nodo de agente forma la entrada con el prompt del sistema seguido por el historial de mensajes del estado.

### Herramientas: propuesta y ejecución son pasos distintos

En `agent.py`, `get_llm().bind_tools(TOOLS)` comunica al modelo qué herramientas existen y qué argumentos esperan. Esto **no ejecuta** ninguna herramienta.

El modelo puede devolver un `AIMessage` con una llamada estructurada, por ejemplo “llama a `get_time` con `{}`”. LangGraph dirige esa solicitud al `ToolNode`; este ejecuta la función real y añade un `ToolMessage` con el resultado. Después, el agente recibe ese resultado y decide cómo responder.

Por tanto:

1. LangChain describe y formatea la solicitud de herramienta.
2. El modelo decide si solicita una herramienta.
3. LangGraph enruta la solicitud.
4. `ToolNode` ejecuta la función Python registrada.

Una herramienta no debería depender de que el modelo haga cálculos críticos correctamente. Para cálculos de negocio, conviene ejecutar código determinista y validar sus entradas y salidas.

## 4. Qué aporta LangGraph

LangGraph sirve para expresar el flujo como un **grafo de estados**. Un grafo tiene:

- **Estado:** los datos compartidos por los pasos.
- **Nodos:** funciones o componentes que reciben estado y producen actualizaciones.
- **Aristas:** reglas que dicen qué nodo va después.
- **Compilación:** conversión de la definición en una aplicación ejecutable.

### Estado y reducer

`AgentState` contiene `messages`, anotado con `add_messages`. El reducer indica a LangGraph cómo combinar los mensajes nuevos con el estado existente. Así, los nodos devuelven únicamente lo que han producido, y el grafo actualiza el historial.

En forma simplificada, un nodo recibe:

```python
state = {"messages": [mensaje_1, mensaje_2]}
```

y puede devolver una actualización:

```python
{"messages": [mensaje_nuevo]}
```

El reducer `add_messages` combina esa actualización con la secuencia conversacional.

### Los nodos de este grafo

`graphs/react.py` registra dos nodos:

- `agent`: la función `agent_node`, que llama al LLM.
- `tools`: un `ToolNode` construido con la lista `TOOLS`.

Un nodo no tiene por qué ser un agente. Puede ser un agente, una llamada a una API, una validación, una transformación de datos o una herramienta. En este grafo el nodo `tools` no decide: solo ejecuta las llamadas recibidas.

### Aristas y ciclo ReAct

El grafo declara:

```text
START -> agent
agent -> tools   si el último mensaje pide herramientas
agent -> END     si el modelo terminó de responder
tools -> agent   para que el modelo use el resultado
```

`tools_condition` es la condición que inspecciona el mensaje del agente y elige `tools` o `END`. El ciclo hace posible el patrón ReAct: el modelo razona sobre la tarea, solicita una acción, observa el resultado y continúa.

La aplicación final se crea con `g.compile(...)`. El código normalmente trabaja con el grafo compilado, no con el constructor `StateGraph`.

### Invocar, transmitir y guardar memoria

- `graph.invoke(...)` ejecuta el grafo hasta terminar y devuelve el resultado final.
- `graph.stream(...)` permite recibir actualizaciones durante la ejecución; la CLI usa el modo `updates` para mostrar cuándo se solicitan y ejecutan herramientas.
- `MemorySaver` conserva checkpoints en memoria del proceso, identificados mediante `thread_id`.

La memoria actual no se conserva al cerrar el proceso. La CLI reutiliza el identificador `cli` durante su sesión. Gradio mantiene un identificador por conversación y crea otro al pulsar “Nueva conversación”. Para persistencia entre reinicios hace falta un checkpointer duradero, por ejemplo una solución basada en SQLite o Postgres.

## 5. Un mensaje de principio a fin

Al ejecutar `python -m agentic.main` ocurre lo siguiente:

1. Python ejecuta el módulo `agentic.main`.
2. `main()` llama a `build_graph()` y prepara la configuración con `thread_id="cli"`.
3. La CLI lee texto y construye `{"messages": [("user", texto)]}`.
4. `graph.invoke()` inicia el flujo desde `START`.
5. LangGraph llama a `agent_node` con el estado conversacional.
6. El nodo obtiene el modelo con `get_llm()`, enlaza `TOOLS` y envía el prompt y los mensajes.
7. Si el modelo termina, la ruta va a `END` y la CLI imprime el texto.
8. Si el modelo pide una herramienta, la ruta va a `ToolNode`; su resultado vuelve al historial y el flujo regresa a `agent`.
9. El agente usa el resultado de la herramienta y produce una respuesta final.

La interfaz Gradio sigue casi la misma ruta. `web.py` crea el mismo grafo, recibe el texto desde el navegador y llama a `graph.invoke()` con el identificador de esa conversación. Es una interfaz distinta, no un agente distinto.

### Qué ocurre al preguntar la hora

1. El usuario pregunta “¿Qué hora es ahora en UTC?”.
2. El modelo puede pedir `get_time`.
3. LangGraph pasa la llamada a `ToolNode`.
4. `get_time()` devuelve la fecha y hora UTC en formato ISO.
5. El resultado se incorpora como `ToolMessage`.
6. El agente redacta la respuesta que ve el usuario.

El modelo elige cuándo pedir la herramienta; la función Python es quien obtiene el valor actual.

## 6. Dónde empezar a cambiar el proyecto

### Añadir una herramienta

1. Crea una función en `src/agentic/tools/`, con tipos y una docstring clara.
2. Regístrala en `src/agentic/tools/__init__.py`, dentro de `TOOLS`.
3. Añade una prueba en `tests/` que compruebe el comportamiento de la función.
4. Si el modelo necesita conocer cuándo usarla, mejora el nombre y la docstring y revisa `SYSTEM_PROMPT`.
5. Ejecuta `pytest` y `ruff check src tests`.

El registro en `TOOLS` es lo que hace que la herramienta quede disponible tanto para `bind_tools` como para `ToolNode`.

### Añadir un nodo de proceso

Un nodo es útil cuando quieres separar una responsabilidad: validar una entrada, consultar una fuente, aplicar una regla o transformar datos. Un nodo recibe el estado y devuelve actualizaciones.

Pasos conceptuales:

1. Define la función en `src/agentic/nodes/`.
2. Añade al estado los campos que necesite, si corresponde.
3. Registra el nodo con `g.add_node(...)`.
4. Conéctalo desde otro nodo usando `add_edge` o `add_conditional_edges`.
5. Añade pruebas del resultado y de las rutas que llevan al nodo.

Si un campo es una lista acumulativa, define explícitamente cómo se combina; `messages` usa el reducer `add_messages`.

### Añadir un proveedor

El camino habitual está documentado en `README_GUIA.md`: añadir el cliente, enum, configuración, dependencia, variables en `.env.example` y casos parametrizados en `tests/test_llm.py`. Mantén la selección del proveedor concentrada en `providers.py`, `config.py` y `llm.py`.

### Mejorar el prompt

`SYSTEM_PROMPT` contiene las instrucciones iniciales. Sé concreto sobre:

- qué tareas debe resolver el agente;
- para qué sirve cada herramienta;
- cuándo conviene usarla y cuándo no;
- qué límites debe reconocer;
- el formato de respuesta que esperas.

Los prompts orientan al modelo, pero no son una garantía. Para un comportamiento importante, añade pruebas de casos positivos y negativos y considera validaciones en código.

## 7. Cómo se prueba

Las pruebas rápidas deben ser repetibles y no necesitar claves ni llamadas de red. Las pruebas de integración comprueban el proveedor real, pero pueden consumir API y dependen de la red.

| Grupo | Qué comprueba | Ejecución |
|---|---|---|
| Entorno | Dependencias, versión de Python, configuración y compilación del grafo. | `pytest -m environment` |
| Unitarias | Selección de proveedor, herramienta UTC, CLI y demo; usan dobles de prueba cuando corresponde. | `pytest` |
| Integración | Respuesta real del LLM y uso real de `get_time`. | `pytest -m integration` |

En `pyproject.toml`, `addopts` excluye `integration` por defecto. Por eso `pytest` es la opción normal para desarrollo. La integración con API requiere tener configurado el proveedor y puede generar consumo.

La prueba unitaria de proveedores verifica que se construye el cliente correcto y que recibe la configuración esperada; no demuestra que la clave funcione ni que el modelo siga disponible. La CI de GitHub ejecuta Ruff y tests offline en Python 3.11 y 3.14.

Un ciclo de trabajo para un cambio pequeño:

```text
cambiar un componente
        |
        v
añadir o actualizar su test
        |
        v
pytest
        |
        v
ruff check src tests
        |
        v
probar integración si el cambio depende del proveedor real
```

## 8. De esta plantilla a un sistema multiagente

En un sistema multiagente puede haber agentes especializados, pero no conviene añadir agentes solo por añadirlos. Primero describe el proceso como pasos y define qué estado comparten.

Una posible evolución sería:

```text
START
  |
  v
supervisor / enrutador
  |----------------------|
  v                      v
agente especialista A   agente especialista B
  |                      |
  `----------+-----------'
             v
       revisión / respuesta
             |
             v
            END
```

En LangGraph, cada especialista podría implementarse como un nodo que llama a un modelo, o como un subgrafo completo con su propio estado y ciclo de herramientas. El supervisor decide a qué parte del flujo pasar. Las aristas y el estado hacen explícito el proceso; no se necesita confiar toda la coordinación a una conversación larga y libre del LLM.

Para un sistema actuarial, mantén los cálculos financieros y actuariales en funciones o motores deterministas con pruebas y datos de referencia. Los agentes pueden preparar entradas, escoger herramientas permitidas, explicar resultados y señalar anomalías. Conserva trazabilidad de datos, hipótesis, versiones y resultados, y añade revisión humana para decisiones de impacto.

Antes de crear especialistas, responde:

1. ¿Qué responsabilidad concreta tendrá cada uno?
2. ¿Qué información recibe y qué resultado debe devolver?
3. ¿Cómo se valida ese resultado?
4. ¿Qué pasa si falla, discrepa o necesita aprobación?
5. ¿Puede una función determinista resolverlo mejor que otro LLM?

## 9. Glosario

| Término | Significado en esta plantilla |
|---|---|
| Agente | Lógica que consulta un LLM y puede decidir solicitar herramientas. |
| Nodo | Paso del grafo; puede ser un agente, herramienta, validación o transformación. |
| Grafo | Nodos conectados por rutas que describen el proceso. |
| Estado | Datos compartidos que lleva el grafo entre nodos. |
| Arista | Conexión que determina el siguiente nodo. |
| LLM | Modelo de lenguaje grande que recibe texto/mensajes y produce una salida. |
| Proveedor | Servicio que aloja el modelo, como OpenAI, xAI o Groq. |
| Herramienta | Función que el agente puede solicitar y el programa ejecuta. |
| `ToolCall` | Solicitud estructurada de ejecutar una herramienta; todavía no es su resultado. |
| `ToolMessage` | Mensaje con el resultado de la herramienta ejecutada. |
| Checkpointer | Componente que guarda snapshots del estado para un `thread_id`. |
| `thread_id` | Identificador de una conversación o ejecución con memoria propia. |
| Prueba unitaria | Comprueba una unidad pequeña sin depender del proveedor real. |
| Prueba de integración | Comprueba varias piezas reales juntas, por ejemplo contra la API. |

## Recorrido sugerido para aprender

1. Lee `src/agentic/tools/example.py` y ejecuta la prueba de `get_time`.
2. Sigue cómo `TOOLS` registra esa función.
3. Lee `src/agentic/nodes/agent.py` para ver cómo se llama al LLM.
4. Lee `src/agentic/graphs/react.py` para entender las rutas y el ciclo.
5. Ejecuta la CLI con `--verbose` y observa las actualizaciones.
6. Lee `state.py`, después añade un campo de estado pequeño con su prueba.
7. Solo después, diseña un segundo nodo o un subgrafo.

No es necesario memorizar toda la API de LangChain o LangGraph. Es más útil entender el contrato entre las partes: **qué entra, qué sale, qué estado cambia y qué decide la siguiente ruta**.
