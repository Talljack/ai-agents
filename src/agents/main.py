import os

from dotenv import load_dotenv
from openai import OpenAI
from search import search
from tool import ToolExecutor

load_dotenv()


class HelloAgentsLLM:
    # 初始化agents模型
    def __init__(
        self, model_name: str = None, api_key: str = None, base_url: str = None, timeout: int = None
    ):
        self.model_name = model_name or os.getenv("LLM_MODEL_ID")
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.base_url = base_url or os.getenv("LLM_BASE_URL")
        self.timeout = timeout or os.getenv("LLM_TIMEOUT", 60)

        if not all([self.model_name, self.api_key, self.base_url]):
            raise ValueError("LLM_MODEL_ID, LLM_API_KEY, and LLM_BASE_URL are required")
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url, timeout=self.timeout)

    # 生成回复
    def thinking(self, messages: list[dict[str, any]], temperature: float = 0.5) -> str:
        print(f"🤔 Thinking with model: {self.model_name}")
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature,
                stream=True,
            )
            print("✅ LLM response successfully received")
            collected_chunks = []
            for chunk in response:
                collected_chunks.append(chunk.choices[0].delta.content or "")
            print()
            return "".join(collected_chunks)
        except Exception as e:
            print(f"❌ Error thinking: {e}")
            return None


if __name__ == "__main__":
    llm = HelloAgentsLLM()
    tool_executor = ToolExecutor()
    tool_executor.register_tool("search", "Search the web for the given query", search)
    print(tool_executor.get_all_tools())
    # response = llm.thinking(
    #     [
    #         {"role": "system", "content": "You are a helpful assistant."},
    #         {"role": "user", "content": "Hello, how are you?"},
    #     ]
    # )
    # print(response)
    tool_name = "search"
    response = tool_executor.execute_tool(tool_name, "英伟达最新的GPU型号是什么")
    print(response)
