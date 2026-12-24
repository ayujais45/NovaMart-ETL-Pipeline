
# ============================================================
# DAY 04 ETL PIPELINE HACKATHON
# TASK A: EXTRACT AND PROFILE DATA
# ============================================================

import pandas as pd
import os

# Dataset folder path
data_path = "data"

# ------------------------------------------------------------
# STEP 1: EXTRACT ALL FOUR CSV FILES
# ------------------------------------------------------------

sales_orders = pd.read_csv(
    os.path.join(data_path, "sales_orders.csv")
)

customers = pd.read_csv(
    os.path.join(data_path, "customers.csv")
)

products = pd.read_csv(
    os.path.join(data_path, "products.csv")
)

stores = pd.read_csv(
    os.path.join(data_path, "stores.csv")
)

# ------------------------------------------------------------
# STEP 2: STORE DATASETS IN A DICTIONARY
# ------------------------------------------------------------

datasets = {
    "Sales Orders": sales_orders,
    "Customers": customers,
    "Products": products,
    "Stores": stores
}

# ------------------------------------------------------------
# STEP 3: PROFILE EACH DATASET
# ------------------------------------------------------------

for name, df in datasets.items():

    print("\n" + "=" * 60)
    print(f"DATASET PROFILE: {name}")
    print("=" * 60)

    # Row and column count
    print("\nTotal Rows:", df.shape[0])
    print("Total Columns:", df.shape[1])

    # Column names
    print("\nColumn Names:")
    print(df.columns.tolist())

    # Data types
    print("\nData Types:")
    print(df.dtypes)

    # Null counts
    print("\nNull Counts:")
    print(df.isnull().sum())

    # Duplicate counts
    print("\nDuplicate Rows:")
    print(df.duplicated().sum())

    # Sample records
    print("\nSample Records:")
    print(df.head())

# ------------------------------------------------------------
# STEP 4: CREATE SOURCE PROFILING SUMMARY
# ------------------------------------------------------------

profile_summary = []

for name, df in datasets.items():

    profile_summary.append({
        "dataset_name": name,
        "total_rows": df.shape[0],
        "total_columns": df.shape[1],
        "total_null_values": df.isnull().sum().sum(),
        "duplicate_rows": df.duplicated().sum()
    })

profile_summary_df = pd.DataFrame(profile_summary)

# Display profiling summary
print("\n" + "=" * 60)
print("SOURCE PROFILING SUMMARY")
print("=" * 60)

print(profile_summary_df)

# Save profiling summary
profile_summary_df.to_csv(
    "source_profiling_summary.csv",
    index=False
)

print("\nSource profiling summary saved successfully.")






# ============================================================
# TASK B: VALIDATE AND QUARANTINE DATA
# ============================================================

# ------------------------------------------------------------
# STEP 1: PREPARE SALES DATA
# ------------------------------------------------------------

sales_validation = sales_orders.copy()

# Convert columns to appropriate data types
sales_validation["quantity"] = pd.to_numeric(
    sales_validation["quantity"],
    errors="coerce"
)

sales_validation["unit_price"] = pd.to_numeric(
    sales_validation["unit_price"],
    errors="coerce"
)

sales_validation["discount"] = pd.to_numeric(
    sales_validation["discount"],
    errors="coerce"
)

# Validate order date
sales_validation["order_date"] = pd.to_datetime(
    sales_validation["order_date"],
    errors="coerce"
)

# ------------------------------------------------------------
# STEP 2: CREATE REJECTION REASONS
# ------------------------------------------------------------

sales_validation["rejection_reason"] = ""

# Mandatory field validation
mandatory_columns = [
    "order_id",
    "order_date",
    "customer_id",
    "product_id",
    "quantity",
    "unit_price",
    "discount",
    "store_id"
]

for column in mandatory_columns:

    invalid = (
        sales_validation[column].isna()
        | sales_validation[column].astype(str).str.strip().eq("")
    )

    sales_validation.loc[invalid, "rejection_reason"] += (
        f"Missing {column}; "
    )

# ------------------------------------------------------------
# STEP 3: VALIDATE ORDER ID
# ------------------------------------------------------------

duplicate_orders = sales_validation["order_id"].duplicated(
    keep=False
)

sales_validation.loc[
    duplicate_orders,
    "rejection_reason"
] += "Duplicate order_id; "

# ------------------------------------------------------------
# STEP 4: VALIDATE QUANTITY
# ------------------------------------------------------------

