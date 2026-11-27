import argparse
import sys
from collections.abc import Iterable, Mapping
from typing import Any

from langchain_core.messages import AIMessage, BaseMessage, ToolMessage

from agentic.graphs.react import build_graph


def _trace_updates(updates: Iterable[Mapping[str, Any]]) -> AIMessage:
    final_response = None
    for update in updates:
        for node, node_update in update.items():
            for message in node_update.get("messages", []):
                if isinstance(message, AIMessage):
                    if message.tool_calls:
                        for call in message.tool_calls:
                            print(f"[{node}] solicita {call['name']} args={call['args']}")
                    else:
                        final_response = message
                elif isinstance(message, ToolMessage):
                    print(f"[{node}] {message.name} -> {message.content}")

    if final_response is None:
        raise RuntimeError("The graph finished without an assistant response.")
    return final_response


def main(argv: list[str] | None = None) -> None:
    reconfigure_stdout = getattr(sys.stdout, "reconfigure", None)
    if reconfigure_stdout is not None:
        reconfigure_stdout(errors="backslashreplace")

    parser = argparse.ArgumentParser(description="Run the agentic assistant.")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="show tool calls and results while the agent runs",
    )
    args = parser.parse_args(argv)

    graph = build_graph()
    config = {"configurable": {"thread_id": "cli"}}
    while (text := input("you> ").strip()) not in {"", "exit"}:
        graph_input = {"messages": [("user", text)]}
        if args.verbose:
            response: BaseMessage = _trace_updates(
                graph.stream(graph_input, config, stream_mode="updates")
            )
        else:
            result = graph.invoke(graph_input, config)
            response = result["messages"][-1]
        print("agent>", response.content)


if __name__ == "__main__":
    main()
