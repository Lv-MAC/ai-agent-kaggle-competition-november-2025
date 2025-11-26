"""Analysis agent for processing and analyzing data."""

from typing import Dict, Any, Optional, List
import logging
from .base_agent import BaseAgent
from src.tools.data_analysis import DataAnalysisTool
from src.tools.code_executor import SafeCodeExecutor

logger = logging.getLogger(__name__)


class AnalyzerAgent(BaseAgent):
    """Agent specialized in analyzing data and extracting insights."""

    def __init__(self, model_name: str, api_key: str, data_dir, temperature: float = 0.5):
        super().__init__(
            name="Analyzer",
            model_name=model_name,
            api_key=api_key,
            temperature=temperature
        )
        self.data_tool = DataAnalysisTool(data_dir)
        self.code_executor = SafeCodeExecutor()

    def get_default_system_instruction(self) -> str:
        return """You are an Analysis Agent specialized in data analysis and insight extraction.

Your responsibilities:
1. Analyze datasets and identify patterns
2. Perform statistical analysis and calculations
3. Extract meaningful insights from data
4. Identify trends, correlations, and anomalies
5. Provide data-driven recommendations

When analyzing:
- Be thorough and methodical
- Use appropriate statistical methods
- Validate your calculations
- Consider data quality and limitations
- Explain your analytical approach
- Highlight key insights clearly

Always be precise, analytical, and objective."""

    def process(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Analyze data based on the task.

        Args:
            task: Analysis task description
            context: Optional context with data or parameters

        Returns:
            Dictionary with analysis results
        """
        try:
            logger.info(f"{self.name}: Processing analysis task")

            # Determine analysis type
            analysis_type = self._determine_analysis_type(task)

            results = {
                "success": True,
                "task": task,
                "analysis_type": analysis_type,
                "agent": self.name
            }

            # Perform appropriate analysis
            if "calculate" in task.lower() or "compute" in task.lower():
                calculation_result = self._perform_calculation(task, context)
                results["calculation"] = calculation_result

            if context and "data" in context:
                data_analysis = self._analyze_data(task, context["data"])
                results["data_analysis"] = data_analysis

            # Generate insights
            insights = self._generate_insights(task, results)
            results["insights"] = insights

            return results

        except Exception as e:
            logger.error(f"{self.name} failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "agent": self.name
            }

    def _determine_analysis_type(self, task: str) -> str:
        """Determine what type of analysis is needed."""
        task_lower = task.lower()

        if "trend" in task_lower:
            return "trend_analysis"
        elif "compare" in task_lower or "comparison" in task_lower:
            return "comparative_analysis"
        elif "correlat" in task_lower:
            return "correlation_analysis"
        elif "statistic" in task_lower:
            return "statistical_analysis"
        elif "calculate" in task_lower:
            return "calculation"
        else:
            return "general_analysis"

    def _perform_calculation(self, task: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Perform numerical calculations."""
        # Ask LLM to extract calculation from task
        prompt = f"""Given this task, identify the mathematical calculation needed and express it as a Python expression.

Task: {task}
Context: {context}

Provide ONLY the Python expression, nothing else. Use only basic operations and functions like sum(), min(), max(), abs(), round().

Expression:"""

        try:
            expression = self.generate_response(prompt).strip()
            # Remove any markdown code blocks
            expression = expression.replace("```python", "").replace("```", "").strip()

            result = self.code_executor.execute_calculation(task, expression)
            logger.info(f"Calculation result: {result}")
            return result

        except Exception as e:
            logger.error(f"Calculation failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def _analyze_data(self, task: str, data: Any) -> Dict[str, Any]:
        """Analyze provided data."""
        import pandas as pd

        try:
            # Convert data to DataFrame if it's a list of dicts
            if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
                df = pd.DataFrame(data)
                analysis = self.data_tool.analyze_dataframe(df)
                return analysis
            else:
                return {"error": "Data format not supported for analysis"}

        except Exception as e:
            logger.error(f"Data analysis failed: {e}")
            return {"error": str(e)}

    def _generate_insights(self, task: str, analysis_results: Dict[str, Any]) -> str:
        """Generate insights from analysis results."""
        prompt = f"""Based on this analysis task and results, provide key insights and findings:

Task: {task}

Analysis Results:
{str(analysis_results)}

Provide:
1. Key findings (2-3 main points)
2. Notable patterns or trends
3. Implications or recommendations
4. Any limitations or caveats

Insights:"""

        insights = self.generate_response(prompt)
        logger.info(f"{self.name}: Generated insights")
        return insights

    def analyze_text_data(self, texts: List[str], task: str) -> Dict[str, Any]:
        """Analyze text data for patterns and themes."""
        prompt = f"""Analyze the following texts for the given task:

Task: {task}

Texts:
{chr(10).join([f"{i+1}. {text[:200]}..." for i, text in enumerate(texts)])}

Provide:
1. Common themes
2. Key topics
3. Sentiment analysis
4. Main takeaways

Analysis:"""

        analysis = self.generate_response(prompt)
        return {
            "success": True,
            "text_count": len(texts),
            "analysis": analysis
        }
