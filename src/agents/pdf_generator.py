"""PDF Generator agent for creating formatted PDF reports."""

from typing import Dict, Any, Optional
import logging
from datetime import datetime
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.platypus import Table, TableStyle, KeepTogether
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

from .base_agent import BaseAgent

logger = logging.getLogger(__name__)


class PDFGeneratorAgent(BaseAgent):
    """Agent specialized in generating beautiful PDF reports."""

    def __init__(self, model_name: str, api_key: str, output_dir: Path, temperature: float = 0.6):
        super().__init__(
            name="PDFGenerator",
            model_name=model_name,
            api_key=api_key,
            temperature=temperature
        )
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def get_default_system_instruction(self) -> str:
        return """You are a PDF Generator Agent specialized in creating well-formatted, professional PDF documents.

Your responsibilities:
1. Convert research reports into beautifully formatted PDFs
2. Organize information with clear structure and hierarchy
3. Create professional-looking documents with proper formatting
4. Include all relevant sections: title, summary, findings, sources
5. Ensure readability and visual appeal

When generating PDFs:
- Use clear headings and subheadings
- Maintain consistent formatting
- Include proper spacing and margins
- Organize content logically
- Make documents professional and easy to read

Always create clean, well-structured PDF documents."""

    def process(self, task: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Generate a PDF report.

        Args:
            task: Task description
            context: Context with report data

        Returns:
            Dictionary with PDF generation results
        """
        try:
            logger.info(f"{self.name}: Processing PDF generation task")

            if not context or "report_data" not in context:
                return {
                    "success": False,
                    "error": "No report data provided for PDF generation",
                    "agent": self.name
                }

            report_data = context["report_data"]

            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"research_report_{timestamp}.pdf"
            filepath = self.output_dir / filename

            # Create PDF
            self._create_pdf(filepath, report_data)

            logger.info(f"{self.name}: PDF created at {filepath}")

            return {
                "success": True,
                "task": task,
                "filepath": str(filepath),
                "filename": filename,
                "agent": self.name
            }

        except Exception as e:
            logger.error(f"{self.name} failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "agent": self.name
            }

    def _create_pdf(self, filepath: Path, report_data: Dict[str, Any]):
        """Create a PDF document."""
        # Create document
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18,
        )

        # Container for the 'Flowable' objects
        elements = []

        # Define styles
        styles = getSampleStyleSheet()

        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#2C3E50'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )

        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#34495E'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )

        subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=styles['Heading3'],
            fontSize=12,
            textColor=colors.HexColor('#7F8C8D'),
            spaceAfter=6,
            spaceBefore=6,
            fontName='Helvetica-Bold'
        )

        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['BodyText'],
            fontSize=11,
            alignment=TA_JUSTIFY,
            spaceAfter=12,
            leading=14
        )

        # Title
        title = report_data.get("title", "Research & Analysis Report")
        elements.append(Paragraph(title, title_style))
        elements.append(Spacer(1, 0.2*inch))

        # Metadata table
        metadata = [
            ["Date:", datetime.now().strftime("%B %d, %Y")],
            ["Generated by:", "AI Research Assistant"],
            ["Task:", report_data.get("task", "N/A")]
        ]

        metadata_table = Table(metadata, colWidths=[1.5*inch, 4.5*inch])
        metadata_table.setStyle(TableStyle([
            ('FONT', (0, 0), (0, -1), 'Helvetica-Bold', 10),
            ('FONT', (1, 0), (1, -1), 'Helvetica', 10),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#2C3E50')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#BDC3C7')),
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ECF0F1')),
        ]))
        elements.append(metadata_table)
        elements.append(Spacer(1, 0.3*inch))

        # Executive Summary
        if "executive_summary" in report_data:
            elements.append(Paragraph("Executive Summary", heading_style))
            summary_text = self._clean_text(report_data["executive_summary"])
            elements.append(Paragraph(summary_text, body_style))
            elements.append(Spacer(1, 0.2*inch))

        # Main Content
        if "report" in report_data or "full_summary" in report_data:
            elements.append(Paragraph("Detailed Findings", heading_style))

            content = report_data.get("report") or report_data.get("full_summary", "")

            # Parse markdown-style content
            sections = self._parse_markdown(content)

            for section in sections:
                if section["type"] == "heading":
                    elements.append(Paragraph(section["content"], heading_style))
                elif section["type"] == "subheading":
                    elements.append(Paragraph(section["content"], subheading_style))
                else:  # body text
                    if section["content"].strip():
                        elements.append(Paragraph(section["content"], body_style))

                elements.append(Spacer(1, 0.1*inch))

        # Research Results
        if "research_results" in report_data:
            research = report_data["research_results"]
            if research.get("success") and research.get("sources"):
                elements.append(PageBreak())
                elements.append(Paragraph("Sources & References", heading_style))

                for i, source in enumerate(research["sources"], 1):
                    source_text = f"{i}. <b>{source.get('title', 'Untitled')}</b><br/>"
                    source_text += f"   <i>{source.get('url', 'No URL')}</i><br/>"
                    source_text += f"   {source.get('snippet', '')}"
                    elements.append(Paragraph(source_text, body_style))
                    elements.append(Spacer(1, 0.1*inch))

        # Performance Metrics
        if "metrics" in report_data:
            elements.append(PageBreak())
            elements.append(Paragraph("Performance Metrics", heading_style))

            metrics = report_data["metrics"]
            metrics_data = [
                ["Metric", "Value"],
                ["Total Tasks", str(metrics.get("total_tasks", "N/A"))],
                ["Successful Tasks", str(metrics.get("successful_tasks", "N/A"))],
                ["Success Rate", f"{metrics.get('success_rate', 0)*100:.1f}%"],
                ["Average Duration", f"{metrics.get('average_duration', 0):.2f}s"],
            ]

            metrics_table = Table(metrics_data, colWidths=[3*inch, 2*inch])
            metrics_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498DB')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            elements.append(metrics_table)

        # Footer
        elements.append(Spacer(1, 0.5*inch))
        footer_text = f"<i>Generated by AI Research Assistant on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>"
        elements.append(Paragraph(footer_text, styles['Italic']))

        # Build PDF
        doc.build(elements)

    def _clean_text(self, text: str) -> str:
        """Clean text for PDF rendering."""
        # Remove markdown symbols and clean up
        text = text.replace('#', '').replace('*', '').replace('_', '')
        # Handle special characters
        text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        return text

    def _parse_markdown(self, content: str) -> list:
        """Parse markdown-style content into sections."""
        sections = []
        lines = content.split('\n')

        for line in lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith('# '):
                sections.append({"type": "heading", "content": self._clean_text(line[2:])})
            elif line.startswith('## '):
                sections.append({"type": "subheading", "content": self._clean_text(line[3:])})
            elif line.startswith('### '):
                sections.append({"type": "subheading", "content": self._clean_text(line[4:])})
            else:
                sections.append({"type": "body", "content": self._clean_text(line)})

        return sections
