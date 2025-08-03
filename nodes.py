from langchain_google_genai import ChatGoogleGenerativeAI
import os
import re



llm = ChatGoogleGenerativeAI(
    model = "gemini-2.5-flash",
    google_api_key = os.getenv("GOOGLE_API_KEY"),
    temperature = 0.1
)

def parse_json_response(response: str) -> dict:
    """Extract and parse JSON from LLM response"""

    try:
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            return json.loads(json_str)
        else:
            print("No JSON found in response")
            return {}
        
    except json.JSONDecodeError as e:
        print(f"JSON parsing failed: {e}")
        return {}
    except Exception as e:
        print(f"Unexpected parsing error: {e}")
        return {}
        

def analyse_question(state: AgentState) -> AgentState:
    """Analyse the question and determine the question type"""

    question = state["question"]

    prompt = f"""
    You are analysing a question to determine what type of information is required, responding with JSON only

    Question: {question}

    Classify this question:
    - Type: factual/current_events/calculation/comparison
    - Needs Search: true/false (say false only for very basic facts like "capital of france")

    Response JSON Format:
    {{
        "question_type": "factual|current_events|calculation|comparison"
        "needs_search": True|False
    }}
    """

    response = llm.invoke(prompt.format(question = question))

    parsed_data = parse_json_response(response)

    state["question_type"] = parsed_data.get("question_type", "unknown")
    state["needs_search"] = parsed_data.get("needs_search", False)
    state["current_step"] = "question_analysed"

    return state

def search_needed(state: AgentState) -> str:    
    needs_search = state.get("needs_search", False)

    if needs_search:
        return "search"
    else:
        return "direct_answer"

def generate_search_query(state: AgentState) -> AgentState:
    question = state.get("question")
    question_type = state.get("question_type")

    prompt = f"""
    
    """

def web_search(state: AgentState) -> AgentState:

def generate_answer(state: AgentState) -> AgentState:


    