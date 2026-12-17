import asyncio
from dolaai.core.agent_runtime import AgentRuntime, BaseAgent
from dolaai.core.event_bus import EventBus
from dolaai.core.models import ReviewContext, AgentResult

class Orchestrator:
    def __init__(self, agents: list[BaseAgent], bus: EventBus | None = None):
        self.agents = agents
        self.bus = bus or EventBus()
        self.runtime = AgentRuntime()

    async def review(self, context: ReviewContext) -> list[AgentResult]:
        await self.bus.publish("review.started", {
            "repository": context.repository, "pull_number": context.pull_number
        })
        results = await asyncio.gather(
            *(self.runtime.execute(agent, context) for agent in self.agents)
        )
        await self.bus.publish("review.completed", {
            "repository": context.repository, "pull_number": context.pull_number,
            "agent_count": len(results)
        })
        return results
