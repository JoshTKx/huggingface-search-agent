def analyse_question(state: AgentState) -> AgentState:
    """Analyse the question and determine the question type"""

    question = state["question"]

    prompt = f"""
    You are analysing a question to determine what type of information is required

    QUESTION: {question}

    """

def generate_search_query(state: AgentState) -> AgentState:

def web_search(state: AgentState) -> AgentState:

def generate_answer(state: AgentState) -> AgentState:

def search_needed(state: AgentState) -> AgentState:
    