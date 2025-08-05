from ddgs import DDGS
from langchain_community.document_loaders import WikipediaLoader
from typing import List,Dict 
import re
import time 
import requests



class WebSearchTool:
    def __init__(self, max_results: int = 3):
        self.name = "web_search"
        self.description = "Search the web for current information and facts"
        self.ddgs = DDGS()
        self.max_results = max_results

    
    

    def search(self, query:str, prefer_wiki: bool) -> str:
        """Main search method"""
        try:
            cleaned_query = self.clean_query(query)

            if prefer_wiki:
                return self.wiki_search(cleaned_query)

            else:
                results = list(self.ddgs.text(
                    query = cleaned_query,
                    max_results = self.max_results,
                ))
                formatted_results = self.format_results(results, cleaned_query)
                return formatted_results
            
        except Exception as e:
            return f"Search error: {str(e)}"


    def wiki_search(self, query: str) -> str:
        """Search wikipedia for the query"""
        try:
            search_docs = WikipediaLoader(query = query,
                                          load_max_docs = 2,
                                         doc_content_chars_max=15000
                                         ).load()
            formatted_search_docs = "\n\n---\n\n".join(
                [
                    f'<Document source:{doc.metadata["source"]} page:{doc.metadata.get("page","")}/>\n{self.read_page_content(doc.metadata["source"])}\n</Document>'
                    for doc in search_docs
                ]
            )

            return formatted_search_docs
            
        except Exception as e:
            return f"Wikipedia search error: {str(e)}"
            
    def read_page_content(self, url: str) -> str:
        try:
            # Use requests to get the content with a timeout
            response = requests.get(url, timeout=15)
            
            # Raise an HTTPError if the response was an error
            response.raise_for_status()

            # Format the content in a structured way for the LLM
            formatted_content = (
                f'<Content-Source url="{url}">\n'
                f'{response.text[:15000]}' # Limit the content to prevent context window overflow
                f'\n</Content-Source>'
            )
            return formatted_content
        except requests.exceptions.HTTPError as e:
            return f"Error reading page content: An HTTP error occurred: {e}"
        except requests.exceptions.RequestException as e:
            return f"Error reading page content: A request error occurred: {e}"
        except Exception as e:
            return f"Error reading page content: An unexpected error occurred: {e}"
    
    def clean_query(self, query: str) -> str:
        """Clean and optimise the search query"""
        query = re.sub(r'\s+', ' ', query.strip())

        query = query.replace('"','').replace("'", "")

        if len(query) > 100:
            query = query[:100].rsplit(' ',1)[0]

        return query

    def format_results(self, results: List[Dict], query: str = "") -> str:
        """Format search results optimised for LLM processing"""

        if not results:
                return f"No search results found for query: {query} "
        
        formatted = []

        for i,result in enumerate(results,1):
            title = result.get('title', 'No title')
            snippet = result.get('body', 'No description')
            url = result.get('href', 'No URL')

            if len(snippet.strip()) < 10:
                continue 

            # if len(snippet) > 200:
            #     snippet = snippet[:200] + "..."
            
            formatted.append(f"{title}: {snippet}")
        

        return "\n\n".join(formatted)
        
if __name__ == "__main__":
    # Simple test when file is run directly
    tool = WebSearchTool()
    result = tool.search("capital of France")
    print("Test Result:", result[:200], "...")
        