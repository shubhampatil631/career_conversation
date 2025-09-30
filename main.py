import gradio as gr
from src.chat_agent import Me

if __name__ == "__main__":
    me = Me()
    gr.ChatInterface(me.chat, type="messages").launch()
