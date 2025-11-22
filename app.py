import gradio as gr
from agents.parent_agent import TourismOrchestrator

orchestrator = TourismOrchestrator()

def chat_with_agents(message: str, history):
    try:
        response = orchestrator.handle_user_query(message)
    except Exception as exc:
        print(f"[ERROR] {exc}")
        response = (
            "Oops, something went wrong while talking to the tourism agents. "
            "Please try again in a moment."
        )
    return response

demo = gr.ChatInterface(
    fn=chat_with_agents,
    title="Multi-Agent Tourism Planner"
)

if __name__ == "__main__":
    demo.launch()
