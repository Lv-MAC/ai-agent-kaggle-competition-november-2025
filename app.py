"""Streamlit Web UI for Enterprise Research Assistant."""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.agents.coordinator import CoordinatorAgent
from src.agents.pdf_generator import PDFGeneratorAgent
from src.agents.fact_checker import FactCheckerAgent
from src.agents.hybrid_researcher import HybridResearchAgent
from src.config import Config

# Page config
st.set_page_config(
    page_title="Enterprise Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Simple, clean CSS
st.markdown("""
<style>
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    .stDeployButton {display: none;}
    footer {visibility: hidden;}

    /* Clean header styles */
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 3rem;
        padding: 0.5rem 1.5rem;
        background-color: #f0f2f6;
        border-radius: 0.5rem 0.5rem 0 0;
        font-size: 1rem;
        font-weight: 500;
        color: #333;
    }
    .stTabs [aria-selected="true"] {
        background-color: #1f77b4;
        color: white !important;
        font-weight: 600;
    }

    /* Confidence badges */
    .confidence-high {
        background-color: #28a745;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
        display: inline-block;
    }
    .confidence-medium {
        background-color: #ffc107;
        color: #000;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
        display: inline-block;
    }
    .confidence-low {
        background-color: #dc3545;
        color: white;
        padding: 0.5rem 1rem;
        border-radius: 0.5rem;
        font-weight: bold;
        display: inline-block;
    }

    /* Info box */
    .info-box {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 0.8rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'history' not in st.session_state:
    st.session_state.history = []
if 'current_result' not in st.session_state:
    st.session_state.current_result = None

# Initialize agents
if 'coordinator' not in st.session_state:
    try:
        Config.validate()
        st.session_state.coordinator = CoordinatorAgent(
            model_name=Config.MODEL_NAME,
            api_key=Config.GOOGLE_API_KEY,
            data_dir=Config.DATA_DIR,
            log_dir=Config.LOGS_DIR
        )
        st.session_state.pdf_generator = PDFGeneratorAgent(
            model_name=Config.MODEL_NAME,
            api_key=Config.GOOGLE_API_KEY,
            output_dir=Config.DATA_DIR,
            temperature=0.6
        )
        st.session_state.fact_checker = FactCheckerAgent(
            model_name=Config.MODEL_NAME,
            api_key=Config.GOOGLE_API_KEY
        )
        st.session_state.hybrid_researcher = HybridResearchAgent(
            model_name=Config.MODEL_NAME,
            api_key=Config.GOOGLE_API_KEY
        )
    except ValueError as e:
        st.error(f"Configuration Error: {e}")
        st.stop()

# Header
st.markdown('<div class="main-header">🔬 Enterprise Research Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Multi-Agent AI System for Research, Analysis & Reporting</div>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")

    research_mode = st.radio(
        "Research Mode:",
        ["Standard (LLM Knowledge)", "Hybrid (LLM + Fact Checking)", "Advanced (With Validation)"],
        help="Choose how research is conducted"
    )

    enable_pdf = st.checkbox("Generate PDF Report", value=True)
    show_confidence = st.checkbox("Show Confidence Scoring", value=True)
    show_metrics = st.checkbox("Show Performance Metrics", value=True)

    st.divider()

    st.header("📊 Statistics")
    st.metric("Total Queries", len(st.session_state.history))
    if st.session_state.history:
        avg_time = sum(h.get('duration', 0) for h in st.session_state.history) / len(st.session_state.history)
        st.metric("Avg Response Time", f"{avg_time:.1f}s")

    st.divider()

    st.header("📜 History")
    if st.session_state.history:
        for i, item in enumerate(reversed(st.session_state.history[-5:])):
            with st.expander(f"Query {len(st.session_state.history)-i}"):
                st.write(f"**Query:** {item.get('query', 'N/A')}")
                st.write(f"**Time:** {item.get('duration', 0):.1f}s")
    else:
        st.info("No queries yet")

# Main content
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("🔍 Research Query")

    # Example queries
    examples = [
        "What are the latest developments in quantum computing?",
        "Explain the impact of AI on healthcare",
        "How does blockchain technology work?"
    ]

    selected_example = st.selectbox("Try an example:", [""] + examples, label_visibility="collapsed")

    query = st.text_area(
        "Enter your research question:",
        value=selected_example if selected_example else "",
        height=100,
        placeholder="Ask any research question..."
    )

    if st.button("🚀 Start Research", type="primary", use_container_width=True):
        if query.strip():
            with st.spinner("🔬 Researching..."):
                start_time = datetime.now()

                # Choose research method based on mode
                if "Hybrid" in research_mode:
                    research_result = st.session_state.hybrid_researcher.process(query)
                    research_synthesis = research_result.get('synthesis', '')
                elif "Advanced" in research_mode:
                    research_result = st.session_state.hybrid_researcher.process(query)
                    research_synthesis = research_result.get('synthesis', '')
                else:
                    research_result = st.session_state.coordinator.process(query)
                    research_synthesis = research_result.get('results', {}).get('research_results', {}).get('synthesis', '')

                # Fact checking for Advanced mode
                validation = None
                if "Advanced" in research_mode:
                    validation = st.session_state.fact_checker.validate_research(
                        research_synthesis, query
                    )

                duration = (datetime.now() - start_time).total_seconds()

                result = {
                    'query': query,
                    'mode': research_mode,
                    'results': research_result,
                    'research_synthesis': research_synthesis,
                    'validation': validation,
                    'duration': duration,
                    'timestamp': datetime.now().isoformat(),
                    'success': True,
                    'needs_web_verification': research_result.get('needs_web_verification', [])
                }

                # Generate PDF if enabled
                if enable_pdf and result.get('success'):
                    try:
                        pdf_data = {
                            "title": "Research & Analysis Report",
                            "task": query,
                            "executive_summary": result.get('results', {}).get('summary_results', {}).get('executive_summary', ''),
                            "report": research_synthesis,
                            "full_summary": research_synthesis
                        }
                        pdf_result = st.session_state.pdf_generator.process(query, {"report_data": pdf_data})
                        result['pdf_path'] = pdf_result.get('filepath')
                    except Exception as e:
                        st.warning(f"PDF generation failed: {str(e)}")
                        result['pdf_error'] = str(e)

                st.session_state.history.append(result)
                st.session_state.current_result = result

                st.success(f"✅ Research completed in {duration:.1f} seconds!")
                st.rerun()
        else:
            st.error("Please enter a research question")

with col2:
    st.subheader("ℹ️ About")
    st.markdown("""
    <div class="info-box">
    <b>🎯 Capabilities:</b><br><br>
    • 🤖 Multi-Agent System<br>
    • 🧠 Memory Management<br>
    • 🔧 Tool Integration<br>
    • 📊 Quality Evaluation<br>
    • 📄 PDF Export<br>
    • ✅ Fact Checking<br>
    </div>
    """, unsafe_allow_html=True)

# Display results
if st.session_state.current_result:
    result = st.session_state.current_result

    st.divider()
    st.header("📋 Results")

    tab1, tab2, tab3, tab4 = st.tabs(["📄 Summary", "🔬 Research", "✅ Validation", "📥 Download"])

    with tab1:
        st.subheader("Executive Summary")
        summary = result.get('results', {}).get('summary_results', {}).get('executive_summary', '')
        if summary:
            st.markdown(summary)
        else:
            st.info("No summary available")

        if show_metrics and 'duration' in result:
            col_m1, col_m2, col_m3 = st.columns(3)
            col_m1.metric("⏱️ Duration", f"{result['duration']:.1f}s")
            col_m2.metric("📝 Mode", result.get('mode', 'N/A').split('(')[0].strip())
            if result.get('validation'):
                col_m3.metric("🎯 Confidence", f"{result['validation'].get('confidence_score', 'N/A')}/100")

    with tab2:
        st.subheader("Detailed Research Findings")
        research_synthesis = result.get('research_synthesis', '')
        if research_synthesis:
            st.markdown(research_synthesis)
        else:
            st.info("No research findings available")

        if result.get('needs_web_verification'):
            st.warning("⚠️ Some claims require real-time verification")
            with st.expander("View Claims Needing Verification"):
                for claim in result['needs_web_verification'][:5]:
                    st.markdown(f"- {claim}")

    with tab3:
        if 'validation' in result and result['validation']:
            st.subheader("Fact-Checking & Validation")

            validation = result['validation']
            conf_score = validation.get('confidence_score', 50)

            st.progress(conf_score / 100)

            if conf_score >= 75:
                st.success(f"**High Confidence:** {conf_score}/100")
            elif conf_score >= 50:
                st.warning(f"**Medium Confidence:** {conf_score}/100")
            else:
                st.error(f"**Low Confidence:** {conf_score}/100")

            with st.expander("📊 Detailed Validation Report", expanded=True):
                st.markdown(validation.get('validation_report', 'No validation report'))

            if validation.get('requires_web_verification'):
                st.info("💡 **Recommendation:** Some claims should be verified with current web sources for complete accuracy.")
        else:
            st.info("Enable 'Advanced' mode to see fact-checking and validation")

    with tab4:
        st.subheader("Export Options")

        # PDF Download
        pdf_available = False
        if result.get('pdf_path'):
            pdf_path = Path(result['pdf_path'])
            if pdf_path.exists():
                pdf_available = True
                with open(pdf_path, 'rb') as f:
                    pdf_bytes = f.read()

                st.download_button(
                    label="📥 Download PDF Report",
                    data=pdf_bytes,
                    file_name=f"research_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    type="primary"
                )
                st.success(f"✅ PDF generated: {pdf_path.name}")

        if not pdf_available:
            if result.get('pdf_error'):
                st.error(f"❌ PDF generation failed: {result.get('pdf_error')}")
            else:
                st.info("💡 PDF generation was disabled or failed. Enable 'Generate PDF Report' in sidebar and run a new query.")

        st.divider()
        st.markdown("**📄 Alternative Formats:**")

        # JSON Download
        import json
        result_json = json.dumps(result, indent=2, default=str)
        st.download_button(
            label="📥 Download JSON Data",
            data=result_json,
            file_name=f"research_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
            mime="application/json",
            use_container_width=True
        )

        # Markdown Download
        markdown_content = f"""# Research Report

**Query:** {result.get('query', 'N/A')}
**Date:** {result.get('timestamp', 'N/A')}
**Duration:** {result.get('duration', 0):.1f}s
**Mode:** {result.get('mode', 'N/A')}

## Summary

{result.get('results', {}).get('summary_results', {}).get('executive_summary', 'N/A')}

## Research Findings

{result.get('research_synthesis', 'N/A')}

---
*Generated by Enterprise Research Assistant*
"""
        st.download_button(
            label="📥 Download Markdown",
            data=markdown_content,
            file_name=f"research_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            use_container_width=True
        )
