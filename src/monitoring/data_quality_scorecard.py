
import pandas as pd
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def generate_scorecard():

    # Load source, valid and rejected datasets
    source_file = PROJECT_ROOT / "data" / "sales_orders.csv"
    valid_file = PROJECT_ROOT / "data" / "transformed_sales_orders.csv"
    rejected_file = PROJECT_ROOT / "rejected_sales_orders.csv"

    source = pd.read_csv(source_file)
    valid = pd.read_csv(valid_file)
    rejected = pd.read_csv(rejected_file)

    # Record counts
    total_records = len(source)
    valid_records = len(valid)
    rejected_records = len(rejected)

    # Overall data quality score
    quality_score = (
        (valid_records / total_records) * 100
        if total_records > 0 else 0
    )

    # Duplicate order IDs
    duplicate_orders = int(
        source["order_id"].duplicated().sum()
    )

    # Missing values
    missing_values = int(
        source.isnull().sum().sum()
    )

    # Validate quantity and unit price
    quantity_values = pd.to_numeric(
        source["quantity"], errors="coerce"
    )

    price_values = pd.to_numeric(
        source["unit_price"], errors="coerce"
    )

    invalid_quantity = int(
        (quantity_values.isna() | (quantity_values < 1)).sum()
    )

    invalid_price = int(
        (price_values.isna() | (price_values <= 0)).sum()
    )

    # Load master datasets
    customers = pd.read_csv(
        PROJECT_ROOT / "data" / "customers.csv"
    )

    products = pd.read_csv(
        PROJECT_ROOT / "data" / "products.csv"
    )

    stores = pd.read_csv(
        PROJECT_ROOT / "data" / "stores.csv"
    )

    # Validate customer, product and store references
    invalid_customer_refs = int(
        (~source["customer_id"].isin(customers["customer_id"])).sum()
    )

    invalid_product_refs = int(
        (~source["product_id"].isin(products["product_id"])).sum()
    )

    invalid_store_refs = int(
        (~source["store_id"].isin(stores["store_id"])).sum()
    )

    # Create data quality scorecard
    scorecard = pd.DataFrame([
        ["Total Source Records", total_records],
        ["Valid Records", valid_records],
        ["Rejected Records", rejected_records],
        ["Data Quality Score (%)", round(quality_score, 2)],
        ["Duplicate Order IDs", duplicate_orders],
        ["Missing Values", missing_values],
        ["Invalid Quantities", invalid_quantity],
        ["Invalid Unit Prices", invalid_price],
        ["Invalid Customer References", invalid_customer_refs],
        ["Invalid Product References", invalid_product_refs],
        ["Invalid Store References", invalid_store_refs]
    ], columns=["Quality Metric", "Value"])

    # Save scorecard
    output_folder = PROJECT_ROOT / "reports" / "scorecards"
    output_folder.mkdir(parents=True, exist_ok=True)

    output_file = output_folder / "data_quality_scorecard.csv"
    scorecard.to_csv(output_file, index=False)

    # Display results
    print("\nDATA QUALITY SCORECARD")
    print("=" * 40)
    print(scorecard.to_string(index=False))

    print("\nScorecard saved to:", output_file)


if __name__ == "__main__":
    generate_scorecard()
