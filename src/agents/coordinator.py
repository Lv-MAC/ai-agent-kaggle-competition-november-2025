"""Coordinator agent that orchestrates the multi-agent system."""

from typing import Dict, Any, Optional, List
import logging
from .base_agent import BaseAgent
from .researcher import ResearchAgent
from .analyzer import AnalyzerAgent
from .summarizer import SummarizerAgent
from src.utils.memory import MemoryManager
from src.utils.evaluation import EvaluationSystem, AgentMetrics
from pathlib import Path

logger = logging.getLogger(__name__)


class CoordinatorAgent(BaseAgent):
    """Coordinator agent that manages and orchestrates other agents."""

    def __init__(
        self,
        model_name: str,
        api_key: str,
        data_dir: Path,
        log_dir: Path,
        temperature: float = 0.7
    ):
        super().__init__(
            name="Coordinator",
            model_name=model_name,
            api_key=api_key,
            temperature=temperature
        )

        # Initialize specialized agents
        self.researcher = ResearchAgent(model_name, api_key, temperature=0.7)
        self.analyzer = AnalyzerAgent(model_name, api_key, data_dir, temperature=0.5)
        self.summarizer = SummarizerAgent(model_name, api_key, temperature=0.6)

        # Initialize systems
        self.memory = MemoryManager(data_dir, max_tokens=4000)
        self.evaluation = EvaluationSystem(log_dir)

        logger.info(f"Initialized {self.name} with 3 specialized agents")

    def get_default_system_instruction(self) -> str:
        return """You are a Coordinator Agent responsible for managing a team of specialized agents.

Your responsibilities:
1. Analyze user requests and break them into subtasks
2. Delegate tasks to appropriate specialized agents:
   - Researcher: for gathering information and research
   - Analyzer: for data analysis and calculations
   - Summarizer: for creating reports and summaries
3. Coordinate the workflow between agents
4. Integrate results from different agents
5. Ensure task completion and quality

When coordinating:
- Understand the full scope of the user's request
- Plan an efficient workflow
- Delegate appropriately to specialists
- Monitor progress and quality
- Synthesize final results

Always be strategic, efficient, and focused on delivering comprehensive results."""

    def process(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a complex task by coordinating multiple agents.

        Args:
            task: User's task/question
            context: Optional context

        Returns:
            Dictionary with complete results
        """
        try:
            logger.info(f"{self.name}: Processing task: {task}")

            # Log to evaluation system
            self.evaluation.tracer.log_event(
                "task_start",
                self.name,
                f"Starting task: {task}"
            )

            # Start metrics tracking
            coord_metrics = self.evaluation.evaluator.start_evaluation(
                self.name,
                task
            )
            coord_metrics.iterations += 1

            # Plan the workflow
            workflow = self._plan_workflow(task, context)
            logger.info(f"Planned workflow: {workflow['steps']}")

            self.evaluation.tracer.log_event(
                "workflow_planned",
                self.name,
                f"Workflow: {workflow['steps']}"
            )

            # Execute workflow
            results = self._execute_workflow(task, workflow, context or {})

            # Create final output
            final_result = self._create_final_output(task, results, workflow)

            # Calculate quality score
            quality_score = self.evaluation.evaluator.calculate_quality_score(
                str(final_result),
                expected_keywords=workflow.get('expected_keywords', [])
            )
            coord_metrics.quality_score = quality_score

            # End metrics tracking
            self.evaluation.evaluator.end_evaluation(coord_metrics, success=True)

            # Store in memory
            self.memory.add_interaction(
                task,
                str(final_result),
                {"workflow": workflow, "quality_score": quality_score}
            )

            self.evaluation.tracer.log_event(
                "task_complete",
                self.name,
                f"Task completed successfully. Quality: {quality_score:.2f}"
            )

            return final_result

        except Exception as e:
            logger.error(f"{self.name} failed: {e}")
            self.evaluation.tracer.log_error(self.name, e)
            self.evaluation.evaluator.end_evaluation(
                coord_metrics if 'coord_metrics' in locals() else None,
                success=False,
                error=str(e)
            )
            return {
                "success": False,
                "error": str(e),
                "agent": self.name
            }

    def _plan_workflow(self, task: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Plan the workflow for executing the task."""
        prompt = f"""Analyze this task and determine which specialized agents are needed and in what order:

Task: {task}
Context: {context}

Available agents:
1. Researcher - searches web, gathers information, finds sources
2. Analyzer - analyzes data, performs calculations, extracts insights
3. Summarizer - creates summaries, reports, and synthesizes information

Determine:
1. Which agents are needed (can be multiple)
2. In what order they should work
3. What each agent should focus on

Respond with a simple plan in this format:
AGENTS_NEEDED: [list agent names]
ORDER: [describe the workflow]
FOCUS: [what each should focus on]

Plan:"""

        plan_text = self.generate_response(prompt)

        # Parse the plan (simplified parsing)
        steps = []
        if "researcher" in plan_text.lower():
            steps.append("research")
        if "analyzer" in plan_text.lower() or "analyz" in plan_text.lower():
            steps.append("analyze")
        if "summarizer" in plan_text.lower() or "summarize" in plan_text.lower():
            steps.append("summarize")

        # If no specific agents mentioned, use all for comprehensive results
        if not steps:
            steps = ["research", "analyze", "summarize"]

        # Extract expected keywords for quality evaluation
        expected_keywords = self._extract_keywords(task)

        return {
            "plan_text": plan_text,
            "steps": steps,
            "expected_keywords": expected_keywords
        }

    def _extract_keywords(self, task: str) -> List[str]:
        """Extract key terms from the task for quality evaluation."""
        # Simple keyword extraction
        words = task.lower().split()
        # Filter out common words
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by'}
        keywords = [w.strip('.,?!') for w in words if w not in stop_words and len(w) > 3]
        return keywords[:5]  # Top 5 keywords

    def _execute_workflow(
        self,
        task: str,
        workflow: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute the planned workflow."""
        results = {}

        for step in workflow['steps']:
            logger.info(f"Executing step: {step}")

            if step == "research":
                research_metrics = self.evaluation.evaluator.start_evaluation(
                    self.researcher.name,
                    f"Research for: {task}"
                )
                research_metrics.iterations += 1

                self.evaluation.tracer.log_tool_call(
                    self.researcher.name,
                    "llm_knowledge",
                    {"task": task}
                )

                research_result = self.researcher.process(task, context)
                results["research_results"] = research_result

                self.evaluation.tracer.log_agent_response(
                    self.researcher.name,
                    research_result.get("synthesis", "")
                )

                self.evaluation.evaluator.end_evaluation(
                    research_metrics,
                    success=research_result.get("success", False)
                )

            elif step == "analyze":
                analysis_metrics = self.evaluation.evaluator.start_evaluation(
                    self.analyzer.name,
                    f"Analyze for: {task}"
                )
                analysis_metrics.iterations += 1
                analysis_metrics.tools_called.append("data_analysis")

                # Pass research results as context if available
                analysis_context = context.copy()
                if "research_results" in results:
                    analysis_context["research"] = results["research_results"]

                analysis_result = self.analyzer.process(task, analysis_context)
                results["analysis_results"] = analysis_result

                self.evaluation.tracer.log_agent_response(
                    self.analyzer.name,
                    analysis_result.get("insights", "")
                )

                self.evaluation.evaluator.end_evaluation(
                    analysis_metrics,
                    success=analysis_result.get("success", False)
                )

            elif step == "summarize":
                summary_metrics = self.evaluation.evaluator.start_evaluation(
                    self.summarizer.name,
                    f"Summarize for: {task}"
                )
                summary_metrics.iterations += 1

                # Pass all previous results as context
                summary_context = {
                    "research_results": results.get("research_results", {}),
                    "analysis_results": results.get("analysis_results", {})
                }

                summary_result = self.summarizer.process(task, summary_context)
                results["summary_results"] = summary_result

                self.evaluation.tracer.log_agent_response(
                    self.summarizer.name,
                    summary_result.get("full_summary", "")
                )

                self.evaluation.evaluator.end_evaluation(
                    summary_metrics,
                    success=summary_result.get("success", False)
                )

        return results

    def _create_final_output(
        self,
        task: str,
        results: Dict[str, Any],
        workflow: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create the final output combining all results."""
        final_output = {
            "success": True,
            "task": task,
            "workflow_executed": workflow['steps'],
            "results": results
        }

        # If summarizer was used, promote its output
        if "summary_results" in results and results["summary_results"].get("success"):
            summary = results["summary_results"]
            final_output["report"] = summary.get("structured_report", "")
            final_output["executive_summary"] = summary.get("executive_summary", "")

        return final_output

    def get_performance_report(self) -> Dict[str, Any]:
        """Get comprehensive performance report."""
        return self.evaluation.get_full_report()

    def save_session(self, session_name: str):
        """Save the current session."""
        # Save memory
        self.memory.save_session(
            session_name,
            self.evaluation.evaluator.get_performance_summary()
        )

        # Save evaluation trace and metrics
        self.evaluation.tracer.save_trace()
        self.evaluation.evaluator.save_metrics(
            self.evaluation.tracer.log_dir / f"metrics_{self.evaluation.tracer.session_id}.json"
        )

        # Save evaluation report
        self.evaluation.save_report(
            self.evaluation.tracer.log_dir / f"report_{self.evaluation.tracer.session_id}.json"
        )

        logger.info(f"Session '{session_name}' saved successfully")
