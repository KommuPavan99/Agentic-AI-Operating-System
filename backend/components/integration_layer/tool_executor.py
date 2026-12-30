class ToolExecutor:

    def __init__(self, registry):
        self.registry = registry

    def execute_tool(self, tool_name: str, arguments: dict):

        tool = self.registry.get_tool(tool_name)

        if not tool:
            raise ValueError(
                f"Tool '{tool_name}' is not registered."
            )

        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be an object.")

        result = tool.execute(arguments)

        return {
            "tool": tool.name,
            "status": "success",
            "result": result
        }