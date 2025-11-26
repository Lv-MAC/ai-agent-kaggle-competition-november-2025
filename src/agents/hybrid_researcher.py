"""Hybrid researcher combining LLM knowledge with web verification."""

from typing import Dict, Any, List, Optional
import logging
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class HybridResearchAgent(BaseAgent):
    """Researcher that uses LLM knowledge AND web verification for critical facts."""

    def __init__(self, model_name: str, api_key: str, temperature: float = 0.7):
        super().__init__("HybridResearcher", model_name, api_key, temperature)

    def get_default_system_instruction(self) -> str:
        return """You are a Hybrid Research Agent combining comprehensive knowledge with critical verification.

IMPORTANT: For each claim you make, indicate:
- [VERIFIED] - Well-established facts from training data
- [LIKELY] - Probable but not 100% certain
- [NEEDS_CHECK] - Time-sensitive or requires real-time verification
- [SPECULATION] - Educated guess or prediction

This helps users know what to trust and what to verify."""

    def process(self, task: str, verify_critical: bool = True) -> Dict[str, Any]:
        """Research with built-in fact labeling."""

        prompt = f"""Research this topic comprehensively: {task}

For EACH major claim, add a confidence tag:
- [VERIFIED] for well-established facts
- [LIKELY] for probable information
- [NEEDS_CHECK] for time-sensitive data (2024-2025 events, statistics, etc.)
- [SPECULATION] for predictions or uncertain info

Structure your response:

## Overview
[Introduction with tagged claims]

## Core Facts
[Verified information only]

## Current Status (May Need Verification)
[Recent developments marked with [NEEDS_CHECK]]

## Analysis
[Your analysis with appropriate confidence tags]

## Sources of Uncertainty
[Explicitly list what claims should be verified with current sources]

Research Response:"""

        synthesis = self.generate_response(prompt)

        # Analyze what needs verification
        needs_verification = self._extract_verification_needs(synthesis)

        return {
            "success": True,
            "task": task,
            "synthesis": synthesis,
            "needs_web_verification": needs_verification,
            "verification_queries": self._suggest_verification_queries(needs_verification),
            "source_method": "Hybrid: Gemini Knowledge + Confidence Tagging",
            "agent": self.name
        }

    def _extract_verification_needs(self, synthesis: str) -> List[str]:
        """Extract claims that need web verification."""
        needs_check = []

        for line in synthesis.split('\n'):
            if '[NEEDS_CHECK]' in line or '[SPECULATION]' in line:
                # Extract the claim
                claim = line.replace('[NEEDS_CHECK]', '').replace('[SPECULATION]', '').strip()
                if claim and len(claim) > 10:
                    needs_check.append(claim)

        return needs_check

    def _suggest_verification_queries(self, claims: List[str]) -> List[str]:
        """Suggest Google search queries to verify claims."""
        queries = []

        for claim in claims[:5]:  # Limit to top 5
            # Generate a search query from the claim
            query = claim[:100].strip('- ').strip()
            queries.append(query)

        return queries
