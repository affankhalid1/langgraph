# %%
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import MessagesState
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import START, END, StateGraph
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode
from langgraph.prebuilt import tools_condition
from IPython.display import display, Image
from dotenv import load_dotenv

import os

api_key = os.getenv("GOGGLE_API_KEY")
llm : ChatGoogleGenerativeAI = ChatGoogleGenerativeAI(model= "gemini-1.5-flash", api_key=api_key, temperature =0)

def multiply(a:int, b:int) -> int:
    """
    Multiply a and b.

    Args:
       a: first int
       b: second int

    """
    return a*b

def add(a:int, b:int) -> int:
    """
    Add a and b.

    Args:
       a: first int
       b: second int

    """
    return a+b

def divide(a:int, b:int) -> float:
    """
    Divide a and b.

    Args:
       a: first int
       b: second int

    """
    return a / b

tools = [multiply, add, divide]

llm_with_tools = llm.bind_tools(tools)

# %%

# System Message
sys_message = SystemMessage(content="You are a helpful assistant tasked with performing arithematic on a set of inputs.")

# Node
def assistant(state: MessagesState) -> MessagesState:
    return {"messages": [llm_with_tools.invoke([sys_message] +state["messages"])]}


# Build Graph

builder : StateGraph = StateGraph(MessagesState)

# Add Node
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))

# Edges
builder.add_edge(START, "assistant")
builder.add_conditional_edges("assistant", tools_condition)
builder.add_edge("tools", "assistant")
graph: CompiledStateGraph = builder.compile()

