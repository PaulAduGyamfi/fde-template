# Example business logic for the agent. Replace it with your own.

ORDERS = {"A100": "shipped, arriving Friday", "A200": "delayed, waiting for stock"}


def order_status(order_id: str) -> str:
    status = ORDERS.get(order_id.strip().upper())
    return status or f"There is no order {order_id}."
