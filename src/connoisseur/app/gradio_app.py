from __future__ import annotations

import gradio as gr

from connoisseur.agents.graph import format_recommendation_markdown, run_recommendation
from connoisseur.config import ensure_dirs
from connoisseur.mcp.client import MCPAskClient


def run_recommend(user_input: str) -> str:
    if not user_input.strip():
        return "Enter preferences or visit history."
    try:
        state = run_recommendation(user_input)
        return format_recommendation_markdown(state)
    except Exception as exc:
        return f"Error: {exc}"


async def run_ask(message: str, history: list, client: MCPAskClient) -> tuple[list, MCPAskClient]:
    if client is None:
        client = MCPAskClient()
    if not message.strip():
        return history, client
    history = history + [{"role": "user", "content": message}]
    try:
        reply = await client.ask(message, history[:-1])
    except Exception as exc:
        reply = f"Error: {exc}"
    history = history + [{"role": "assistant", "content": reply}]
    return history, client


def build_ui() -> gr.Blocks:
    ensure_dirs()
    with gr.Blocks(title="Connoisseur") as demo:
        gr.Markdown("# Connoisseur")
        with gr.Tab("Recommend"):
            rec_in = gr.Textbox(
                label="Preferences / history",
                lines=8,
                placeholder="Favorite cuisines, dietary needs, occasions...",
            )
            rec_out = gr.Markdown()
            rec_btn = gr.Button("Recommend")
            rec_btn.click(run_recommend, rec_in, rec_out)
        with gr.Tab("Ask"):
            ask_client = gr.State(MCPAskClient())
            chat = gr.Chatbot()
            ask_in = gr.Textbox(label="Message")
            with gr.Row():
                send = gr.Button("Send")
                reset = gr.Button("Reset")
            async def _send(msg, hist, client):
                hist, client = await run_ask(msg, hist, client)
                return hist, client, ""
            send.click(_send, [ask_in, chat, ask_client], [chat, ask_client, ask_in])
            ask_in.submit(_send, [ask_in, chat, ask_client], [chat, ask_client, ask_in])
            reset.click(lambda: ([], MCPAskClient()), None, [chat, ask_client])
    return demo


def main() -> None:
    build_ui().launch()


if __name__ == "__main__":
    main()