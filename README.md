# Research & Data Analysis Assistant

> **AI Agents Intensive Course - Capstone Project**
> *Google & Kaggle - November 2025*

A sophisticated multi-agent system built for research, data analysis, and comprehensive report generation using Google's Gemini AI and modern agentic architectures.

## Overview

This project demonstrates **all 4 core capabilities** from the AI Agents Intensive Course:

1. **Memory System** - Short-term conversation memory and long-term persistent storage
2. **Tool Calling & APIs** - Data analysis and safe code execution
3. **Multi-Agent System** - 3 specialized agents + 1 coordinator working together
4. **Evaluation & Logging** - Comprehensive metrics, tracing, and quality evaluation

## Architecture

### Multi-Agent System

```
User Query
    ↓
Coordinator Agent (orchestrates workflow)
    ↓
    ├── Research Agent → LLM-based information gathering
    ├── Analyzer Agent → Data analysis & calculations
    └── Summarizer Agent → Report generation & synthesis
    ↓
Integrated Results + Memory + Evaluation
```

### Key Components

- **Coordinator**: Plans workflows and delegates tasks to specialized agents
- **Researcher**: Gathers information using LLM knowledge base
- **Analyzer**: Performs data analysis, statistics, and calculations
- **Summarizer**: Creates comprehensive reports and executive summaries
- **Memory Manager**: Maintains conversation context and persistent facts
- **Evaluation System**: Tracks performance, quality metrics, and execution traces

## Features

- 🔍 **Intelligent Research**: LLM-powered research using Gemini's extensive knowledge base
- 📊 **Data Analysis**: Statistical analysis, calculations, and insights extraction
- 📝 **Report Generation**: Structured reports with executive summaries
- 🧠 **Context Memory**: Maintains conversation history and learned facts
- 📈 **Quality Metrics**: Performance tracking and quality scoring
- 🔒 **Safe Execution**: Sandboxed code execution for calculations
- 📋 **Comprehensive Logging**: Detailed execution traces and audit trails

## Installation

### Prerequisites

- Python 3.8+
- Google API Key (for Gemini)

### Setup

1. **Clone or download this repository**

2. **Create virtual environment**:
   ```bash
   python -m venv venv

   # Windows
   venv\Scripts\activate

   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your Google API key:
   ```
   GOOGLE_API_KEY=your_api_key_here
   ```

   Get your API key from: https://makersuite.google.com/app/apikey

## Usage

### Interactive Mode

Run the assistant in interactive mode:

```bash
python -m src.main
```

Example interactions:
- "Research the latest trends in AI agents"
- "Analyze these numbers: [10, 20, 30, 40, 50]"
- "Create a report on cloud computing trends"

### Command Line

Process a single query:

```bash
python -m src.main "What are the benefits of microservices?"
```

### Programmatic Usage

```python
from src.main import ResearchAssistant

assistant = ResearchAssistant()

# Simple query
result = assistant.process_query(
    "Research renewable energy trends"
)

# Query with context
result = assistant.process_query(
    "Analyze this sales data",
    context={"data": [...]}
)

# Save session
assistant.coordinator.save_session("My research session")
```

### Examples

Run example scripts:

```bash
# Simple demo
python examples/demo.py

# Comprehensive examples
python examples/example_usage.py
```

## Project Structure

```
kaggle-google-competition/
├── src/
│   ├── agents/
│   │   ├── base_agent.py      # Base agent class
│   │   ├── coordinator.py     # Coordinator agent
│   │   ├── researcher.py      # Research agent
│   │   ├── analyzer.py        # Analysis agent
│   │   └── summarizer.py      # Summarizer agent
│   ├── tools/
│   │   ├── data_analysis.py   # Data analysis tool
│   │   └── code_executor.py   # Safe code execution
│   ├── utils/
│   │   ├── memory.py          # Memory management
│   │   ├── evaluation.py      # Metrics & evaluation
│   │   └── logger.py          # Logging setup
│   ├── config.py              # Configuration
│   └── main.py                # Main application
├── examples/
│   ├── demo.py                # Quick demo
│   └── example_usage.py       # Detailed examples
├── tests/                     # Test suite
├── data/                      # Data directory
├── logs/                      # Logs and traces
├── requirements.txt           # Dependencies
└── README.md                  # This file
```

## Capabilities Demonstration

### 1. Memory System ✅

- **Short-term memory**: Conversation history with automatic trimming
- **Long-term memory**: Persistent facts and session storage
- **Context management**: Provides relevant context to LLM

```python
# Memory automatically tracks interactions
assistant.memory.add_interaction(user_input, agent_response)

