"""Main application for the Research/Data Analysis Assistant."""

import sys
from pathlib import Path
from src.config import Config
from src.agents.coordinator import CoordinatorAgent
from src.utils.logger import setup_logging
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
import sys

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

console = Console()


class ResearchAssistant:
    """Main research and data analysis assistant application."""

    def __init__(self):
        """Initialize the assistant."""
        # Validate configuration
        Config.validate()

        # Setup logging
        self.logger = setup_logging(Config.LOGS_DIR, Config.LOG_LEVEL)

        # Initialize coordinator agent
        self.coordinator = CoordinatorAgent(
            model_name=Config.MODEL_NAME,
            api_key=Config.GOOGLE_API_KEY,
            data_dir=Config.DATA_DIR,
            log_dir=Config.LOGS_DIR,
            temperature=Config.TEMPERATURE
        )

        self.logger.info("Research Assistant initialized successfully")

    def process_query(self, query: str, context: dict = None) -> dict:
        """
        Process a user query.

        Args:
            query: User's question or task
            context: Optional context dictionary

        Returns:
            Dictionary with results
        """
        try:
            console.print(f"\n[bold cyan]Processing:[/bold cyan] {query}\n")

            result = self.coordinator.process(query, context)

            if result.get("success"):
                # Display report if available
                if "report" in result:
                    console.print(Panel(
                        Markdown(result["report"]),
                        title="[bold green]Research Report[/bold green]",
                        border_style="green"
                    ))

                # Display executive summary if available
                elif "executive_summary" in result:
                    console.print(Panel(
                        result["executive_summary"],
                        title="[bold green]Summary[/bold green]",
                        border_style="green"
                    ))

                return result
            else:
                console.print(f"[bold red]Error:[/bold red] {result.get('error')}")
                return result

        except Exception as e:
            self.logger.error(f"Query processing failed: {e}")
            console.print(f"[bold red]Error:[/bold red] {str(e)}")
            return {"success": False, "error": str(e)}

    def interactive_mode(self):
        """Run in interactive mode."""
        console.print(Panel(
            "[bold cyan]Research & Data Analysis Assistant[/bold cyan]\n\n"
            "I can help you with:\n"
            "• Research and information gathering\n"
            "• Data analysis and calculations\n"
            "• Creating comprehensive reports\n\n"
            "Type 'quit' or 'exit' to stop.\n"
            "Type 'report' to see performance metrics.",
            title="Welcome",
            border_style="cyan"
        ))

        while True:
            try:
                query = console.input("\n[bold yellow]Your query:[/bold yellow] ").strip()

                if query.lower() in ['quit', 'exit', 'q']:
                    console.print("\n[bold cyan]Saving session and exiting...[/bold cyan]")
                    self.coordinator.save_session("Interactive session")
                    break

                if query.lower() == 'report':
                    report = self.coordinator.get_performance_report()
                    console.print(Panel(
                        str(report),
                        title="[bold green]Performance Report[/bold green]",
                        border_style="green"
                    ))
                    continue

                if not query:
                    continue

                self.process_query(query)

            except KeyboardInterrupt:
                console.print("\n\n[bold cyan]Interrupted. Exiting...[/bold cyan]")
                break
            except Exception as e:
                console.print(f"\n[bold red]Error:[/bold red] {str(e)}")
                self.logger.error(f"Interactive mode error: {e}")

        console.print("\n[bold green]Thank you for using Research Assistant![/bold green]\n")

    def batch_mode(self, queries: list):
        """
        Process multiple queries in batch.

        Args:
            queries: List of query strings
        """
        results = []

        for i, query in enumerate(queries, 1):
            console.print(f"\n[bold cyan]Query {i}/{len(queries)}[/bold cyan]")
            result = self.process_query(query)
            results.append(result)

        # Save session
        self.coordinator.save_session(f"Batch session - {len(queries)} queries")

        return results


def main():
    """Main entry point."""
    try:
        assistant = ResearchAssistant()

        # Check command line arguments
        if len(sys.argv) > 1:
            # Process command line query
            query = " ".join(sys.argv[1:])
            assistant.process_query(query)
            assistant.coordinator.save_session("CLI query")
        else:
            # Run in interactive mode
            assistant.interactive_mode()

    except Exception as e:
        console.print(f"[bold red]Fatal error:[/bold red] {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
