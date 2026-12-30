import os 
from typing import Optional
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

class ModelFactory:
    """Factory for Gemini models with automatic fallback between primary and secondary."""

    PRIMARY_MODEL_ENV = "GEMINI_PRIMARY_MODEL"
    SECONDARY_MODEL_ENV = "GEMINI_SECONDARY_MODEL"
    API_KEY_ENV = "GEMINI_API_KEY"

    def __init__(self, temperature: float = 0.7, max_retries: int = 2):
        self.temperature = temperature
        self.max_retries = max_retries
        self.api_key = os.getenv(self.API_KEY_ENV)
        self.primary_model = os.getenv(self.PRIMARY_MODEL_ENV)
        self.secondary_model = os.getenv(self.SECONDARY_MODEL_ENV)

        if not self.api_key:
            raise ValueError(f"Missing {self.API_KEY_ENV} in environment")
        if not self.primary_model:
            raise ValueError(f"Missing {self.PRIMARY_MODEL_ENV} in environment")
        if not self.secondary_model:
            raise ValueError(f"Missing {self.SECONDARY_MODEL_ENV} in environment")
        
        self._current_model: Optional[str] = None
        self._llm: Optional[ChatGoogleGenerativeAI] = None

    def get_llm(self, prefer_primary: bool = True, temperature: Optional[float] = None, model_name: Optional[str] = None, max_tokens: Optional[int] = None) -> ChatGoogleGenerativeAI:
        """Return an LLM instance, trying primary first then secondary on failure.
        
        If model_name is provided, it overrides the default primary/secondary selection.
        """
        if model_name is not None:
            model_name_to_use = model_name
        else:
            model_name_to_use = self.primary_model if prefer_primary else self.secondary_model
        self._current_model = model_name_to_use
        temp = temperature if temperature is not None else self.temperature
        self._llm = self._create_llm(model_name_to_use, temperature=temp, max_tokens=max_tokens)
        return self._llm

    def _create_llm(self, model_name: str, temperature: float = 0.7, max_tokens: Optional[int] = None) -> ChatGoogleGenerativeAI:
        return ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=self.api_key,
            temperature=temperature,
            max_retries=self.max_retries,
            max_output_tokens=max_tokens,
        )

    def get_current_model(self) -> Optional[str]:
        return self._current_model

    def switch_to_secondary(self, temperature: Optional[float] = None, model_name: Optional[str] = None, max_tokens: Optional[int] = None) -> ChatGoogleGenerativeAI:
        """Force switch to the secondary model."""
        return self.get_llm(prefer_primary=False, temperature=temperature, model_name=model_name, max_tokens=max_tokens)


model_factory = ModelFactory()


def get_llm(prefer_primary: bool = True, temperature: Optional[float] = None, model_name: Optional[str] = None, max_tokens: Optional[int] = None) -> ChatGoogleGenerativeAI:
    """Convenience function to get an LLM from the shared factory."""
    return model_factory.get_llm(prefer_primary=prefer_primary, temperature=temperature, model_name=model_name, max_tokens=max_tokens)
