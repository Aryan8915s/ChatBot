from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
# from langchain_community.llms import Ollama
from langchain_openai import ChatOpenAI
import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()
os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_TRACING_V2"] = "true"

# Prompt Template
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant. Use previous conversation history to answer."),
        ("user", "Conversation so far:\n{history}\n\nUser Question: {question}")
    ]
)

# Streamlit UI
st.title("RocketBOT!!!")

# Initialize hidden history
if "history" not in st.session_state:
    st.session_state.history = []   # Stored but NOT shown

input_text = st.text_input("Ask anything:")

# send = st.button("Send")

# LLM setup
llm = ChatOpenAI(
    model="nvidia/nemotron-3.5-lightning:free",
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
)
output_parser = StrOutputParser()
chain = prompt | llm | output_parser

def format_history(history):
    """Convert history list to a readable text block."""
    lines = []
    for role, text in history:
        label = "User" if role == "user" else "Assistant"
        lines.append(f"{label}: {text}")
    return "\n".join(lines)

# When user sends a message
# if send and input_text:
if input_text:
    # Save new user message
    st.session_state.history.append(("user", input_text))

    # Build history string
    history_text = format_history(st.session_state.history)

    # Generate LLM response
    try:
        with st.spinner("Thinking..."):
            response = chain.invoke({
                "history": history_text,
                "question": input_text
        })
            
    except Exception as e:
        st.session_state.history.pop()
        st.error(f"LLM request failed: {e}")
        st.stop() 

    # Save assistant reply
    st.session_state.history.append(("assistant", response))

    # Show ONLY the latest response
    st.subheader("Assistant:")
    st.write(response)
