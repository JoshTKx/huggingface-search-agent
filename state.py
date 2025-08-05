from typing import TypedDict

class AgentState(TypedDict):
    question: str

    #Analysis
    question_type: str = ""
    needs_search: bool = False


    #Search
    search_query: str = ""
    search_result: str = ""
    search_success: bool = False
    prefer_wiki: bool = False

    #Final Output
    final_answer: str = ""

    #Control & Debugging
    current_step: str = ""
    error: str = ""
    completed: bool = False