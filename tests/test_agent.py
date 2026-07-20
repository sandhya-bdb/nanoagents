from nanoagents import Agent


def mock_llm(prompt: str) -> str:
    """Mock LLM response for unit testing."""
    return """```json
    {
        "thought": "I will calculate the result.",
        "final_answer": "10"
    }
    ```"""


def test_agent_tool_decorator():
    agent = Agent(mock_llm)

    @agent.tool("add")
    def add(a: int, b: int) -> int:
        """Use this tool to add two numbers."""
        return a + b

    assert agent.registry.get("add") is not None


def test_agent_add_tool_method():
    agent = Agent(mock_llm)
    agent.add_tool("multiply", lambda a, b: a * b, "Use this tool to multiply two numbers")
    assert agent.registry.get("multiply") is not None


def test_agent_run():
    agent = Agent(mock_llm)

    @agent.tool("add")
    def add(a: int, b: int) -> int:
        """Use this tool to add two numbers."""
        return a + b

    result = agent.run("Calculate 5 + 5")
    assert result == "10"
