import re

from search import search
from tool import ToolExecutor

from main import HelloAgentsLLM

REACT_PROMPT_TEMPLATE = """
请注意，你是一个有能力调用外部工具的智能助手。

可用工具如下:
{tools}

请严格按照以下格式进行回应:

Thought: 你的思考过程，用于分析问题、拆解任务和规划下一步行动。
Action: 你决定采取的行动，必须是以下格式之一:
- `{{tool_name}}[{{tool_input}}]`:调用一个可用工具。
- `Finish[最终答案]`:当你认为已经获得最终答案时。
- 当你收集到足够的信息，能够回答用户的最终问题时，你必须在Action:字段后使用 finish(answer="...") 来输出最终答案。

现在，请开始解决以下问题:
Question: {question}
History: {history}
"""


class ReActAgent:
    """
    A ReAct agent that uses the LLM to think and execute tools.
    """

    def __init__(self, llm: HelloAgentsLLM, tool_executor: ToolExecutor, max_steps: int = 5):
        self.llm = llm
        self.tool_executor = tool_executor
        self.max_steps = max_steps
        self.history = []

    def run(self, question: str) -> str:
        """
        Run the agent.
        """
        self.history = []
        current_step = 0
        while current_step < self.max_steps:
            current_step += 1
            print(f"--- 第 {current_step} 步 ---")
            tools = self.tool_executor.get_available_tools()
            print(f"可用的工具: {tools}")
            history = "\n".join(self.history)
            prompt = REACT_PROMPT_TEMPLATE.format(tools=tools, question=question, history=history)
            response = self.llm.thinking([{"role": "system", "content": prompt}])
            # print(f"{response}")
            thought, action = self._parse_output(response)
            if thought:
                print(f"思考: {thought}")
            if not action:
                print("没有Action，继续思考")
                break
            if action.startswith("Finish"):
                final_answer = re.match(r"Finish\[(.*)\]", action).group(1)
                # print(f"最终答案: {final_answer}")
                return final_answer
            tool_name, tool_input = self._parse_action(action)
            if not tool_name or not tool_input:
                print("没有工具名称或工具输入，继续思考")
                continue
            if tool_name:
                print(f"调用工具: {tool_name}")
                observation = self.tool_executor.execute_tool(tool_name, tool_input)
                print(f"工具结果: {observation}")

            self.history.append(f"Action: {action}")
            self.history.append(f"Observation: {observation}")
        print("已达到最大步数，流程终止。")
        return None

    def _parse_output(self, text: str) -> tuple[str, str]:
        """
        Parse the output of the LLM.
        """
        thought_match = re.search(r"Thought: (.*)", text)
        action_match = re.search(r"Action: (.*)", text)

        thought = thought_match.group(1) if thought_match else None
        action = action_match.group(1) if action_match else None
        return thought, action

    def _parse_action(self, action_text: str) -> tuple[str, str]:
        """解析Action字符串，提取工具名称和输入。"""
        match = re.match(r"(\w+)\[(.*)\]", action_text)
        if match:
            return match.group(1), match.group(2)
        return None, None


if __name__ == "__main__":
    llm = HelloAgentsLLM()
    tool_executor = ToolExecutor()
    tool_executor.register_tool("search", "Search the web for the given query", search)
    agent = ReActAgent(llm, tool_executor)
    response = agent.run("帮我想想我周末应该去北京哪里游玩呢？")
    print(response)
