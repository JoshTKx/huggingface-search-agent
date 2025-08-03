from langgraph.graph import StateGraph, END
from state import AgentState
from nodes import (
    analyse_question,
    search_needed,
    generate_search_query,
    web_search,
    generate_answer
)

def create_agent():
    """Create and return agent"""

    workflow = StateGraph(AgentState)

    workflow.add_node("analyse", analyse_question)
    workflow.add_node("generate_query", generate_search_query)
    workflow.add_node("web_search", web_search)
    workflow.add_node("answer", generate_answer)

    workflow.add_conditional_edges(
        "analyse",
        search_needed,
        {
            "search": "generate_query",
            "direct_answer": "answer"
        }
    )

    workflow.add_edge("generate_query", "web_search")
    workflow.add_edge("web_search", "answer")

    workflow.add_edge("answer", END)

    workflow.set_entry_point("analyse")

    return workflow.compile()

def run_agent(question:str) -> str:
    """Takes in a question as input and return the final answer"""

    try: 
        agent = create_agent()

        initial_state = {
            "question" = question
        }

        result = agent.invoke(initial_state)

        final_answer = result.get("final_answer", "No answer generated")

        return final_answer
        
    except Exception as e:
        error_msg = f"Agent execution failed: {str(e)}"
        print(error_msg)
        return error_msg
        