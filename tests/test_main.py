from langchain_core.messages import AIMessage, ToolMessage

from agentic.main import main


def test_main_keeps_concise_output(monkeypatch, capsys):
    class FakeGraph:
        def invoke(self, graph_input, config):
            return {"messages": [AIMessage(content="Hello")]}

    monkeypatch.setattr("agentic.main.build_graph", FakeGraph)
    answers = iter(["Hi", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    main([])

    assert capsys.readouterr().out == "agent> Hello\n"


def test_verbose_prints_tool_call_result_and_final_response(monkeypatch, capsys):
    class FakeGraph:
        def stream(self, graph_input, config, *, stream_mode):
            assert stream_mode == "updates"
            assert graph_input == {"messages": [("user", "What time is it?")]}
            yield {
                "agent": {
                    "messages": [
                        AIMessage(
                            content="",
                            tool_calls=[
                                {
                                    "name": "get_time",
                                    "args": {},
                                    "id": "call-1",
                                    "type": "tool_call",
                                }
                            ],
                        )
                    ]
                }
            }
            yield {
                "tools": {
                    "messages": [
                        ToolMessage(
                            content="2026-11-27T12:00:00+00:00",
                            name="get_time",
                            tool_call_id="call-1",
                        )
                    ]
                }
            }
            yield {"agent": {"messages": [AIMessage(content="It is noon UTC.")]}}

    monkeypatch.setattr("agentic.main.build_graph", FakeGraph)
    answers = iter(["What time is it?", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    main(["--verbose"])

    output = capsys.readouterr().out
    assert "[agent] solicita get_time args={}" in output
    assert "[tools] get_time -> 2026-11-27T12:00:00+00:00" in output
    assert "agent> It is noon UTC." in output
