from duckduckgo_search import DDGS
from typing import List,Dict 
import re
import time 

class WebSearchTool:
    def __init__(self, max_results: int = 5):
        self.name = "web_search"
        self.description = "Search the web for current information and facts"
        self.ddgs = DDGS()
        self.max_results = max_results

    def search(self, query:str) -> str:

        try:
            cleaned_query = self.clean_query(query)
    
            results = list(self.ddgs.text(
                keywords = cleaned_query,
                max_results = self.max_results,
            ))
           
            if not results:
                return f"No search results found for query"

            formatted_results = self.formatted_results(results)
            return formatted_results
            
        except Exception as e:
            return f"Search error: {str(e)}"
            
    def clean_query(self, query: str) -> str:
        query = re.sub(r'\s+', ' ', query.strip())

        query = query.replace('"','').replace("'", "")

        if len(query) > 100:
            query = query[:100].rsplit(' ',1)[0]

        return query

    def format_results(self, results: List[Dict]) -> str:
        formatted = []

        for i,result in enumerate(results,1):
            title = result.get('title', 'No title')
            snippet = result.get('body', 'No description')
            url = result.get('href', 'No URL')

            if len(snippet) > 200:
                snippet = snippet[:200] + "..."
                formatted.append(f"{i}. **{title}**\n{snippet}\nSource: {url}\n")

        return "\n".join(formatted)
        
        
        