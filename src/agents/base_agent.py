"""Base agent class for all specialized agents."""

from typing import Dict, Any, List, Optional
import google.generativeai as genai
import logging
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Base class for all agents."""

    def __init__(
        self,
        name: str,
        model_name: str,
        api_key: str,
        temperature: float = 0.7,
        system_instruction: Optional[str] = None
    ):
        """
        Initialize the base agent.

        Args:
            name: Agent name
            model_name: Gemini model to use
            api_key: Google API key
            temperature: Model temperature
            system_instruction: System instruction for the agent
        """
        self.name = name
        self.model_name = model_name
        self.temperature = temperature
        self.system_instruction = system_instruction or self.get_default_system_instruction()

        # Configure Gemini
        genai.configure(api_key=api_key)

        # Initialize model
        self.model = genai.GenerativeModel(
            model_name=model_name,
            generation_config={
                "temperature": temperature,
                "top_p": 0.95,
                "top_k": 64,
                "max_output_tokens": 8192,
            },
            system_instruction=self.system_instruction
        )

        logger.info(f"Initialized {self.name} agent with model {model_name}")

    @abstractmethod
    def get_default_system_instruction(self) -> str:
        """Get the default system instruction for this agent."""
        pass

    @abstractmethod
    def process(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a task.

        Args:
            task: Task description
            context: Optional context dictionary

        Returns:
            Dictionary with results
        """
        pass

    def generate_response(self, prompt: str, context: Optional[str] = None) -> str:
        """
        Generate a response using the model.

        Args:
            prompt: The prompt to send
            context: Optional context to prepend

        Returns:
            Generated response text
        """
        try:
            full_prompt = prompt
            if context:
                full_prompt = f"{context}\n\n{prompt}"

            response = self.model.generate_content(full_prompt)
            return response.text

        except Exception as e:
            logger.error(f"{self.name} generation failed: {e}")
            raise

    def chat(self, messages: List[Dict[str, str]]) -> str:
        """
        Have a chat conversation.

        Args:
            messages: List of message dicts with 'role' and 'content'

        Returns:
            Response text
        """
        try:
            chat = self.model.start_chat(history=[])

            # Add previous messages to history
            for msg in messages[:-1]:
                if msg['role'] == 'user':
                    chat.send_message(msg['content'])

            # Send final message and get response
            response = chat.send_message(messages[-1]['content'])
            return response.text

        except Exception as e:
            logger.error(f"{self.name} chat failed: {e}")
            raise
