import logging
import re

import httpx
from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    MetricsCollectedEvent,
    RunContext,
    TurnHandlingOptions,
    cli,
    inference,
    metrics,
    room_io,
)
from livekit.agents.beta import EndCallTool
from livekit.agents.llm import function_tool

from backend_helper import BackendAPIHelper
from exceptions import MenuLookupError, OrderRejected
from models import CartLine, MenuIndex, OrderState
from utility import (
    AGENT_NAME,
    END_CALL_PHRASE,
    LLM_MODEL,
    STT_LANGUAGE,
    STT_MODEL,
    TTS_MODEL,
    TTS_VOICE,
    build_instructions,
)

# uncomment to enable Krisp voice isolation
# from livekit.plugins import krisp

logger = logging.getLogger("fast-foodie-agent")

load_dotenv()


class OrderAgent(Agent):
    def __init__(self, menu: MenuIndex, api: BackendAPIHelper) -> None:
        super().__init__(instructions=build_instructions(menu), tools=[EndCallTool()])
        self.menu = menu
        self.api = api

    async def on_enter(self) -> None:
        self.session.generate_reply(
            instructions=(
                f"Greet the customer, say you are {AGENT_NAME} from {self.menu.restaurant}, "
                "and ask what they would like to order or if they want to change an existing order."
            )
        )

    @function_tool
    async def add_item(
        self,
        context: RunContext[OrderState],
        item_name: str,
        quantity: int = 1,
        size: str | None = None,
        extras: list[str] | None = None,
        leave_out: list[str] | None = None,
        notes: str | None = None,
    ) -> str:
        """Add a menu item to the customer's order.

        Args:
            item_name: Name of the menu item, as on the menu
            quantity: How many of this item, 1 to 20
            size: Size, only for items that come in sizes, for example regular or large
            extras: Extras the customer wants, for example extra cheese
            leave_out: Ingredients to leave out, for example onion
            notes: Any other short request for this item
        """
        if not 1 <= quantity <= 20:
            return "Quantity must be between 1 and 20."
        try:
            item = self.menu.find_item(item_name)
            size_opt = self.menu.find_size(item, size)
            addons = [self.menu.find_addon(e) for e in (extras or [])]
            removals = [self.menu.find_removal(r) for r in (leave_out or [])]
        except MenuLookupError as e:
            return str(e)

        line = CartLine(item, quantity, size_opt, addons, removals, notes)
        context.userdata.cart.add(line)
        return (
            f"Added {line.spoken()} for {line.line_total} rupees. "
            f"Order total so far: {context.userdata.cart.total} rupees."
        )

    @function_tool
    async def remove_item(self, context: RunContext[OrderState], item_name: str) -> str:
        """Remove every line of this item from the order. To change a quantity, use update_item instead.
        IMPORTANT: Before calling this, check if it is the last item. If the cart has only one item,
        do NOT call this tool yet — first warn the customer that their entire order will be cancelled,
        ask them to confirm, and only call this if they say yes.

        Args:
            item_name: Name of the menu item to remove
        """
        try:
            item = self.menu.find_item(item_name)
        except MenuLookupError as e:
            return str(e)

        cart = context.userdata.cart
        ud = context.userdata

        # Check if this is the only item — removing it empties the order
        matching_lines = [l for l in cart.lines if l.item["id"] == item["id"]]
        if matching_lines and len(cart.lines) == len(matching_lines):
            # All lines belong to this item — removing will empty the cart
            if ud.existing_order_id:
                return (
                    f"WARNING: {item['name']} is the only item in order #{ud.existing_order_id}. "
                    f"Removing it will cancel the entire order. "
                    f"Tell the customer this and ask them to confirm before proceeding. "
                    f"If they confirm, call cancel_existing_order instead."
                )
            else:
                return (
                    f"WARNING: {item['name']} is the only item in the cart. "
                    f"Removing it will empty the order completely. "
                    f"Tell the customer this and ask if they still want to remove it."
                )

        removed = cart.remove_item(item["id"])
        if not removed:
            return f"{item['name']} is not in the order."
        return f"Removed {item['name']}. Order total now: {cart.total} rupees."

    @function_tool
    async def update_item(
        self,
        context: RunContext[OrderState],
        item_name: str,
        quantity: int,
        size: str | None = None,
    ) -> str:
        """Change the quantity of an item that is already in the order.

        Args:
            item_name: Name of the menu item already in the order
            quantity: The new total quantity for that item, 1 to 20
            size: Size of the line to change, only needed if the item is in the order in more than one size
        """
        if not 1 <= quantity <= 20:
            return (
                "Quantity must be between 1 and 20. To drop the item, use remove_item."
            )
        try:
            item = self.menu.find_item(item_name)
        except MenuLookupError as e:
            return str(e)

        cart = context.userdata.cart
        lines = [l for l in cart.lines if l.item["id"] == item["id"]]
        if not lines:
            return f"{item['name']} is not in the order. Use add_item to add it."
        if size:
            lines = [
                l
                for l in lines
                if l.size and l.size["name"].lower() == size.strip().lower()
            ]
            if not lines:
                return f"There is no {size} {item['name']} in the order."
        if len(lines) > 1:
            options = "; ".join(l.spoken() for l in lines)
            return f"The order has more than one {item['name']} line: {options}. Ask the customer which one to change."

        lines[0].quantity = quantity
        return (
            f"Updated to {lines[0].spoken()} for {lines[0].line_total} rupees. "
            f"Order total now: {cart.total} rupees."
        )

    @function_tool
    async def lookup_order(
        self, context: RunContext[OrderState], order_number: int
    ) -> str:
        """Fetch an existing order from the database by its order number. If it is still pending,
        its items are loaded into the cart so they can be changed with add_item, update_item and remove_item.

        Args:
            order_number: The order number the customer gives
        """
        try:
            order = await self.api.get_order(order_number)
        except httpx.HTTPError:
            logger.exception("get_order API failed")
            return "There was a system problem looking up the order. Apologise and offer to try again."

        if order is None:
            return f"No order with number {order_number} was found. Ask the customer to check the number."
        status = order["status"]
        if status == "cancelled":
            return f"Order #{order_number} was cancelled and cannot be changed. Offer to take a new order."
        if status != "pending":
            return (
                f"Order #{order_number} is {status.replace('_', ' ')} and can no longer be changed. "
                "Explain politely and offer to take a brand new order."
            )

        lines, skipped = [], []
        for row in order["items"]:
            try:
                lines.append(self.menu.line_from_db(row))
            except MenuLookupError as e:
                skipped.append(str(e))

        context.userdata.load_existing(order["id"], lines)
        logger.info("loaded order %s into cart (%d lines)", order["id"], len(lines))

        msg = (
            f"Order #{order['id']} for {order['customer_name']} ({order['order_type']}) is pending and is now in the cart. "
            f"Current order: {context.userdata.cart.summary()} "
        )
        if skipped:
            msg += (
                "These items could not be loaded and will be dropped if the order is saved: "
                + " ".join(skipped)
                + " Tell the customer. "
            )
        msg += "Read the order to the customer and ask what they want to change."
        return msg

    @function_tool
    async def save_order_changes(self, context: RunContext[OrderState]) -> str:
        """Save the changed cart back to the existing order loaded with lookup_order.
        Only call after reading the updated summary and the customer explicitly said yes.
        """
        ud = context.userdata
        if ud.existing_order_id is None:
            return "No existing order is loaded. For a new order use confirm_order."
        if not ud.cart.lines:
            return "The order is empty. Ask whether they want to cancel the whole order with cancel_existing_order."

        order_id = ud.existing_order_id
        try:
            order = await self.api.update_order_items(order_id, ud.cart.payload_items())
        except OrderRejected as e:
            logger.warning("update order %s rejected: %s", order_id, e)
            return (
                f"The changes could not be saved: {e}. If the order is no longer pending, "
                "explain it is already being prepared and offer a new order."
            )
        except httpx.HTTPError:
            logger.exception("update_order API failed")
            return "There was a system problem and the changes were not saved. Apologise and offer to try again."

        ud.reset()
        logger.info("order %s updated, total %s", order_id, order["total"])
        return (
            f"Order #{order_id} updated. New total {order['total']} rupees. "
            f'Tell the customer, then you MUST say "{END_CALL_PHRASE}" before calling the end call tool.'
        )

    @function_tool
    async def get_order_summary(self, context: RunContext[OrderState]) -> str:
        """Get the current order with the total. Use it before reading the order back to the customer."""
        return context.userdata.cart.summary()

    @function_tool
    async def confirm_order(
        self,
        context: RunContext[OrderState],
        customer_name: str,
        phone: str,
        order_type: str,
        address: str | None = None,
    ) -> str:
        """Place the order. Only call after the customer confirmed the summary and gave their details.

        Args:
            customer_name: Customer's name
            phone: Customer's phone number
            order_type: Either pickup or delivery
            address: Delivery address, required for delivery
        """
        if context.userdata.existing_order_id is not None:
            return (
                f"You are modifying existing order #{context.userdata.existing_order_id}. "
                "Do not use confirm_order; call save_order_changes instead."
            )
        cart = context.userdata.cart
        if not cart.lines:
            return "The order is empty. Ask what the customer would like first."
        order_type = order_type.strip().lower()
        if order_type not in ("pickup", "delivery"):
            return "Order type must be pickup or delivery. Ask the customer."
        if order_type == "delivery" and not address:
            return "A delivery address is needed. Ask the customer for it."
        digits = re.sub(r"[^\d+]", "", phone)
        if len(digits) < 7:
            return "That phone number looks too short. Ask the customer to repeat it."

        payload = {
            "customer_name": customer_name.strip(),
            "phone": digits,
            "order_type": order_type,
            "address": address,
            "items": cart.payload_items(),
        }
        try:
            order = await self.api.create_order(payload)
        except OrderRejected as e:
            logger.warning("order rejected: %s", e)
            return f"The order could not be placed: {e}. Sort it out with the customer."
        except httpx.HTTPError:
            logger.exception("order API failed")
            return "There was a system problem and the order was not placed. Apologise and offer to try again."

        cart.clear()
        logger.info("order %s placed, total %s", order["id"], order["total"])
        return (
            f"Order placed. Order number {order['id']}, total {order['total']} rupees, "
            f'{order_type}. Tell the customer, then you MUST say "{END_CALL_PHRASE}" before calling the end call tool.'
        )

    @function_tool
    async def cancel_existing_order(
        self,
        context: RunContext[OrderState],
    ) -> str:
        """Cancel the entire existing order that was loaded via lookup_order.
        Only call this AFTER the customer has explicitly confirmed they want to cancel the whole order.
        This is used when the customer wants to remove the last remaining item (which would empty the order).
        """
        ud = context.userdata
        if ud.existing_order_id is None:
            return "No existing order is loaded. Use lookup_order first."

        order_id = ud.existing_order_id
        try:
            await self.api.cancel_order(order_id)
        except OrderRejected as e:
            logger.warning("cancel order rejected: %s", e)
            return f"Could not cancel order #{order_id}: {e}. Tell the customer."
        except httpx.HTTPError:
            logger.exception("cancel_order API failed")
            return "There was a system problem. The order was not cancelled. Apologise and try again."

        ud.reset()
        logger.info("order %s cancelled by customer via agent", order_id)
        return (
            f"Order #{order_id} has been cancelled. "
            f"Tell the customer it is cancelled, apologise for the inconvenience, and end the call."
        )


