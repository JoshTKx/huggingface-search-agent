from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
import os
import re
import json
from search import WebSearchTool
from state import AgentState


web_tool = WebSearchTool()

llm = ChatGoogleGenerativeAI(
    model = "gemini-2.5-flash-lite",
    google_api_key = os.getenv("GOOGLE_API_KEY"),
    temperature = 0.01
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

    try: 
        question = state["question"]
        
        prompt_string ="""
        You are analysing a question to determine what type of information is required, responding with JSON only
    
        Question: {question}
    
        Classify this question:
        - Type: factual/current_events/calculation/comparison
        - Needs Search: true/false (say false only for very basic facts like "capital of france")
        - Prefer wiki: True/False (say False only if question is not factual)
        
        Response JSON Format:
        {{
            "question_type": "factual|current_events|calculation|comparison",
            "needs_search": True|False
            "prefer_wiki: True|False
        }}
        
        Return only JSON, no other text"""
        
        prompt = ChatPromptTemplate.from_template(prompt_string)
    
        llm_chain = prompt | llm
    
        try:
            response = llm_chain.invoke({"question": question})
            raw_llm_response = response.content
            print(f"Raw LLM response: {repr(response.content)}")
        except Exception as e:
            print(f"LLM invocation failed: {e}")
            raw_llm_response = ""
        
        
        parsed_data = parse_json_response(raw_llm_response)
    
        state["question_type"] = parsed_data.get("question_type", "unknown")
        state["needs_search"] = parsed_data.get("needs_search", False)
        state["prefer_wiki"] = parsed_data.get("prefer_wiki", True)
        state["current_step"] = "question_analysed"
    
        print(f"=== DEBUGGING QUESTION ===")
        print(f"Question: {question}")
        print()
    
        print("=== STEP 1: ANALYSIS ===")
        print(f"Question type: {state['question_type']}")
        print(f"Needs search: {state['needs_search']}")
        print(f"Prefer wiki: {state['prefer_wiki']}")
        print()

        return state
        
    except Exception as e:
        state["error"] = f"Question analysis failed: {str(e)}"
        state["current_step"] = "error"

        print(f"=== DEBUGGING QUESTION ===")
        print(f"Question: {state['question']}")
        print()

        print("=== STEP 1: ANALYSIS ===")
        
        print(f"Error: {state['error']}")
        print()
        
        return state 
        
def search_needed(state: AgentState) -> str: 
    """Determine if search functionality is required for the given question"""
    needs_search = state.get("needs_search", False)

    if needs_search:
        return "search"
    else:
        return "direct_answer"

def generate_search_query(state: AgentState) -> AgentState:
    """Create a search query for the question"""
    try: 
        question = state.get("question")
        question_type = state.get("question_type")
    
        prompt_string ="""Create an optimal web search query for this question, responding in JSON only
    
        Question: {question}
        Question_type = {question_type}
    
        Rules:
        - Keep query short and specific (<10 words)
        - Use searchable keywords, not question words
        - For current events, include year if relevant
    
        Response JSON Format:
        {{
            "search_query": "your search terms here"
        }}
        """

        prompt = ChatPromptTemplate.from_template(prompt_string)

        llm_chain = prompt | llm

        try:
            response = llm_chain.invoke({"question": question, "question_type": question_type})
            raw_llm_response = response.content
            print(f"Raw LLM response: {repr(response.content)}")
        except Exception as e:
            print(f"LLM invocation failed: {e}")
            raw_llm_response = ""
    
    
        parsed_data = parse_json_response(raw_llm_response)
    
        cleaned_query = web_tool.clean_query(parsed_data.get("search_query", ""))
        state["search_query"] = cleaned_query
        state["current_step"] = "query_generated"

        print("=== STEP 2: SEARCH QUERY ===")
        print(f"Search query: {state['search_query']}")
        print()
        
        return state
        
    except Exception as e:
        state["error"] = f"Query generation failed: {str(e)}"
        state["current_step"] = "error"

        print("=== STEP 2: SEARCH QUERY ===")
        print(f"Error: {state['error']}")
        print()
        
        return state 
        

def web_search(state: AgentState) -> AgentState:
    """Perform a web search using the search query previously generated"""
    try:
        search_query = state.get("search_query", "")
        prefer_wiki = state.get("prefer_wiki", False)
        search_results = web_tool.search(search_query, prefer_wiki)
        search_success = "Search error" not in search_results and len(search_results.strip()) > 10
    
        state["search_results"] = search_results
        state["search_success"] = search_success
        state["current_step"] = "search_completed"


        print("=== STEP 3: WEB SEARCH ===")
        print(f"Search success: {state['search_success']}")
        print(f"Search results (first 1000 chars): {state['search_results'][:1000]}...")
        print()
    
        return state
        
    except Exception as e:
        state["error"] = f"Web search failed: {str(e)}"
        state["current_step"] = "error"

        print("=== STEP 3: WEB SEARCH ===")
        print(f"Error: {state['error']}")
        print()
        
        return state 
    
def generate_answer(state: AgentState) -> AgentState:
    """Generate a final answer using all the information gathered"""
    try:
        question = state.get("question")
        search_results = state.get("search_results", "")
        search_success = state.get("search_success", False)
    
        if search_results and search_success:
            prompt_string = """
            You are a general AI assistant. 
            I will ask you a question, you are to answer using the search_results provided.
    
            Question: {question}
            Search_results: {search_results}

            IMPORTANT: Read through ALL the search results carefully. Look out for specific information.
            
            Think through the problem step by step:
            1. Identify what specific information is being asked for
            2. Look through the search results for relevant data
            3. Count or extract the requested information carefully
            4. Double-check your answer against the search results
            
            Provide ONLY your final answer in the specified format.
            
            Rules:
            - YOUR FINAL ANSWER should be a number OR as few words as possible OR a comma separated list of numbers and/or strings. 
            - If you are asked for a number, don't use comma to write your number neither use units such as $ or percent sign unless specified otherwise. 
            - If you are asked for a string, don't use articles, neither abbreviations (e.g. for cities),and write the digits in plain text unless specified otherwise. 
            - If you are asked for a comma separated list, apply the above rules depending of whether the element to be put in the list is a number or a string.        
            - Do NOT include the question in your response
            - Do NOT format as a conversation
            - Do NOT add prefixes like "Answer:" or "The answer is:"
            
            """
        else:
            prompt_string = """
            You are a general AI assistant. 
            I will ask you a question, you are to answer it based on your knowledge.
    
            Question: {question}
            
            Provide ONLY your final answer in the specified format.
            
            Rules:
            - YOUR FINAL ANSWER should be a number OR as few words as possible OR a comma separated list of numbers and/or strings. 
            - If you are asked for a number, don't use comma to write your number neither use units such as $ or percent sign unless specified otherwise. 
            - If you are asked for a string, don't use articles, neither abbreviations (e.g. for cities),and write the digits in plain text unless specified otherwise. 
            - If you are asked for a comma separated list, apply the above rules depending of whether the element to be put in the list is a number or a string.        
            - Do NOT include the question in your response
            - Do NOT format as a conversation
            - Do NOT add prefixes like "Answer:" or "The answer is:"
            
            """

        prompt = ChatPromptTemplate.from_template(prompt_string)

        llm_chain = prompt | llm 


        
            
        try:
            if search_success and search_results:
                response = llm_chain.invoke({"question": question, "search_results": search_results})
            else:
                response = llm_chain.invoke({"question": question})
                
            raw_llm_response = response.content    
            print(f"Raw LLM response: {repr(response.content)}")
        except Exception as e:
            print(f"LLM invocation failed: {e}")
            raw_llm_response = ""
    
        state["final_answer"] = raw_llm_response.strip()
        state["completed"] = True
        state["current_step"] = "completed"


        print("=== STEP 4: GENERATE ANSWER ===")
        print(f"Final answer: {state['final_answer']}")
        print()
    
        return state
        
    except Exception as e:
        state["error"] = f"Answer generation failed: {str(e)}"
        state["current_step"] = "error"

        print("=== STEP 4: GENERATE ANSWER ===")
        print(f"Error: {state['error']}")
        print()
        
        return state 

    