# Guía rápida de desarrollo

Pasos para empezar a trabajar en el proyecto (PowerShell). Para el detalle de arquitectura, migración y tests, consulta `README_GUIA.md`.

## 1. Ir al directorio del proyecto
Abre PowerShell en la carpeta que contiene `pyproject.toml`. Si necesitas navegar:
```powershell
Set-Location "C:\ruta\al\proyecto"
```

## 2. Activar el entorno virtual
```powershell
.venv\Scripts\Activate.ps1
```
El prompt mostrará `(.venv)`. Si PowerShell bloquea el script, ejecuta una vez:
```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## 3. Instalar o actualizar dependencias
Solo la primera vez, o al cambiar `pyproject.toml`:
```powershell
pip install -e .[dev]
```
`-e` instala en modo editable: los cambios en `src/agentic/` se aplican sin reinstalar.

## 4. Configurar variables de entorno
Solo la primera vez:
```powershell
copy .env.example .env
```
Edita `.env`: elige el proveedor con `LLM_PROVIDER` (`openai`, `xai` o `groq`) y configura la clave y el modelo opcional de ese proveedor. Puedes guardar las claves de varios proveedores y cambiar solo `LLM_PROVIDER`; deja su variable `*_MODEL` vacía para usar el modelo predeterminado. `.env` contiene secretos y no se sube a git.

## 5. Comprobar que todo funciona
```powershell
pytest
```
Revisa el informe (consola y `test_report.txt`). Pytest ejecuta todos los tests seleccionados y devuelve un código distinto de cero al terminar si alguno falla.

Para probar también la conexión real con el LLM (consume API):
```powershell
pytest -m integration
```

## 6. Ejecutar la aplicación
```powershell
python -m agentic.main
```
Escribe un mensaje, por ejemplo "¿qué hora es?". Para salir, escribe `exit` o deja la línea vacía.
Para ver las llamadas y resultados de las herramientas mientras responde:
```powershell
python -m agentic.main --verbose
```

Para abrir la interfaz visual local con Gradio:
```powershell
pip install -e ".[demo]"
python -m agentic.web
```

## Flujo de trabajo habitual
- **Cada sesión:** pasos 1 y 2.
- **Tras cada cambio:** `pytest` y `ruff check src tests`.

| Quiero cambiar... | Dónde |
|---|---|
| Herramientas del agente | `src/agentic/tools/` (registrar en `TOOLS`) |
| Prompt del sistema | `src/agentic/prompts/` |
| Pasos del grafo | `src/agentic/nodes/` |
| Flujo / grafos | `src/agentic/graphs/` |
| Estado compartido | `src/agentic/state.py` |
| Modelo / proveedor LLM | `src/agentic/llm.py` y `src/agentic/config.py` |

## VS Code
Selecciona el intérprete `.venv` con `Ctrl+Shift+P` → "Python: Select Interpreter" para que el editor resuelva los imports y los diagnósticos de Pylance.
