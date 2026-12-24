
import pandas as pd

from incremental_loader import (
    identify_new_records,
    get_incremental_summary
)


def main():

    # Load Batch 1 and Batch 2
    batch1 = pd.read_csv("data/sales_orders.csv")
    batch2 = pd.read_csv("data/sales_orders_batch2.csv")

    # Identify new records in Batch 2
    new_records = identify_new_records(batch2, batch1)

    # Generate incremental loading summary
    summary = get_incremental_summary(
        batch2,
        batch1,
        new_records
    )

    print("\nINCREMENTAL LOADING SUMMARY")
    print("---------------------------")

    for key, value in summary.items():
        print(f"{key.replace('_', ' ').title()}: {value}")

    print("\nSample New Orders:")
    print(new_records.head())

    print("\nIncremental comparison test completed.")


if __name__ == "__main__":
    main()
