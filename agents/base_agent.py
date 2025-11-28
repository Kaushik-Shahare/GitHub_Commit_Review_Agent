from abc import ABC, abstractmethod
from deepagents import create_deep_agent

class BaseAgent(ABC):
    def __init__(self, name, llm, tools=None):
        self.name = name
        self.tools = tools if tools is not None else []

        self.llm = create_deep_agent(
            tools=self.tools,
            model=llm,
            system_prompt=self.system_prompt()
        )

    @abstractmethod
    def system_prompt(self) -> str:
        """Return the system prompt for the agent."""
        pass

    @abstractmethod
    def format_prompt(self, **kwargs) -> str:
        """Format the prompt with given parameters."""
        pass

    @abstractmethod
    def parse_output(self, response) -> str:
        """Parse the output from the LLM."""
        pass

    def run(self, **kwargs) -> str:
        """Run the agent with the given parameters."""
        prompt = self.format_prompt(**kwargs)
        response = self.llm.invoke({"messages": [{"role": "user", "content": prompt}]})
        return self.parse_output(response['messages'][-1].content)
