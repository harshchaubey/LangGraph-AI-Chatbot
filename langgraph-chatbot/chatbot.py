"""
LangGraph Chatbot Backend

This module defines the LangGraph workflow that connects user messages
to Google's Gemini Flash model and remembers conversation history using
an in-memory checkpointer.

Workflow:
    START -> chatbot_node -> END
"""

import os
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, MessagesState, StateGraph

# Load environment variables (including GOOGLE_API_KEY) from the .env file.
load_dotenv()

# Gemini Flash model name.
# You can change this to another active Gemini model if needed.
MODEL_NAME = "gemini-3.8-flash"

# ---------------------------------------------------------------------------
# 1. Initialize the Gemini Chat Model
# ---------------------------------------------------------------------------
# Check that GOOGLE_API_KEY is available before creating the model.
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key or api_key == "your_api_key":
    raise ValueError(
        "Missing GOOGLE_API_KEY. Please add your Gemini API key to the .env file."
    )

llm = ChatGoogleGenerativeAI(
    model=MODEL_NAME,
    google_api_key=api_key,
    temperature=0.7,
)


# ---------------------------------------------------------------------------
# 2. Define the Chatbot Node
# ---------------------------------------------------------------------------
# In LangGraph, a node is simply a Python function that receives the current
# graph state and returns an update to that state.
#
# MessagesState is a built-in state schema that holds a `messages` list.
# It automatically appends new messages instead of overwriting old ones.
def chatbot_node(state: MessagesState) -> dict:
    """Call Gemini with the full conversation history and return its reply."""
    response = llm.invoke(state["messages"])
    return {"messages": [response]}


# ---------------------------------------------------------------------------
# 3. Build and Compile the LangGraph Workflow
# ---------------------------------------------------------------------------
def build_graph():
    """Create the StateGraph, attach memory, and compile it."""
    # Create a new graph using MessagesState to track chat messages.
    graph_builder = StateGraph(MessagesState)

    # Add our single chatbot node to the graph.
    graph_builder.add_node("chatbot", chatbot_node)

    # Define the flow: START -> chatbot -> END
    graph_builder.add_edge(START, "chatbot")
    graph_builder.add_edge("chatbot", END)

    # InMemorySaver stores conversation state in RAM, keyed by thread_id.
    # Note: Memory resets if the Python process restarts.
    memory = InMemorySaver()

    # Compile the graph with the checkpointer so it remembers past messages.
    return graph_builder.compile(checkpointer=memory)


# Compile the graph once so the Streamlit app can reuse it across reruns.
chat_graph = build_graph()


# ---------------------------------------------------------------------------
# 4. Helper Function to Send a Message
# ---------------------------------------------------------------------------
def get_bot_response(user_message: str, thread_id: str) -> str:
    """
    Send a user message to the LangGraph chatbot and return the AI's reply.

    Passing the same `thread_id` lets InMemorySaver load the previous
    conversation messages automatically.
    """
    config = {"configurable": {"thread_id": thread_id}}

    try:
        # Invoke the graph with the new user message.
        result = chat_graph.invoke(
            {"messages": [HumanMessage(content=user_message)]},
            config=config,
        )

        # The latest message in state["messages"] is Gemini's reply.
        ai_message = result["messages"][-1]

        # Ensure the reply is always a plain string for the UI.
        if isinstance(ai_message.content, str):
            return ai_message.content

        # Handle structured content blocks if returned by the model.
        return "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in ai_message.content
        )

    except Exception as error:
        raise RuntimeError(f"Failed to get a response from Gemini: {error}") from error
