# 工具相关


from collections.abc import Callable


class ToolExecutor:
    """
    Execute a tool with the given parameters.
    """

    def __init__(self):
        self.tools: dict[str, Callable] = {}

    def register_tool(self, tool_name: str, description: str, tool_func: Callable) -> None:
        """
        Register a tool with the given name and function.
        """
        # self.tools[tool_name] = tool_func
        if tool_name in self.tools:
            raise ValueError(f"Tool {tool_name} already registered")
        self.tools[tool_name] = {
            "description": description,
            "func": tool_func,
        }

    def get_tool(self, tool_name: str) -> Callable:
        """
        Get a tool with the given name.
        """
        if tool_name not in self.tools:
            raise ValueError(f"Tool {tool_name} not found")
        return self.tools[tool_name]["func"]

    def get_all_tools(self) -> list[dict]:
        """
        Get a list of available tools.
        """
        return list(self.tools.values())

    def execute_tool(self, tool_name: str, *args, **kwargs) -> str:
        """
        Execute a tool with the given name and arguments.
        """
        if tool_name not in self.tools:
            raise ValueError(f"Tool {tool_name} not found")
        return self.tools[tool_name]["func"](*args, **kwargs)

    def get_available_tools(self) -> list[str]:
        """
        Get a list of available tools.
        """
        return "\n".join(
            [f"- {tool_name}: {tool['description']}" for tool_name, tool in self.tools.items()]
        )
