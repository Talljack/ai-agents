import os

from serpapi import SerpApiClient


def search(query: str) -> str:
    """
    Search the web for the given query using the SerpApiClient.
    Args:
        query: The query to search for.
    Returns:
        The search results.
    """
    print(f"🔍 Searching the web for: {query}")
    try:
        api_key = os.getenv("SERPAPI_API_KEY")
        if not api_key:
            raise ValueError("SERPAPI_API_KEY is not set")
        params = {
            "q": query,
            "engine": "google",
            "api_key": api_key,
            "gl": "cn",  # 国家代码
            "hl": "zh-cn",  # 语言代码
        }
        client = SerpApiClient(params)
        response = client.get_dict()
        print("✅ Search results successfully received")
        # find the first result
        if "answer_box_list" in response:
            return "\n".join(response["answer_box_list"])
        elif "answer_box" in response and "answer" in response["answer_box"]:
            return response["answer_box"]["answer"]
        elif "knowledge_graph" in response and "description" in response["knowledge_graph"]:
            return response["knowledge_graph"]["description"]
        elif "organic_results" in response and response["organic_results"]:
            return "\n".join([result["title"] for result in response["organic_results"]])
        else:
            return "No search results found"
    except Exception as e:
        print(f"❌ Error searching the web: {e}")
        return None
