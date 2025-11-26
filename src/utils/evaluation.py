"""Evaluation and metrics tracking system."""

from typing import Dict, Any, List, Optional
from datetime import datetime
import json
import logging
from pathlib import Path
from dataclasses import dataclass, asdict
import time

logger = logging.getLogger(__name__)


@dataclass
class AgentMetrics:
    """Metrics for agent execution."""
    agent_name: str
    task_description: str
    start_time: float
    end_time: Optional[float] = None
    success: bool = False
    error_message: Optional[str] = None
    tokens_used: int = 0
    tools_called: List[str] = None
    iterations: int = 0
    quality_score: Optional[float] = None

    def __post_init__(self):
        if self.tools_called is None:
            self.tools_called = []

    @property
    def duration(self) -> float:
        """Get execution duration in seconds."""
        if self.end_time:
            return self.end_time - self.start_time
        return time.time() - self.start_time

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        data = asdict(self)
        data['duration'] = self.duration
        return data


class ExecutionTracer:
    """Trace agent execution for observability."""

    def __init__(self, log_dir: Path):
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.current_trace: List[Dict[str, Any]] = []
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    def log_event(
        self,
        event_type: str,
        agent_name: str,
        message: str,
        metadata: Optional[Dict[str, Any]] = None
    ):
        """Log an execution event."""
        event = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "agent_name": agent_name,
            "message": message,
            "metadata": metadata or {}
        }
        self.current_trace.append(event)
        logger.debug(f"[{event_type}] {agent_name}: {message}")

    def log_tool_call(self, agent_name: str, tool_name: str, params: Dict[str, Any]):
        """Log a tool call."""
        self.log_event(
            "tool_call",
            agent_name,
            f"Calling tool: {tool_name}",
            {"tool": tool_name, "params": params}
        )

    def log_agent_response(self, agent_name: str, response: str):
        """Log agent response."""
        self.log_event(
            "agent_response",
            agent_name,
            response,
            {"response_length": len(response)}
        )

    def log_error(self, agent_name: str, error: Exception):
        """Log an error."""
        self.log_event(
            "error",
            agent_name,
            str(error),
            {"error_type": type(error).__name__}
        )

    def save_trace(self):
        """Save the execution trace to file."""
        trace_file = self.log_dir / f"trace_{self.session_id}.json"
        with open(trace_file, 'w', encoding='utf-8') as f:
            json.dump(self.current_trace, f, indent=2)
        logger.info(f"Saved execution trace to {trace_file}")

    def get_trace_summary(self) -> Dict[str, Any]:
        """Get a summary of the trace."""
        event_counts = {}
        agents_involved = set()

        for event in self.current_trace:
            event_type = event["event_type"]
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
            agents_involved.add(event["agent_name"])

        return {
            "total_events": len(self.current_trace),
            "event_types": event_counts,
            "agents_involved": list(agents_involved),
            "session_id": self.session_id
        }


class QualityEvaluator:
    """Evaluate quality of agent outputs."""

    def __init__(self):
        self.metrics_history: List[AgentMetrics] = []

    def start_evaluation(self, agent_name: str, task: str) -> AgentMetrics:
        """Start tracking an agent task."""
        metrics = AgentMetrics(
            agent_name=agent_name,
            task_description=task,
            start_time=time.time()
        )
        return metrics

    def end_evaluation(
        self,
        metrics: AgentMetrics,
        success: bool,
        error: Optional[str] = None
    ):
        """End tracking and record results."""
        metrics.end_time = time.time()
        metrics.success = success
        metrics.error_message = error
        self.metrics_history.append(metrics)

    def calculate_quality_score(
        self,
        output: str,
        expected_keywords: Optional[List[str]] = None
    ) -> float:
        """
        Calculate quality score based on various factors.

        Args:
            output: The agent's output
            expected_keywords: Optional list of keywords that should be present

        Returns:
            Quality score between 0 and 1
        """
        score = 0.0

        # Length check (not too short, not too long)
        if 100 <= len(output) <= 5000:
            score += 0.3
        elif len(output) > 5000:
            score += 0.2

        # Keyword presence
        if expected_keywords:
            found_keywords = sum(1 for kw in expected_keywords if kw.lower() in output.lower())
            score += 0.4 * (found_keywords / len(expected_keywords))
        else:
            score += 0.4

        # Structure check (has paragraphs)
        if '\n' in output:
            score += 0.3

        return min(score, 1.0)

    def get_performance_summary(self) -> Dict[str, Any]:
        """Get overall performance summary."""
        if not self.metrics_history:
            return {"message": "No metrics recorded yet"}

        total_tasks = len(self.metrics_history)
        successful_tasks = sum(1 for m in self.metrics_history if m.success)
        total_duration = sum(m.duration for m in self.metrics_history)
        avg_duration = total_duration / total_tasks if total_tasks > 0 else 0

        # Get metrics by agent
        agent_stats = {}
        for metrics in self.metrics_history:
            agent = metrics.agent_name
            if agent not in agent_stats:
                agent_stats[agent] = {
                    "tasks": 0,
                    "successes": 0,
                    "total_duration": 0
                }
            agent_stats[agent]["tasks"] += 1
            if metrics.success:
                agent_stats[agent]["successes"] += 1
            agent_stats[agent]["total_duration"] += metrics.duration

        return {
            "total_tasks": total_tasks,
            "successful_tasks": successful_tasks,
            "success_rate": successful_tasks / total_tasks if total_tasks > 0 else 0,
            "average_duration": avg_duration,
            "agent_statistics": agent_stats
        }

    def save_metrics(self, filepath: Path):
        """Save metrics to file."""
        metrics_data = [m.to_dict() for m in self.metrics_history]
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(metrics_data, f, indent=2)
        logger.info(f"Saved metrics to {filepath}")


class EvaluationSystem:
    """Complete evaluation system combining tracing and quality metrics."""

    def __init__(self, log_dir: Path):
        self.tracer = ExecutionTracer(log_dir)
        self.evaluator = QualityEvaluator()

    def get_full_report(self) -> Dict[str, Any]:
        """Get complete evaluation report."""
        return {
            "trace_summary": self.tracer.get_trace_summary(),
            "performance_summary": self.evaluator.get_performance_summary(),
            "timestamp": datetime.now().isoformat()
        }

    def save_report(self, filepath: Path):
        """Save complete report."""
        report = self.get_full_report()
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2)
        logger.info(f"Saved evaluation report to {filepath}")
