
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SRC_FOLDER = PROJECT_ROOT / "src"

sys.path.insert(0, str(SRC_FOLDER))

from config_loader import load_config
from pipeline.pipeline_logger import setup_logger
from pipeline.pipeline_utils import generate_run_id, get_current_timestamp


def run_pipeline():

    logger = setup_logger()

    run_id = generate_run_id()
    start_time = get_current_timestamp()

    print("\n" + "=" * 55)
    print("NOVAMART ETL PIPELINE - H TO M")
    print("=" * 55)

    logger.info("Pipeline started")
    logger.info("Run ID: %s", run_id)

    try:
        # TASK H: Load configuration
        config = load_config()

        print("\nTASK H: Configuration loaded")
        print("Batch:", config["batch_name"])

        logger.info("Configuration loaded successfully")

        # TASK I: Reusable pipeline structure
        print("\nTASK I: Reusable pipeline structure ready")

        logger.info("Reusable pipeline structure initialized")

        # TASK J: Incremental loading verification
        from incremental_loading.incremental_loader import (
            identify_new_records,
            get_incremental_summary
        )

        import pandas as pd

        batch1 = pd.read_csv(config["source_files"]["sales"])
        batch2 = pd.read_csv(config["second_batch"])

        new_records = identify_new_records(batch2, batch1)

        incremental_summary = get_incremental_summary(
            batch2, batch1, new_records
        )

        print("\nTASK J: Incremental Loading")
        for key, value in incremental_summary.items():
            print(f"{key.replace('_', ' ').title()}: {value}")

        logger.info("Incremental loading verification completed")

        # TASK K: Data Quality Scorecard
        from monitoring.data_quality_scorecard import generate_scorecard

        print("\nTASK K: Data Quality Scorecard")
        generate_scorecard()

        logger.info("Data quality scorecard generated")

        # TASK L: Pipeline Run Summary
        from monitoring.pipeline_run_summary import generate_run_summary

        print("\nTASK L: Pipeline Run Summary")
        generate_run_summary()

        logger.info("Pipeline run summary generated")

        # TASK M: Read-only warehouse verification
        import mysql.connector
        import os

        connection = mysql.connector.connect(
            host=config["database"]["host"],
            port=config["database"]["port"],
            user=config["database"]["user"],
            password=os.getenv("MYSQL_PASSWORD"),
            database=config["database"]["database"]
        )

        cursor = connection.cursor()

        tables = [
            "customers",
            "products",
            "stores",
            "sales",
            "etl_run_log",
            "rejected_records"
        ]

        print("\nTASK M: Post-Load Verification")
        print("-" * 40)

        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            print(f"{table}: {cursor.fetchone()[0]}")

        cursor.execute("""
            SELECT source_count, valid_count,
                   rejected_count, loaded_count
            FROM etl_run_log
            ORDER BY run_id DESC
            LIMIT 1
        """)

        result = cursor.fetchone()

        if result:
            source, valid, rejected, loaded = result

            print("\nRECONCILIATION")
            print("Source:", source)
            print("Valid:", valid)
            print("Rejected:", rejected)
            print("Loaded:", loaded)
            print("Valid + Rejected = Source:", valid + rejected == source)
            print("Valid = Loaded:", valid == loaded)

        cursor.close()
        connection.close()

        logger.info("Post-load verification completed")

        print("\n" + "=" * 55)
        print("H-M PIPELINE VERIFICATION COMPLETED")
        print("Run ID:", run_id)
        print("Start Time:", start_time)
        print("End Time:", get_current_timestamp())
        print("=" * 55)

    except Exception:
        logger.exception("H-M pipeline verification failed")
        raise


if __name__ == "__main__":
    run_pipeline()
