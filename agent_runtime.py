from abc import ABC, abstractmethod
from dolaai.core.models import AgentResult, ReviewContext

class BaseAgent(ABC):
    name = "base"

    @abstractmethod
    async def run(self, context: ReviewContext) -> AgentResult:
        raise NotImplementedError

class AgentRuntime:
    async def execute(self, agent: BaseAgent, context: ReviewContext) -> AgentResult:
        try:
            result = await agent.run(context)
            result.agent = agent.name
            return result
        except Exception as exc:
            return AgentResult(agent=agent.name, status="failed",
                               errors=[f"{type(exc).__name__}: {exc}"])
