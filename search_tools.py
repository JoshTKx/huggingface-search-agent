from ddgs import DDGS
from langchain_community.document_loaders import WikipediaLoader
from langchain_core.tools import tool
from typing import List,Dict 
import re
import time 
import requests
import pandas as pd
import requests

@tool
def read_tables_from_url(url: str) -> str:
    """
    Reads all tables from a given URL and formats them into a Markdown string.
    Args:
        url: The URL of the webpage to parse.
    """
    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()

    except requests.exceptions.RequestException as e:
        # Return a clean error message to the LLM
        return f"Error accessing URL: {url}. Reason: {e}"
    
    # Use pandas to read all tables on the page
    try:
        tables = pd.read_html(response.text)
    except Exception as e:
        return f"Error reading tables from URL: {url}. Reason: {e}"
    
    if not tables:
        return f"No tables found on the page at {url}."
        
    formatted_tables = []
    for i, df in enumerate(tables):
        # Convert each table DataFrame to a readable Markdown string
        formatted_tables.append(f"### Table {i+1}\n" + df.to_markdown())
        
    return "\n\n---\n\n".join(formatted_tables)
    
    
@tool
def ddgs_search(query:str) -> str:
    """Search DDGS for a query and return a maximum of 3 results
    
    Args:
        query: The search query
    """

    ddgs_tool = DDGS()
    search_docs = list(ddgs_tool.text(
        query = query,
        max_results = 3,
    ))

    formatted_results = "\n\n---\n\n".join(
        [
            f'<Document source="{doc.get("href","")}" title="{doc.get("title","")}"/>\n{doc.get("body","")}\n</Document>'
            for doc in search_docs
        ]
    )

    print(formatted_results)
    
    return formatted_results

@tool
def wiki_search(query: str) -> str:
    """Search Wikipedia for a query and return a maximum of 2 results
    
    Args:
        query: The search query
    """
    search_docs = WikipediaLoader(query = query,
                                  load_max_docs = 2,
                                 doc_content_chars_max=15000
                                 ).load()
    formatted_search_docs = "\n\n---\n\n".join(
        [
            f'<Document source:{doc.metadata["source"]} page:{doc.metadata.get("page","")}/>\n{doc.page_content}\n</Document>'
            for doc in search_docs
        ]
    )

    print(formatted_search_docs)
    
    return formatted_search_docs
        