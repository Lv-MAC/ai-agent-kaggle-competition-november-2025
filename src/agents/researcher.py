"""Research agent for gathering information using LLM knowledge."""

from typing import Dict, Any, Optional
import logging
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class ResearchAgent(BaseAgent):
    """Agent specialized in researching topics and gathering information."""

    def __init__(self, model_name: str, api_key: str, temperature: float = 0.7):
        super().__init__(
            name="Researcher",
            model_name=model_name,
            api_key=api_key,
            temperature=temperature
        )

    def get_default_system_instruction(self) -> str:
        return """You are a Research Agent specialized in providing comprehensive, accurate information using your extensive knowledge base.

Your responsibilities:
1. Provide detailed, factual information on requested topics
2. Draw from your training data (updated through January 2025)
3. Organize information in a clear, structured format
4. Include relevant examples, statistics, and real-world applications
5. Explain complex concepts in an accessible way

When responding:
- Be thorough and comprehensive
- Use your latest training data
- Provide specific examples and use cases
- Include current trends and developments (as of Jan 2025)
- Explain both fundamentals and advanced concepts
- Structure information logically with clear sections

Always be thorough, accurate, and objective. Leverage your extensive training data to provide high-quality, authoritative information."""

    def process(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Research a topic using LLM knowledge base.

        Args:
            task: Research task description
            context: Optional context with additional information

        Returns:
            Dictionary with research results
        """
        try:
            logger.info(f"{self.name}: Processing research task using LLM knowledge")

            # Generate comprehensive research using LLM's knowledge base
            synthesis = self._generate_comprehensive_research(task)

            return {
                "success": True,
                "task": task,
                "synthesis": synthesis,
                "source_method": "Gemini AI Knowledge Base (Training data through Jan 2025)",
                "agent": self.name
            }

        except Exception as e:
            logger.error(f"{self.name} failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "agent": self.name
            }

    def _generate_comprehensive_research(self, task: str) -> str:
        """Generate comprehensive research using LLM's knowledge base."""
        prompt = f"""Provide a comprehensive, well-structured research response to this task using your extensive knowledge base:

Task: {task}

Your response should include:

1. **Introduction & Overview**
   - Clear introduction to the topic
   - Context and importance

2. **Core Concepts & Definitions**
   - Key terminology explained
   - Fundamental principles

3. **Detailed Analysis**
   - In-depth exploration of main points
   - Important facts, statistics, and data points
   - Multiple perspectives or approaches

4. **Real-World Applications & Examples**
   - Practical use cases
   - Industry applications
   - Concrete examples

5. **Current Trends & Developments**
   - Latest developments (as of January 2025)
   - Emerging trends
   - Future directions

6. **Key Takeaways**
   - Summary of most important points
   - Practical implications

Structure your response with clear sections and comprehensive detail. Be thorough, accurate, and authoritative.

Research Response:"""

        response = self.generate_response(prompt)
        logger.info(f"{self.name}: Generated comprehensive research from Gemini knowledge base")
        return response
