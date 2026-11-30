# Agentic template (LangChain + LangGraph)

```
src/agentic/
  config.py    # settings (.env)
  llm.py       # model factory
  state.py     # shared graph state
  prompts/     # system prompts
  tools/       # @tool functions, registered in TOOLS
  nodes/       # graph nodes (one per file)
  graphs/      # graph assembly (react.py = agent <-> tools loop)
  main.py      # CLI entrypoint
  web.py       # optional local Gradio demo
tests/
```

Extending: add tools in `tools/`, nodes in `nodes/`, and compose new graphs in `graphs/` (multi-agent: use subgraphs or supervisor nodes).

Para entender cómo se conectan Python, LangChain y LangGraph en este proyecto, consulta la [guía de arquitectura y desarrollo (PDF)](docs/guia_arquitectura_y_desarrollo.pdf) o su [fuente Markdown](docs/guia_arquitectura_y_desarrollo.md).

## Run

```
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
copy .env.example .env
python -m agentic.main
```

Optional visual demo (Gradio):
```
pip install -e ".[demo]"
python -m agentic.web
```
