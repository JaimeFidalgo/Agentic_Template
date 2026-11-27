from agentic.graphs.react import build_graph


def main() -> None:
    graph = build_graph()
    config = {"configurable": {"thread_id": "cli"}}
    while (text := input("you> ").strip()) not in {"", "exit"}:
        result = graph.invoke({"messages": [("user", text)]}, config)
        print("agent>", result["messages"][-1].content)


if __name__ == "__main__":
    main()
