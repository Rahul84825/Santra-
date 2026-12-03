"""AI Provider Abstraction Framework for Santra.
Provides unified interface and provider manager for conversational AI capabilities.
"""

def __getattr__(name: str):
    if name == "BaseAIProvider":
        from core.ai.base_provider import BaseAIProvider
        return BaseAIProvider
    if name == "ProviderManager":
        from core.ai.provider_manager import ProviderManager
        return ProviderManager
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")

__all__ = ["BaseAIProvider", "ProviderManager"]
