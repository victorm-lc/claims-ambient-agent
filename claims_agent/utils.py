"""Utility & helper functions."""

from langchain_core.language_models import BaseChatModel
from langchain.chat_models import init_chat_model


def load_chat_model(fully_specified_name: str) -> BaseChatModel:
    """Load a chat model from a fully specified name.

    Args:
        fully_specified_name (str): String in the format 'provider/model'.
        
    Returns:
        BaseChatModel: Initialized chat model instance.
        
    Example:
        >>> model = load_chat_model("anthropic/claude-3-haiku-20240307")
        >>> model = load_chat_model("openai/gpt-4o-mini")
    """
    provider, model = fully_specified_name.split("/", maxsplit=1)
    return init_chat_model(model, model_provider=provider)