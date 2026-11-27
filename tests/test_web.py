import pytest
from langchain_core.messages import AIMessage

from agentic.web import _handle_message


def test_handle_message_uses_thread_and_appends_reply():
    class FakeGraph:
        def invoke(self, graph_input, config):
            assert graph_input == {"messages": [("user", "What time is it?")]}
            assert config == {"configurable": {"thread_id": "demo-session"}}
            return {"messages": [AIMessage(content="It is noon UTC.")]}

    history = [{"role": "user", "content": "Earlier question"}]
    messages, cleared_input, thread_id = _handle_message(
        FakeGraph(), "  What time is it?  ", history, "demo-session"
    )

    assert messages == [
        {"role": "user", "content": "Earlier question"},
        {"role": "user", "content": "What time is it?"},
        {"role": "assistant", "content": "It is noon UTC."},
    ]
    assert cleared_input == ""
    assert thread_id == "demo-session"


def test_create_demo_builds_gradio_blocks():
    gradio = pytest.importorskip("gradio")
    from agentic.web import create_demo

    assert isinstance(create_demo(), gradio.Blocks)
