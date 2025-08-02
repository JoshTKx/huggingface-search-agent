from typing import TypedDict

class AgentState(TypedDict):
    question: str

    #Analysis
    question_type: str = ""
    search_query: str = ""

    #Results
    search_result: str = ""
    search_success: bool = False

    #Final Output
    final_answer: str = ""

    #Control & Debugging
    current_step: str = ""
    error: str = ""
    completed: bool = False