"""Summarizer agent for creating reports and summaries."""

from typing import Dict, Any, Optional, List
import logging
from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class SummarizerAgent(BaseAgent):
    """Agent specialized in creating summaries and reports."""

    def __init__(self, model_name: str, api_key: str, temperature: float = 0.6):
        super().__init__(
            name="Summarizer",
            model_name=model_name,
            api_key=api_key,
            temperature=temperature
        )

    def get_default_system_instruction(self) -> str:
        return """You are a Summarizer Agent specialized in creating clear, comprehensive reports and summaries.

Your responsibilities:
1. Synthesize information from multiple sources
2. Create well-structured reports and summaries
3. Highlight key points and conclusions
4. Present information in a clear, accessible format
5. Ensure all important details are captured

When summarizing:
- Organize information logically
- Use clear headings and structure
- Highlight the most important points
- Include relevant details and context
- Make it easy to understand
- Maintain accuracy and objectivity

Always be clear, concise, and comprehensive."""

    def get_default_system_instruction(self) -> str:
        return """You are a Summarizer Agent specialized in creating clear, comprehensive reports and summaries.

Your responsibilities:
1. Synthesize information from multiple sources
2. Create well-structured reports and summaries
3. Highlight key points and conclusions
4. Present information in a clear, accessible format
5. Ensure all important details are captured

When summarizing:
- Organize information logically
- Use clear headings and structure
- Highlight the most important points
- Include relevant details and context
- Make it easy to understand
- Maintain accuracy and objectivity

Always be clear, concise, and comprehensive."""

    def process(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create a summary or report.

        Args:
            task: Summarization task description
            context: Context with information to summarize

        Returns:
            Dictionary with summary results
        """
        try:
            logger.info(f"{self.name}: Processing summarization task")

            if not context:
                return {
                    "success": False,
                    "error": "No context provided for summarization",
                    "agent": self.name
                }

            # Create summary based on available information
            summary = self._create_summary(task, context)

            # Generate executive summary
            exec_summary = self._create_executive_summary(summary)

            # Create structured report
            report = self._create_report(task, context, summary, exec_summary)

            return {
                "success": True,
                "task": task,
                "executive_summary": exec_summary,
                "full_summary": summary,
                "structured_report": report,
                "agent": self.name
            }

        except Exception as e:
            logger.error(f"{self.name} failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "agent": self.name
            }

    def _create_summary(self, task: str, context: Dict[str, Any]) -> str:
        """Create a comprehensive summary from context."""
        # Gather all information from context
        info_parts = []

        if "research_results" in context:
            research = context["research_results"]
            if research.get("success"):
                info_parts.append(f"## Research Findings\n{research.get('synthesis', '')}")

        if "analysis_results" in context:
            analysis = context["analysis_results"]
            if analysis.get("success"):
                info_parts.append(f"## Analysis Insights\n{analysis.get('insights', '')}")

        if "additional_info" in context:
            info_parts.append(f"## Additional Information\n{context['additional_info']}")

        combined_info = "\n\n".join(info_parts)

        prompt = f"""Create a comprehensive summary for this task based on the gathered information:

Task: {task}

Information:
{combined_info}

Create a clear, well-organized summary that:
1. Addresses the original task
2. Synthesizes all key information
3. Is structured with clear sections
4. Highlights the most important points

Summary:"""

        summary = self.generate_response(prompt)
        logger.info(f"{self.name}: Created comprehensive summary")
        return summary

    def _create_executive_summary(self, full_summary: str) -> str:
        """Create a brief executive summary."""
        prompt = f"""Create a brief executive summary (2-3 paragraphs) from this full summary:

{full_summary}

The executive summary should:
- Capture the most critical points
- Be concise and clear
- Highlight key findings and conclusions

Executive Summary:"""

        exec_summary = self.generate_response(prompt)
        logger.info(f"{self.name}: Created executive summary")
        return exec_summary

    def _create_report(
        self,
        task: str,
        context: Dict[str, Any],
        summary: str,
        exec_summary: str
    ) -> str:
        """Create a structured report."""
        report_sections = [
            "# Research and Analysis Report",
            f"\n## Objective\n{task}",
            f"\n## Executive Summary\n{exec_summary}",
            f"\n## Detailed Findings\n{summary}"
        ]

        # Add methodology if available
        if "research_results" in context:
            research = context["research_results"]
            if research.get("sources_found"):
                report_sections.append(
                    f"\n## Methodology\n"
                    f"- Research sources consulted: {research['sources_found']}\n"
                    f"- Search query used: {research.get('search_query', 'N/A')}"
                )

        # Add data analysis section if available
        if "analysis_results" in context:
            analysis = context["analysis_results"]
            if "calculation" in analysis:
                calc = analysis["calculation"]
                if calc.get("success"):
                    report_sections.append(
                        f"\n## Calculations\n"
                        f"- {calc.get('description', 'N/A')}\n"
                        f"- Expression: `{calc.get('expression', 'N/A')}`\n"
                        f"- Result: **{calc.get('result', 'N/A')}**"
                    )

        # Add sources if available
        if "research_results" in context:
            sources = context["research_results"].get("sources", [])
            if sources:
                sources_section = "\n## Sources\n"
                for i, source in enumerate(sources, 1):
                    sources_section += f"{i}. [{source['title']}]({source['url']})\n"
                report_sections.append(sources_section)

        report = "\n".join(report_sections)
        logger.info(f"{self.name}: Created structured report")
        return report

    def create_bullet_summary(self, content: str, num_points: int = 5) -> List[str]:
        """Create a bullet-point summary."""
        prompt = f"""Create {num_points} key bullet points summarizing this content:

{content}

Provide ONLY the bullet points, one per line, without numbers or bullets:"""

        response = self.generate_response(prompt)
        points = [line.strip().lstrip('-•*') for line in response.split('\n') if line.strip()]
        return points[:num_points]