server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    ctx.log_context_fields = {"room": ctx.room.name}

    api = BackendAPIHelper()
    ctx.add_shutdown_callback(api.aclose)
    menu = MenuIndex(await api.get_menu())

    session: AgentSession[OrderState] = AgentSession(
        userdata=OrderState(),
        stt=inference.STT(STT_MODEL, language=STT_LANGUAGE),
        llm=inference.LLM(LLM_MODEL),
        tts=inference.TTS(TTS_MODEL, voice=TTS_VOICE),
        turn_handling=TurnHandlingOptions(
            interruption={
                "resume_false_interruption": True,
                "false_interruption_timeout": 1.0,
            },
            preemptive_generation={"enabled": True, "max_retries": 3},
        ),
        aec_warmup_duration=3.0,
        tts_text_transforms=["filter_emoji", "filter_markdown"],
        # menu item names help the STT hear "zinger" and "seekh" correctly
        stt_context_options={
            "keyterms": menu.item_names(),
            "keyterm_detection": {"enabled": True, "turn_interval": 1},
        },
    )

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent) -> None:
        if ev.metrics.type == "stt_metrics":
            return
        metrics.log_metrics(ev.metrics)

    async def log_usage():
        logger.info(f"Usage: {session.usage}")

    ctx.add_shutdown_callback(log_usage)

    await session.start(
        agent=OrderAgent(menu, api),
        room=ctx.room,
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                # noise_cancellation=krisp.KrispVivaFilterFrameProcessor()
            ),
        ),
    )


if __name__ == "__main__":
    cli.run_app(server)
