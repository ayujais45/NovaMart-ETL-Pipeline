
# ============================================================
# TASK E: LOAD WITH RUN CONTROL
# TASK G: RECOVER AND RE-RUN
# Database: NovaMart_ETL_DB
# ============================================================

import os
import json
import pandas as pd
import mysql.connector
from datetime import datetime

# ------------------------------------------------------------
# FILE PATHS
# ------------------------------------------------------------

data_path = "data"

source_file = os.path.join(data_path, "sales_orders.csv")
valid_file = os.path.join(data_path, "transformed_sales_orders.csv")
rejected_file = "rejected_sales_orders.csv"

# ------------------------------------------------------------
# MYSQL CONNECTION
# ------------------------------------------------------------

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("MYSQL_PASSWORD"),
    database="NovaMart_ETL_DB"
)

cursor = connection.cursor()

# ------------------------------------------------------------
# INITIAL VALUES
# ------------------------------------------------------------

run_id = None
loaded_count = 0
error_details = None
start_time = datetime.now()

# ------------------------------------------------------------
# LOAD CSV FILES
# ------------------------------------------------------------

source_sales = pd.read_csv(source_file)
valid_sales = pd.read_csv(valid_file)
rejected_sales = pd.read_csv(rejected_file)

customers = pd.read_csv(
    os.path.join(data_path, "customers.csv")
)

products = pd.read_csv(
    os.path.join(data_path, "products.csv")
)

stores = pd.read_csv(
    os.path.join(data_path, "stores.csv")
)

source_count = len(source_sales)
valid_count = len(valid_sales)
rejected_count = len(rejected_sales)

print("=" * 60)
print("TASK E: ETL LOAD WITH RUN CONTROL")
print("=" * 60)

print(f"Source Count: {source_count}")
print(f"Valid Count: {valid_count}")
print(f"Rejected Count: {rejected_count}")

# ------------------------------------------------------------
# CREATE ETL RUN LOG
# ------------------------------------------------------------

cursor.execute("""
    INSERT INTO etl_run_log (
        status,
        start_time,
        source_count,
        valid_count,
        rejected_count,
        loaded_count
    )
    VALUES (
        'running',
        %s,
        %s,
        %s,
        %s,
        0
    )
""", (
    start_time,
    source_count,
    valid_count,
    rejected_count
))

run_id = cursor.lastrowid
connection.commit()

print(f"\nETL Run ID: {run_id}")
print("ETL Status: running")

# ------------------------------------------------------------
# MAIN ETL PROCESS
# ------------------------------------------------------------

