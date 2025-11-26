"""Data analysis tools."""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class DataAnalysisTool:
    """Tool for analyzing data."""

    def __init__(self, data_dir: Path):
        self.data_dir = data_dir

    def load_csv(self, filepath: str) -> Optional[pd.DataFrame]:
        """Load a CSV file."""
        try:
            full_path = self.data_dir / filepath
            df = pd.DataFrame(pd.read_csv(full_path))
            logger.info(f"Loaded CSV: {filepath} with shape {df.shape}")
            return df
        except Exception as e:
            logger.error(f"Failed to load CSV {filepath}: {e}")
            return None

    def analyze_dataframe(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate basic analysis of a dataframe."""
        try:
            analysis = {
                "shape": df.shape,
                "columns": list(df.columns),
                "dtypes": df.dtypes.astype(str).to_dict(),
                "missing_values": df.isnull().sum().to_dict(),
                "numeric_summary": {},
                "sample_rows": df.head(5).to_dict(orient='records')
            }

            # Get numeric column statistics
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                analysis["numeric_summary"] = df[numeric_cols].describe().to_dict()

            return analysis

        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            return {"error": str(e)}

    def calculate_statistics(self, data: List[float]) -> Dict[str, float]:
        """Calculate statistics for a list of numbers."""
        try:
            arr = np.array(data)
            return {
                "mean": float(np.mean(arr)),
                "median": float(np.median(arr)),
                "std": float(np.std(arr)),
                "min": float(np.min(arr)),
                "max": float(np.max(arr)),
                "count": len(arr)
            }
        except Exception as e:
            logger.error(f"Statistics calculation failed: {e}")
            return {"error": str(e)}

    def filter_data(self, df: pd.DataFrame, condition: str) -> Optional[pd.DataFrame]:
        """Filter dataframe based on a condition."""
        try:
            # Simple query support
            filtered_df = df.query(condition)
            logger.info(f"Filtered data: {len(filtered_df)} rows remaining")
            return filtered_df
        except Exception as e:
            logger.error(f"Filtering failed: {e}")
            return None

    def aggregate_data(
        self,
        df: pd.DataFrame,
        group_by: str,
        agg_column: str,
        agg_func: str = "mean"
    ) -> Optional[pd.DataFrame]:
        """Aggregate data by a column."""
        try:
            result = df.groupby(group_by)[agg_column].agg(agg_func).reset_index()
            logger.info(f"Aggregated data by {group_by}")
            return result
        except Exception as e:
            logger.error(f"Aggregation failed: {e}")
            return None

    def save_results(self, data: Any, filename: str, format: str = "json"):
        """Save analysis results."""
        try:
            output_path = self.data_dir / filename

            if format == "json":
                if isinstance(data, pd.DataFrame):
                    data = data.to_dict(orient='records')
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2)

            elif format == "csv" and isinstance(data, pd.DataFrame):
                data.to_csv(output_path, index=False)

            logger.info(f"Saved results to {filename}")
            return True

        except Exception as e:
            logger.error(f"Failed to save results: {e}")
            return False

    def get_tool_description(self) -> Dict[str, Any]:
        """Get tool description for LLM."""
        return {
            "name": "data_analysis",
            "description": "Analyze data, calculate statistics, filter and aggregate datasets",
            "parameters": {
                "action": {
                    "type": "string",
                    "description": "Action to perform: analyze, calculate_stats, filter, aggregate"
                },
                "data": {
                    "type": "object",
                    "description": "Data to analyze"
                }
            }
        }
