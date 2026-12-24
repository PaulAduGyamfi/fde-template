from typing import Any

from llmkit import AgentTool
from pydantic import BaseModel, Field

from app.core.orders import order_status

MAX_STEPS = 5


class OrderQuery(BaseModel):
    order_id: str = Field(description="For example A100")


async def look_up_order(args: OrderQuery) -> str:
    return order_status(args.order_id)


# The tools the agent may use. They run without asking anyone, so a tool that sends,
# pays or deletes something must check for approval itself.
TOOLS: list[AgentTool[Any]] = [
    AgentTool(
        name="look_up_order",
        description="Get the status of a customer's order.",
        args=OrderQuery,
        run=look_up_order,
    )
]
