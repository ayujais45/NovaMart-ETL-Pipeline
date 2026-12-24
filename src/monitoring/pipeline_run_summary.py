
import pandas as pd
import mysql.connector
import os
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def generate_run_summary():

    print("\nPIPELINE RUN SUMMARY")
    print("=" * 50)

    try:
        # Connect to MySQL
        connection = mysql.connector.connect(
            host="localhost",
            port=3306,
            user="root",
            password=os.getenv("MYSQL_PASSWORD"),
            database="NovaMart_ETL_DB"
        )

        query = """
            SELECT
                run_id,
                status,
                start_time,
                end_time,
                source_count,
                valid_count,
                rejected_count,
                loaded_count,
                error_details
            FROM etl_run_log
            ORDER BY run_id DESC
        """

        # Fetch pipeline run records
        summary = pd.read_sql(query, connection)

        connection.close()

        if summary.empty:
            print("No pipeline run records found.")
            return

        # Calculate duration where timestamps are available
        summary["duration_seconds"] = (
            pd.to_datetime(summary["end_time"]) -
            pd.to_datetime(summary["start_time"])
        ).dt.total_seconds()

        # Save report
        output_folder = PROJECT_ROOT / "reports" / "run_summaries"
        output_folder.mkdir(parents=True, exist_ok=True)

        output_file = output_folder / "pipeline_run_summary.csv"
        summary.to_csv(output_file, index=False)

        print(summary.to_string(index=False))
        print("\nTotal Pipeline Runs:", len(summary))
        print("\nRun summary saved to:", output_file)

    except Exception as error:
        print("Unable to generate pipeline run summary.")
        print("Error:", error)


if __name__ == "__main__":
    generate_run_summary()
