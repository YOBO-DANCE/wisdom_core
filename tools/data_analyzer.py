import pandas as pd
import json
from pathlib import Path

class DataAnalyzer:
    def __init__(self, sandbox_dir="sandbox_env"):
        """
        Binds to the data directory in our sandbox.
        """
        self.data_dir = Path(sandbox_dir).resolve() / "data"

    def analyze_dataset(self, filename: str) -> str:
        """
        Reads a CSV or Parquet file and extracts a dense, token-light 
        summary for the LLM to read before planning its code.
        """
        file_path = self.data_dir / filename
        
        if not file_path.exists():
            return f"Error: Dataset '{filename}' not found in {self.data_dir}"

        try:
            print(f"\n🔍 Analyzing dataset: {filename}...")
            # Detect file type and load a sample
            if filename.endswith('.csv'):
                df = pd.read_csv(file_path)
            elif filename.endswith('.parquet'):
                df = pd.read_parquet(file_path)
            else:
                return f"Error: Unsupported file format. Please use .csv or .parquet."

            # 1. Get fundamental shape
            row_count, col_count = df.shape

            # 2. Extract column metadata (Types and Null counts)
            columns_info = {}
            for col in df.columns:
                columns_info[col] = {
                    "dtype": str(df[col].dtype),
                    "missing_values": int(df[col].isnull().sum())
                }

            # 3. Grab a tiny sample of the data (first 3 rows) to show the AI what it looks like
            # We convert it to a dictionary so it formats cleanly into JSON
            sample_data = df.head(3).to_dict(orient="records")

            # 4. Compile the dense summary
            summary = {
                "dataset_name": filename,
                "shape": {"rows": row_count, "columns": col_count},
                "schema": columns_info,
                "sample_data": sample_data
            }

            print("✅ Dataset analysis complete.")
            # Return as a formatted JSON string (LLMs are exceptionally good at reading JSON)
            return json.dumps(summary, indent=2)

        except Exception as e:
            return f"Error analyzing data: {str(e)}"