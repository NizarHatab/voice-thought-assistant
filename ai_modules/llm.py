# ai_modules/llm.py
from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from enum import Enum

class LLMProvider(Enum):
    OLLAMA = "ollama"           # Local, free, good quality
    OPENAI = "openai"           # Cloud, paid, best quality
    ANTHROPIC = "anthropic"     # Cloud, paid, excellent
    GROQ = "groq"              # Cloud, free tier, very fast
    HUGGINGFACE = "huggingface" # Local, free, varies

class BaseLLM(ABC):
    """Base class for all LLM providers"""
    
    @abstractmethod
    def generate(self, prompt: str, max_tokens: int = 150) -> str:
        """Generate response from prompt"""
        pass
    
    @abstractmethod
    def chat(self, messages: List[Dict[str, str]], max_tokens: int = 150) -> str:
        """Generate response from conversation history"""
        pass

# ============================================================================
# OPTION 1: Ollama (Local, Free, Recommended for Development)
# ============================================================================

class OllamaLLM(BaseLLM):
    """
    Uses Ollama for local LLM inference.
    
    Installation:
    1. Install Ollama: https://ollama.ai
    2. Pull a model: `ollama pull llama3.2`
    3. pip install ollama
    """
    
    def __init__(self, model: str = "llama3.2", base_url: str = "http://localhost:11434"):
        try:
            import ollama
            self.client = ollama.Client(host=base_url)
            self.model = model
            print(f"✅ Ollama LLM initialized with model: {model}")
        except ImportError:
            raise ImportError("Install ollama: pip install ollama")
    
    def generate(self, prompt: str, max_tokens: int = 150) -> str:
        """Generate response from a single prompt"""
        try:
            response = self.client.generate(
                model=self.model,
                prompt=prompt,
                options={
                    "num_predict": max_tokens,
                    "temperature": 0.7,
                }
            )
            return response['response'].strip()
        except Exception as e:
            print(f"[ERROR] Ollama generate: {e}")
            return "I'm having trouble thinking right now. Could you try again?"
    
    def chat(self, messages: List[Dict[str, str]], max_tokens: int = 150) -> str:
        """Generate response from conversation history"""
        try:
            response = self.client.chat(
                model=self.model,
                messages=messages,
                options={
                    "num_predict": max_tokens,
                    "temperature": 0.7,
                }
            )
            return response['message']['content'].strip()
        except Exception as e:
            print(f"[ERROR] Ollama chat: {e}")
            return "I'm having trouble thinking right now. Could you try again?"



# ============================================================================
# Factory Function
# ============================================================================

def create_llm(
    provider: LLMProvider = LLMProvider.OLLAMA,
    model: Optional[str] = None,
    api_key: Optional[str] = None
) -> BaseLLM:
    """
    Factory function to create LLM instance.
    
    Args:
        provider: Which LLM provider to use
        model: Model name (optional, uses default)
        api_key: API key for cloud providers (optional, reads from env)
    
    Returns:
        BaseLLM instance
    
    Examples:
        # Local Ollama
        llm = create_llm(LLMProvider.OLLAMA)
        
        # OpenAI with custom model
        llm = create_llm(LLMProvider.OPENAI, model="gpt-4")
        
        # Groq with API key
        llm = create_llm(LLMProvider.GROQ, api_key="gsk_...")
    """
    
    if provider == LLMProvider.OLLAMA:
        return OllamaLLM(model=model or "llama3.2")
    
    
    else:
        raise ValueError(f"Unsupported provider: {provider}")