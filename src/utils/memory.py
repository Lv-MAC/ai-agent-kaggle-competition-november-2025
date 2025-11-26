"""Memory system for maintaining context across interactions."""

from typing import List, Dict, Any, Optional
from datetime import datetime
import json
from pathlib import Path


class ConversationMemory:
    """Manages short-term conversation history."""

    def __init__(self, max_tokens: int = 4000):
        self.messages: List[Dict[str, Any]] = []
        self.max_tokens = max_tokens

    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None):
        """Add a message to conversation history."""
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat(),
            "metadata": metadata or {}
        }
        self.messages.append(message)
        self._trim_if_needed()

    def get_history(self, last_n: Optional[int] = None) -> List[Dict[str, Any]]:
        """Get conversation history."""
        if last_n:
            return self.messages[-last_n:]
        return self.messages

    def _trim_if_needed(self):
        """Trim old messages if exceeding max tokens."""
        # Simple approximation: ~4 chars per token
        total_chars = sum(len(m["content"]) for m in self.messages)
        while total_chars > (self.max_tokens * 4) and len(self.messages) > 1:
            removed = self.messages.pop(0)
            total_chars -= len(removed["content"])

    def clear(self):
        """Clear conversation history."""
        self.messages = []


class LongTermMemory:
    """Manages long-term persistent memory."""

    def __init__(self, storage_path: Path):
        self.storage_path = storage_path
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.facts: Dict[str, Any] = {}
        self.sessions: List[Dict[str, Any]] = []
        self._load()

    def _load(self):
        """Load memory from disk."""
        facts_file = self.storage_path / "facts.json"
        sessions_file = self.storage_path / "sessions.json"

        if facts_file.exists():
            with open(facts_file, 'r', encoding='utf-8') as f:
                self.facts = json.load(f)

        if sessions_file.exists():
            with open(sessions_file, 'r', encoding='utf-8') as f:
                self.sessions = json.load(f)

    def _save(self):
        """Save memory to disk."""
        with open(self.storage_path / "facts.json", 'w', encoding='utf-8') as f:
            json.dump(self.facts, f, indent=2)

        with open(self.storage_path / "sessions.json", 'w', encoding='utf-8') as f:
            json.dump(self.sessions, f, indent=2)

    def store_fact(self, key: str, value: Any, category: str = "general"):
        """Store a fact in long-term memory."""
        if category not in self.facts:
            self.facts[category] = {}

        self.facts[category][key] = {
            "value": value,
            "timestamp": datetime.now().isoformat()
        }
        self._save()

    def retrieve_fact(self, key: str, category: str = "general") -> Optional[Any]:
        """Retrieve a fact from long-term memory."""
        if category in self.facts and key in self.facts[category]:
            return self.facts[category][key]["value"]
        return None

    def store_session(self, session_data: Dict[str, Any]):
        """Store a completed session."""
        session_data["timestamp"] = datetime.now().isoformat()
        self.sessions.append(session_data)
        self._save()

    def get_recent_sessions(self, n: int = 5) -> List[Dict[str, Any]]:
        """Get recent sessions."""
        return self.sessions[-n:]


class MemoryManager:
    """Unified memory management system."""

    def __init__(self, storage_path: Path, max_tokens: int = 4000):
        self.conversation = ConversationMemory(max_tokens)
        self.long_term = LongTermMemory(storage_path / "memory")

    def add_interaction(self, user_input: str, agent_response: str, metadata: Optional[Dict] = None):
        """Add a complete interaction to memory."""
        self.conversation.add_message("user", user_input, metadata)
        self.conversation.add_message("assistant", agent_response, metadata)

    def get_context_for_llm(self) -> str:
        """Get formatted context for LLM."""
        history = self.conversation.get_history(last_n=10)

        context_parts = ["# Conversation History"]
        for msg in history:
            context_parts.append(f"{msg['role'].upper()}: {msg['content']}")

        # Add relevant facts
        if self.long_term.facts:
            context_parts.append("\n# Relevant Facts")
            for category, facts in self.long_term.facts.items():
                for key, fact_data in facts.items():
                    context_parts.append(f"- {key}: {fact_data['value']}")

        return "\n".join(context_parts)

    def save_session(self, session_summary: str, results: Dict[str, Any]):
        """Save the current session to long-term memory."""
        session_data = {
            "summary": session_summary,
            "results": results,
            "messages_count": len(self.conversation.messages)
        }
        self.long_term.store_session(session_data)
