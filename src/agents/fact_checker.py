"""Fact checker agent for validating LLM outputs."""

from typing import Dict, Any, List
import logging
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class FactCheckerAgent(BaseAgent):
    """Agent that validates and scores LLM-generated information."""

    def __init__(self, model_name: str, api_key: str, temperature: float = 0.3):
        super().__init__("FactChecker", model_name, api_key, temperature)

    def get_default_system_instruction(self) -> str:
        return """You are a Critical Fact Checker. Your job is to evaluate information for:
1. Factual accuracy and consistency
2. Confidence level based on specificity and verifiability
3. Potential hallucinations or speculative claims
4. Areas requiring verification with current sources

Be skeptical and identify claims that need fact-checking."""

    def process(self, task: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process validation task."""
        research_content = context.get('research_content', '') if context else task
        topic = context.get('topic', task) if context else task
        return self.validate_research(research_content, topic)

    def validate_research(self, research_content: str, topic: str) -> Dict[str, Any]:
        """Validate research content and return confidence assessment."""

        prompt = f"""Analyze this research output for accuracy and reliability:

TOPIC: {topic}

RESEARCH OUTPUT:
{research_content}

Provide assessment in this format:

CONFIDENCE SCORE: [0-100]
CONFIDENCE LEVEL: [HIGH/MEDIUM/LOW]

VERIFIED CLAIMS:
- [List claims that are well-established facts]

UNCERTAIN CLAIMS:
- [List claims that may be speculative or time-sensitive]

REQUIRES VERIFICATION:
- [List specific claims needing real-time fact-checking]

POTENTIAL ISSUES:
- [Any hallucinations, contradictions, or outdated info]

RECOMMENDATIONS:
- [How to improve reliability]
"""

        response = self.generate_response(prompt)

        # Parse confidence score
        confidence_score = self._extract_confidence_score(response)

        return {
            "success": True,
            "validation_report": response,
            "confidence_score": confidence_score,
            "requires_web_verification": "REQUIRES VERIFICATION:" in response and len(response.split("REQUIRES VERIFICATION:")[1].split("\n\n")[0]) > 50,
            "agent": self.name
        }

    def _extract_confidence_score(self, response: str) -> int:
        """Extract confidence score from response."""
        try:
            if "CONFIDENCE SCORE:" in response:
                score_line = response.split("CONFIDENCE SCORE:")[1].split("\n")[0]
                score = int(''.join(filter(str.isdigit, score_line)))
                return min(100, max(0, score))
        except:
            pass
        return 50  # Default medium confidence

    def cross_reference_claims(self, claim: str, sources: List[str]) -> Dict[str, Any]:
        """Cross-reference a claim against multiple sources."""

        prompt = f"""Cross-reference this claim against the provided sources:

CLAIM: {claim}

SOURCES:
{chr(10).join(f"{i+1}. {source}" for i, source in enumerate(sources))}

Analysis:
1. Is the claim supported by the sources?
2. Are there contradictions?
3. What is the consensus?
4. Confidence level?
"""

        response = self.generate_response(prompt)

        return {
            "success": True,
            "claim": claim,
            "analysis": response,
            "agent": self.name
        }
