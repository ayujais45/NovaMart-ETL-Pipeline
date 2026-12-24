
import pandas as pd


def identify_new_records(batch_data, existing_data):
    """
    Identify new records by comparing order IDs.
    """

    batch_data = batch_data.copy()
    existing_data = existing_data.copy()

    # Remove duplicate IDs within the incoming batch
    batch_data = batch_data.drop_duplicates(
        subset=["order_id"],
        keep="first"
    )

    existing_ids = set(
        existing_data["order_id"].astype(str)
    )

    # Select only records not present in existing data
    new_records = batch_data[
        ~batch_data["order_id"].astype(str).isin(existing_ids)
    ].copy()

    return new_records


def get_incremental_summary(batch_data, existing_data, new_records):
    """
    Generate a summary of incremental loading.
    """

    existing_ids = set(
        existing_data["order_id"].astype(str)
    )

    batch_ids = batch_data["order_id"].astype(str)

    return {
        "incoming_records": len(batch_data),
        "existing_records": int(batch_ids.isin(existing_ids).sum()),
        "new_records": len(new_records),
        "duplicate_records": int(batch_data["order_id"].duplicated().sum())
    }