# Store important facts
assistant.memory.long_term.store_fact("user_preference", "detailed reports")

# Retrieve for context
context = assistant.memory.get_context_for_llm()
```

### 2. Tool Calling & APIs ✅

Three main tools integrated:

- **Data Analysis**: Statistical analysis, filtering, aggregation
- **Code Executor**: Safe mathematical calculations

```python
# Tools are called automatically by agents
research_result = researcher.process("AI trends")  # Uses LLM knowledge
analysis_result = analyzer.process("calculate mean")  # Uses code executor
```

### 3. Multi-Agent System ✅

Four specialized agents working together:

- **Coordinator**: Workflow planning and orchestration
- **Researcher**: Information gathering specialist
- **Analyzer**: Data analysis specialist
- **Summarizer**: Report generation specialist

```python
# Coordinator automatically delegates to appropriate agents
result = coordinator.process("Research and analyze AI market growth")
# → Researcher finds data
# → Analyzer processes statistics
# → Summarizer creates report
```

### 4. Evaluation & Logging ✅

Comprehensive tracking system:

- **Execution tracing**: Every event logged with timestamps
- **Performance metrics**: Duration, success rate, quality scores
- **Quality evaluation**: Automated quality scoring
- **Audit trails**: Complete execution history

```python
# Automatic tracking throughout execution
metrics = evaluator.start_evaluation(agent_name, task)
# ... agent work ...
evaluator.end_evaluation(metrics, success=True)

# Get performance report
report = coordinator.get_performance_report()
```

## Example Output

```
Processing: Research the impact of AI agents on productivity

┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃                 Research Report                  ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

# Research and Analysis Report

## Objective
Research the impact of AI agents on productivity

## Executive Summary
AI agents are revolutionizing productivity across industries...
[Key findings and statistics]

## Detailed Findings
[Comprehensive analysis with sources]

## Sources
1. [Source Title](URL)
2. [Source Title](URL)
...
```

## Testing

Run tests:

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_agents.py
```

## Performance Metrics

The system automatically tracks:

- **Task Success Rate**: Percentage of successful completions
- **Average Duration**: Time per task
- **Agent Statistics**: Performance by agent
- **Quality Scores**: Output quality (0-1 scale)
- **Tool Usage**: Which tools were called

View metrics:
```python
report = assistant.coordinator.get_performance_report()
print(report['performance_summary'])
```

## Logs and Traces

All execution details are saved to the `logs/` directory:

- `agent_TIMESTAMP.log` - Detailed log file
- `trace_TIMESTAMP.json` - Complete execution trace
- `metrics_TIMESTAMP.json` - Performance metrics
- `report_TIMESTAMP.json` - Evaluation report

## Limitations

- Research relies on LLM's training data (current through January 2025)
- Code execution is limited to safe mathematical operations
- LLM responses depend on Gemini API availability
- Memory is local (not distributed)

## Future Enhancements

- Add MCP (Model Context Protocol) integration
- Implement A2A (Agent-to-Agent) protocol for inter-agent communication
- Add vector database for semantic search
- Implement caching for API responses
- Add more specialized agents (e.g., visualization, SQL query)
- Deploy as web service with API

## Technical Stack

- **LLM**: Google Gemini 2.5 Flash Lite (via google-generativeai)
- **Data Analysis**: pandas, numpy
- **Logging**: Python logging + Rich
- **Configuration**: python-dotenv
- **Testing**: pytest

## Capstone Requirements Met

✅ **Multi-agent system** with 3+ specialized agents
✅ **Memory management** (short-term + long-term)
✅ **Tool integration** (data analysis, calculations)
✅ **Evaluation system** (metrics, tracing, quality scores)
✅ **Real-world application** (research & analysis assistant)
✅ **Production-ready code** (error handling, logging, tests)

## License

This project is created for educational purposes as part of the Google & Kaggle AI Agents Intensive Course (November 2025).

## Acknowledgments

- **Google & Kaggle** for the AI Agents Intensive Course
- **Google Gemini** for the powerful LLM capabilities
- Course instructors and community for guidance and support

## Author

Created for the AI Agents Intensive Course Capstone Project - November 2025

---

**For questions or issues, please refer to the course materials or community forums.**