try:

    # --------------------------------------------------------
    # LOAD CUSTOMERS
    # --------------------------------------------------------

    for _, row in customers.iterrows():

        cursor.execute("""
            INSERT INTO customers (
                customer_id,
                customer_name,
                email,
                city,
                registration_date
            )
            VALUES (%s, %s, %s, %s, %s)

            ON DUPLICATE KEY UPDATE
                customer_name = VALUES(customer_name),
                email = VALUES(email),
                city = VALUES(city),
                registration_date = VALUES(registration_date)
        """, (
            row["customer_id"],
            row["customer_name"],
            row["email"],
            row["city"],
            pd.to_datetime(
                row["registration_date"],
                errors="coerce"
            ).date()
        ))

    connection.commit()
    print("Customers loaded successfully.")

    # --------------------------------------------------------
    # LOAD PRODUCTS
    # --------------------------------------------------------

    for _, row in products.iterrows():

        cursor.execute("""
            INSERT INTO products (
                product_id,
                product_name,
                category,
                standard_price,
                active_flag
            )
            VALUES (%s, %s, %s, %s, %s)

            ON DUPLICATE KEY UPDATE
                product_name = VALUES(product_name),
                category = VALUES(category),
                standard_price = VALUES(standard_price),
                active_flag = VALUES(active_flag)
        """, (
            row["product_id"],
            row["product_name"],
            row["category"],
            float(row["standard_price"]),
            str(row["active_flag"])
        ))

    connection.commit()
    print("Products loaded successfully.")

    # --------------------------------------------------------
    # LOAD STORES
    # --------------------------------------------------------

    for _, row in stores.iterrows():

        cursor.execute("""
            INSERT INTO stores (
                store_id,
                store_name,
                city,
                region
            )
            VALUES (%s, %s, %s, %s)

            ON DUPLICATE KEY UPDATE
                store_name = VALUES(store_name),
                city = VALUES(city),
                region = VALUES(region)
        """, (
            row["store_id"],
            row["store_name"],
            row["city"],
            row["region"]
        ))

    connection.commit()
    print("Stores loaded successfully.")

    # --------------------------------------------------------
    # LOAD VALID SALES
    # --------------------------------------------------------

    for _, row in valid_sales.iterrows():

        cursor.execute("""
            INSERT IGNORE INTO sales (
                order_id,
                order_date,
                customer_id,
                product_id,
                store_id,
                quantity,
                unit_price,
                discount,
                gross_amount,
                net_sales
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            row["order_id"],
            pd.to_datetime(row["order_date"]).date(),
            row["customer_id"],
            row["product_id"],
            row["store_id"],
            float(row["quantity"]),
            float(row["unit_price"]),
            float(row["discount"]),
            float(row["gross_amount"]),
            float(row["net_sales"])
        ))

        if cursor.rowcount == 1:
            loaded_count += 1

    connection.commit()

    print("Sales records loaded successfully.")

    # --------------------------------------------------------
    # LOAD REJECTED RECORDS
    # --------------------------------------------------------

    for _, row in rejected_sales.iterrows():

        raw_data = row.to_dict()

        for key, value in raw_data.items():

            if pd.isna(value):
                raw_data[key] = None

        cursor.execute("""
            INSERT INTO rejected_records (
                run_id,
                order_id,
                rejection_reason,
                raw_data
            )
            VALUES (%s, %s, %s, %s)
        """, (
            run_id,
            row.get("order_id"),
            row["rejection_reason"],
            json.dumps(raw_data, default=str)
        ))

    connection.commit()

    print("Rejected records loaded successfully.")

    # --------------------------------------------------------
    # TASK G: RECOVERY AND RE-RUN VERIFICATION
    # --------------------------------------------------------

    # Get all order IDs expected from valid transformed data

    expected_order_ids = set(
        valid_sales["order_id"].astype(str)
    )

    # Get all order IDs currently present in MySQL sales table

    cursor.execute("""
        SELECT order_id
        FROM sales
    """)

    warehouse_order_ids = set(
        str(row[0]) for row in cursor.fetchall()
    )

    # Identify existing, missing and duplicate expected records

    existing_valid_ids = (
        expected_order_ids & warehouse_order_ids
    )

    missing_order_ids = (
        expected_order_ids - warehouse_order_ids
    )

    existing_valid_count = len(existing_valid_ids)
    missing_count = len(missing_order_ids)

    print("\n" + "=" * 60)
    print("TASK G: RECOVERY VERIFICATION")
    print("=" * 60)

    print(f"Expected Valid Records: {valid_count}")
    print(f"Existing Valid Records: {existing_valid_count}")
    print(f"Missing Valid Records: {missing_count}")
    print(f"Newly Loaded Records: {loaded_count}")

    # --------------------------------------------------------
    # UPDATE ETL RUN STATUS
    # --------------------------------------------------------

    end_time = datetime.now()

    if (
        source_count == valid_count + rejected_count
        and missing_count == 0
    ):

        status = "success"

    elif existing_valid_count > 0:

        status = "partial_success"

    else:

        status = "failed"

    cursor.execute("""
        UPDATE etl_run_log
        SET
            status = %s,
            end_time = %s,
            loaded_count = %s,
            error_details = %s
        WHERE run_id = %s
    """, (
        status,
        end_time,
        loaded_count,
        error_details,
        run_id
    ))

    connection.commit()

    # --------------------------------------------------------
    # DISPLAY FINAL RUN SUMMARY
    # --------------------------------------------------------

    print("\n" + "=" * 60)
    print("ETL RUN SUMMARY")
    print("=" * 60)

    print(f"Run ID: {run_id}")
    print(f"Status: {status}")
    print(f"Start Time: {start_time}")
    print(f"End Time: {end_time}")
    print(f"Source Count: {source_count}")
    print(f"Valid Count: {valid_count}")
    print(f"Rejected Count: {rejected_count}")
    print(f"Loaded Count: {loaded_count}")
    print(f"Existing Valid Records: {existing_valid_count}")
    print(f"Missing Valid Records: {missing_count}")
    print(f"Error Details: {error_details}")

    print("\nETL Run completed successfully.")

# ------------------------------------------------------------
# EXCEPTION HANDLING
# ------------------------------------------------------------

except Exception as e:

    connection.rollback()

    end_time = datetime.now()
    error_details = str(e)

    if run_id is not None:

        cursor.execute("""
            UPDATE etl_run_log
            SET
                status = 'failed',
                end_time = %s,
                loaded_count = %s,
                error_details = %s
            WHERE run_id = %s
        """, (
            end_time,
            loaded_count,
            error_details,
            run_id
        ))

        connection.commit()

    print("\nETL RUN FAILED")
    print(f"Error Details: {error_details}")

# ------------------------------------------------------------
# CLOSE MYSQL CONNECTION
# ------------------------------------------------------------

finally:

    cursor.close()
    connection.close()

    print("\nMySQL connection closed.")
