import os
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition

#Search
from search_tools import read_tables_from_url,ddgs_search, wiki_search

#Code
#from code_tools import execute_code

tools = [
    read_tables_from_url,
    ddgs_search, 
    wiki_search,
    #execute_code,
    ]


with open("system_prompt.txt", "r", encoding="utf-8") as f:
    system_prompt = f.read()
print(system_prompt)

# System message
sys_msg = SystemMessage(content=system_prompt)

def build_graph():
    
    llm = ChatGoogleGenerativeAI(
        model = "gemini-2.5-flash-lite",
        google_api_key = os.getenv("GOOGLE_API_KEY"),
        temperature = 0.01,
        max_iterations=50
    )

    llm_with_tools = llm.bind_tools(tools)

    def assistant(state: MessagesState):
        """Assistant node with system message"""
        messages = [sys_msg] + state["messages"]
        return {"messages": [llm_with_tools.invoke(messages)]}

    
    builder = StateGraph(MessagesState)
    
    # Add nodes
    builder.add_node("assistant", assistant)
    builder.add_node("tools", ToolNode(tools))
    
    # Add edges
    builder.add_edge(START, "assistant")
    builder.add_conditional_edges(
        "assistant",
        tools_condition,  # This routes to "tools" if LLM wants to use tools, otherwise to END
    )
    builder.add_edge("tools", "assistant")  # After using tools, go back to assistant
    
    # Compile and return graph
    return builder.compile()
    
if __name__ == "__main__":
    question = "When was a picture of St. Thomas Aquinas first added to the Wikipedia page on the Principle of double effect?"
    
    graph = build_graph()
    messages = [HumanMessage(content=question)]
    result = graph.invoke({"messages": messages})
    
    # Print the conversation
    for m in result["messages"]:
        m.pretty_print()