invalid_quantity = (
    sales_validation["quantity"].isna()
    | (sales_validation["quantity"] <= 0)
    | (sales_validation["quantity"] % 1 != 0)
)

sales_validation.loc[
    invalid_quantity,
    "rejection_reason"
] += "Quantity must be a positive whole number; "

# ------------------------------------------------------------
# STEP 5: VALIDATE UNIT PRICE
# ------------------------------------------------------------

invalid_price = (
    sales_validation["unit_price"].isna()
    | (sales_validation["unit_price"] <= 0)
)

sales_validation.loc[
    invalid_price,
    "rejection_reason"
] += "Unit price must be greater than zero; "

# ------------------------------------------------------------
# STEP 6: VALIDATE DISCOUNT
# ------------------------------------------------------------

gross_amount = (
    sales_validation["quantity"]
    * sales_validation["unit_price"]
)

invalid_discount = (
    sales_validation["discount"].isna()
    | (sales_validation["discount"] < 0)
    | (sales_validation["discount"] > gross_amount)
)

sales_validation.loc[
    invalid_discount,
    "rejection_reason"
] += "Invalid discount amount; "

# ------------------------------------------------------------
# STEP 7: VALIDATE ORDER DATE
# ------------------------------------------------------------

invalid_date = sales_validation["order_date"].isna()

sales_validation.loc[
    invalid_date,
    "rejection_reason"
] += "Invalid order date; "

# ------------------------------------------------------------
# STEP 8: VALIDATE CUSTOMER REFERENCE
# ------------------------------------------------------------

valid_customer_ids = set(customers["customer_id"])

invalid_customer = ~sales_validation["customer_id"].isin(
    valid_customer_ids
)

sales_validation.loc[
    invalid_customer,
    "rejection_reason"
] += "Unknown customer_id; "

# ------------------------------------------------------------
# STEP 9: VALIDATE PRODUCT REFERENCE
# ------------------------------------------------------------

valid_product_ids = set(products["product_id"])

invalid_product = ~sales_validation["product_id"].isin(
    valid_product_ids
)

sales_validation.loc[
    invalid_product,
    "rejection_reason"
] += "Unknown product_id; "

# Flag inactive products for review
inactive_product_ids = set(
    products.loc[
        products["active_flag"].astype(str).str.strip().str.upper() == "N",
        "product_id"
    ]
)

inactive_product = sales_validation["product_id"].isin(
    inactive_product_ids
)

sales_validation.loc[
    inactive_product,
    "rejection_reason"
] += "Inactive product - review; "

# ------------------------------------------------------------
# STEP 10: VALIDATE STORE REFERENCE
# ------------------------------------------------------------

valid_store_ids = set(stores["store_id"])

invalid_store = ~sales_validation["store_id"].isin(
    valid_store_ids
)

sales_validation.loc[
    invalid_store,
    "rejection_reason"
] += "Unknown store_id; "

# ------------------------------------------------------------
# STEP 11: SEPARATE VALID AND REJECTED RECORDS
# ------------------------------------------------------------

valid_sales_orders = sales_validation[
    sales_validation["rejection_reason"] == ""
].copy()

rejected_sales_orders = sales_validation[
    sales_validation["rejection_reason"] != ""
].copy()

# ------------------------------------------------------------
# STEP 12: SAVE OUTPUT FILES
# ------------------------------------------------------------

valid_sales_orders.to_csv(
    "valid_sales_orders.csv",
    index=False
)

rejected_sales_orders.to_csv(
    "rejected_sales_orders.csv",
    index=False
)

# ------------------------------------------------------------
# STEP 13: DISPLAY VALIDATION SUMMARY
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("TASK B: VALIDATION SUMMARY")
print("=" * 60)

print("Total Source Records:", len(sales_validation))
print("Valid Records:", len(valid_sales_orders))
print("Rejected Records:", len(rejected_sales_orders))

print("\nRejection Reasons:")
print(
    rejected_sales_orders["rejection_reason"]
    .value_counts()
)

print("\nSample Valid Records:")
print(valid_sales_orders.head())

print("\nSample Rejected Records:")
print(
    rejected_sales_orders[
        ["order_id", "quantity", "unit_price",
         "discount", "rejection_reason"]
    ].head(10)
)

print("\nValid records saved to valid_sales_orders.csv")
print("Rejected records saved to rejected_sales_orders.csv")

print("\nTASK B COMPLETED SUCCESSFULLY")



# ============================================================
# TASK C: TRANSFORM AND STANDARDISE DATA
# ============================================================

# Work with valid records from Task B
transformed_sales = valid_sales_orders.copy()

