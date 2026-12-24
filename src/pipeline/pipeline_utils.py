
from datetime import datetime
from uuid import uuid4


def generate_run_id():
    """
    Generate a unique ID for every pipeline execution.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    unique_id = uuid4().hex[:6].upper()

    return f"NOVAMART_{timestamp}_{unique_id}"


def get_current_timestamp():
    """
    Return the current date and time.
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def calculate_net_sales(data):
    """
    Calculate net sales using quantity, unit price and discount.
    """
    data = data.copy()

    data["net_sales"] = (
        data["quantity"] * data["unit_price"]
    ) - data["discount"]

    return data
