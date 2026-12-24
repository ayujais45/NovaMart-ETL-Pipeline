
import logging
from pathlib import Path


def setup_logger():
    """
    Create a reusable logger for the ETL pipeline.
    """

    project_root = Path(__file__).resolve().parents[2]
    log_folder = project_root / "reports" / "logs"

    log_folder.mkdir(parents=True, exist_ok=True)

    log_file = log_folder / "pipeline.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler()
        ],
        force=True
    )

    return logging.getLogger("NovaMart_ETL")
