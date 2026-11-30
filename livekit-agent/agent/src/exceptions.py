"""Exceptions shared across the agent. Messages are written for the LLM, which relays them to the customer."""


class MenuLookupError(Exception):
    """A menu item, size, extra or ingredient could not be found or used."""


class OrderRejected(Exception):
    """The API refused the order (400/422). Message is safe to relay to the customer."""
