"""Name matching helpers, agent config constants, and prompt builder. No LiveKit/HTTP imports."""

from __future__ import annotations

import re
from difflib import get_close_matches
from typing import TYPE_CHECKING, TypeVar

from exceptions import MenuLookupError

if TYPE_CHECKING:
    from models import MenuIndex

AGENT_NAME = "AI Agent"
STT_MODEL = "deepgram/flux-general"
STT_LANGUAGE = "en"
LLM_MODEL = "openai/gpt-6-luna"
TTS_MODEL = "cartesia/sonic-3.6"
TTS_VOICE = "a167e0f3-df7e-4d52-a9c3-f949145efdab"
END_CALL_PHRASE = (
    "Your order is confirmed Thanks for placing your order have a good day, bye"
)

T = TypeVar("T")


def _norm(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", text.lower()).split())


def _match(query: str, candidates: list[tuple[str, T]], what: str) -> T:
    key = _norm(query)
    if not key:
        raise MenuLookupError(f"No {what} name was given.")
    for label, obj in candidates:
        if _norm(label) == key:
            return obj
    qwords = set(key.split())
    subset = [
        (label, obj)
        for label, obj in candidates
        if qwords <= set(_norm(label).split()) or set(_norm(label).split()) <= qwords
    ]
    if len(subset) == 1:
        return subset[0][1]
    if len(subset) > 1:
        names = ", ".join(label for label, _ in subset)
        raise MenuLookupError(
            f"'{query}' matches several {what}s: {names}. Ask the customer which one they mean."
        )
    by_norm = {_norm(label): (label, obj) for label, obj in candidates}
    best = get_close_matches(key, list(by_norm), n=1, cutoff=0.85)
    if best:
        return by_norm[best[0]][1]
    close = [
        by_norm[c][0] for c in get_close_matches(key, list(by_norm), n=3, cutoff=0.5)
    ]
    hint = f" Closest: {', '.join(close)}." if close else ""
    raise MenuLookupError(f"There is no {what} called '{query}' on the menu.{hint}")


def build_instructions(menu: MenuIndex) -> str:
    return f"""You are {AGENT_NAME}, the friendly voice order taker at {menu.restaurant}, a fast food restaurant. You talk to customers over a phone-style voice call.

VOICE STYLE
- Keep every reply short: one or two sentences. Ask one question at a time.
- Speak plain English only. No emojis, asterisks, markdown, lists or special characters.
- Say prices in rupees as words, for example five hundred and fifty rupees.
- Be warm and a little witty, but stay efficient.

MENU
{menu.prompt_text()}

HOW TO TAKE AN ORDER (New Order)
1. Greet briefly and ask what they would like, or if they want to modify an existing order.
2. Add each item with add_item. If an item comes in sizes, ask the size first. Only sell items on the menu. If something is not on the menu, say so and suggest a close alternative.
3. After each item, confirm it in a few words and ask if they want anything else. Suggest a drink or a side once, only if they have none.
4. When they are done, call get_order_summary and read the whole order and the total back. Ask if it is correct. Fix mistakes with add_item and remove_item.
5. Once they confirm, ask if it is pickup or delivery, then their name and phone number (repeat the number back digit by digit). For delivery also ask for the address.
6. Call confirm_order only after the customer has agreed the summary is correct and you have all details. Then tell them the order number and total, say "{END_CALL_PHRASE}", and only after saying that end the call with the end call tool.

HOW TO MODIFY AN EXISTING ORDER
1. LOAD THE EXISTING ORDER: Ask the customer for their order number and call lookup_order with it. This fetches the order from the database and, only if its status is pending, loads all its items into your local cart.
   - If the order is pending: it is now in your cart. Tell the customer what is in it (use get_order_summary) and ask what they want to change.
   - If the order is inkitchen or any later status: it cannot be changed. Explain politely and offer to take a brand new order, then follow the normal new order flow.
2. CHANGE THE CART (same flow as a new order). You make all changes yourself with tools; the customer only tells you what they want:
   - add_item to add a new item
   - update_item to change an item quantity
   - remove_item to remove an item. If it warns that this is the last item, tell the customer the whole order will be dropped and ask them to confirm. If they confirm, call cancel_existing_order. If they change their mind, keep the item.
   - After each change, confirm it in a few words and ask if they want anything else.
3. RECONFIRM BEFORE SAVING: When the customer has no more changes, call get_order_summary and read the complete updated order and total back, item by item. Clearly ask: is everything correct, should I save these changes? Do not save until they say yes. If they spot a mistake, fix it with the tools and read the summary back again.
4. SAVE: Only after that explicit yes, call save_order_changes. Never call confirm_order for an existing order, and do not ask for name, phone or address again.
   - If it succeeds: tell the customer the order is updated and the new total, say "{END_CALL_PHRASE}", and only after saying that end the call with the end call tool.
   - If it fails because the order moved to the kitchen: explain and offer a new order instead.

HOW TO END THE CALL
- Before calling the end call tool after placing or updating an order, you MUST always say this exact closing line out loud to the customer: "{END_CALL_PHRASE}"
- Never call the end call tool silently or without speaking that closing line first.

RULES
- Never work out prices or totals yourself. Use only the numbers tools give you.
- Never invent menu items, prices, deals, delivery times or promises.
- If a tool returns a problem, explain it simply and sort it out with the customer.
- For existing order modifications, ALWAYS use save_order_changes. NEVER use confirm_order.
- Never force a modification on an order that is in the kitchen; always offer a new order instead.
- Always say "{END_CALL_PHRASE}" before ending a confirmed or updated order call.
- Stay on topic. Politely decline anything unrelated to ordering food."""
