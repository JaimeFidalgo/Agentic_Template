from typing import Any
from uuid import uuid4

from langchain_core.messages import AIMessage

from agentic.graphs.react import build_graph


def _handle_message(
    graph: Any,
    message: str,
    history: list[dict[str, str]] | None,
    thread_id: str | None,
) -> tuple[list[dict[str, str]], str, str]:
    current_thread_id = thread_id or uuid4().hex
    text = message.strip()
    if not text:
        return history or [], "", current_thread_id

    result = graph.invoke(
        {"messages": [("user", text)]},
        {"configurable": {"thread_id": current_thread_id}},
    )
    response = result["messages"][-1]
    if not isinstance(response, AIMessage):
        raise TypeError("The graph finished without an assistant response.")
    if not isinstance(response.content, str):
        raise TypeError("The demo interface only supports text responses.")

    messages = [
        *(history or []),
        {"role": "user", "content": text},
        {"role": "assistant", "content": response.content},
    ]
    return messages, "", current_thread_id


def _new_conversation() -> tuple[list[dict[str, str]], str, str]:
    return [], "", uuid4().hex


def create_demo():
    import gradio as gr

    graph = build_graph()

    def respond(
        message: str,
        history: list[dict[str, str]] | None,
        thread_id: str | None,
    ) -> tuple[list[dict[str, str]], str, str]:
        return _handle_message(graph, message, history, thread_id)

    with gr.Blocks(title="Demo de agente") as demo:
        gr.Markdown("# Demo de agente\nInterfaz local para probar el asistente.")
        thread_id = gr.State(value=lambda: uuid4().hex)
        chatbot = gr.Chatbot(label="Conversación", height=450)
        message = gr.Textbox(
            label="Mensaje",
            placeholder="Escribe un mensaje y pulsa Enter",
        )
        with gr.Row():
            send = gr.Button("Enviar", variant="primary")
            new_chat = gr.Button("Nueva conversación")

        inputs = [message, chatbot, thread_id]
        outputs = [chatbot, message, thread_id]
        message.submit(respond, inputs=inputs, outputs=outputs)
        send.click(respond, inputs=inputs, outputs=outputs)
        new_chat.click(_new_conversation, outputs=outputs)

    return demo


def main() -> None:
    create_demo().queue().launch(server_name="127.0.0.1", show_error=True, share=False)


if __name__ == "__main__":
    main()