# Remove the rejection_reason column (not required in final output)
if "rejection_reason" in transformed_sales.columns:
    transformed_sales = transformed_sales.drop(columns=["rejection_reason"])


# ------------------------------------------------------------
# 1. Standardise column names
# ------------------------------------------------------------

def standardise_column_names(df):
    df = df.copy()
    df.columns = (
        df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )
    return df


transformed_sales = standardise_column_names(transformed_sales)
customers_clean = standardise_column_names(customers.copy())
products_clean = standardise_column_names(products.copy())
stores_clean = standardise_column_names(stores.copy())


# ------------------------------------------------------------
# 2. Trim text values
# ------------------------------------------------------------

def trim_text_values(df):
    df = df.copy()

    for column in df.select_dtypes(include="object").columns:
        df[column] = df[column].astype("string").str.strip()

    return df


transformed_sales = trim_text_values(transformed_sales)
customers_clean = trim_text_values(customers_clean)
products_clean = trim_text_values(products_clean)
stores_clean = trim_text_values(stores_clean)


# ------------------------------------------------------------
# 3. Normalise city and category values
# ------------------------------------------------------------

customers_clean["city"] = (
    customers_clean["city"].str.title()
)

stores_clean["city"] = (
    stores_clean["city"].str.title()
)

products_clean["category"] = (
    products_clean["category"].str.title()
)


# ------------------------------------------------------------
# 4. Convert dates and numeric columns
# ------------------------------------------------------------

transformed_sales["order_date"] = pd.to_datetime(
    transformed_sales["order_date"],
    errors="coerce"
)

transformed_sales["quantity"] = pd.to_numeric(
    transformed_sales["quantity"],
    errors="coerce"
)

transformed_sales["unit_price"] = pd.to_numeric(
    transformed_sales["unit_price"],
    errors="coerce"
)

transformed_sales["discount"] = pd.to_numeric(
    transformed_sales["discount"],
    errors="coerce"
)

customers_clean["registration_date"] = pd.to_datetime(
    customers_clean["registration_date"],
    errors="coerce"
)

products_clean["standard_price"] = pd.to_numeric(
    products_clean["standard_price"],
    errors="coerce"
)


# ------------------------------------------------------------
# 5. Join customer master data
# ------------------------------------------------------------

transformed_sales = transformed_sales.merge(
    customers_clean[
        ["customer_id", "customer_name", "email", "city",
         "registration_date"]
    ].rename(columns={
        "city": "customer_city"
    }),
    on="customer_id",
    how="left"
)


# ------------------------------------------------------------
# 6. Join product master data
# ------------------------------------------------------------

transformed_sales = transformed_sales.merge(
    products_clean[
        ["product_id", "product_name", "category",
         "standard_price", "active_flag"]
    ],
    on="product_id",
    how="left"
)


# ------------------------------------------------------------
# 7. Join store master data
# ------------------------------------------------------------

transformed_sales = transformed_sales.merge(
    stores_clean[
        ["store_id", "store_name", "city", "region"]
    ].rename(columns={
        "city": "store_city"
    }),
    on="store_id",
    how="left"
)


# ------------------------------------------------------------
# 8. Calculate gross amount and net sales
# ------------------------------------------------------------

transformed_sales["gross_amount"] = (
    transformed_sales["quantity"] *
    transformed_sales["unit_price"]
)

transformed_sales["net_sales"] = (
    transformed_sales["gross_amount"] -
    transformed_sales["discount"]
)


# ------------------------------------------------------------
# 9. Save transformed dataset
# ------------------------------------------------------------

transformed_sales.to_csv(
    os.path.join(data_path, "transformed_sales_orders.csv"),
    index=False
)


# ------------------------------------------------------------
# 10. Display transformation summary
# ------------------------------------------------------------

print("\n" + "=" * 60)
print("TASK C: TRANSFORMATION SUMMARY")
print("=" * 60)

print("Valid Records Before Transformation:",
      len(valid_sales_orders))

print("Records After Transformation:",
      len(transformed_sales))

print("Total Columns:",
      len(transformed_sales.columns))

print("\nTransformed Columns:")
print(transformed_sales.columns.tolist())

print("\nSample Transformed Records:")
print(transformed_sales.head())

print("\nGross Amount and Net Sales:")
print(
    transformed_sales[
        ["order_id", "quantity", "unit_price",
         "discount", "gross_amount", "net_sales"]
    ].head()
)

print("\nTransformed file saved successfully:")
print("data/transformed_sales_orders.csv")
