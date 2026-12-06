import csv
import io
import math
import os
import tempfile
import uuid
from datetime import date
from pathlib import Path


BILL_COLUMNS = (
    "bill_id",
    "bill_month",
    "bill_name",
    "service_id",
    "service_name",
    "amount_pkr",
    "min_price_pkr",
    "max_price_pkr",
    "due_date",
    "payment_status",
)
PAYMENT_STATUSES = ("Unpaid", "Paid")
SERVICES_FILE = Path(__file__).parent / "clean" / "services.csv"


def _read_csv(path: Path, required_columns: tuple[str, ...]) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            raise ValueError(f"{path.name} is empty and has no column headers.")

        missing_columns = [
            column for column in required_columns if column not in reader.fieldnames
        ]
        if missing_columns:
            raise ValueError(
                f"{path.name} is missing columns: " + ", ".join(missing_columns)
            )
        return list(reader)


def load_bill_services(path: Path = SERVICES_FILE) -> list[dict[str, str]]:
    columns = (
        "service_id",
        "category",
        "service_name",
        "min_price_pkr",
        "max_price_pkr",
    )
    rows = _read_csv(path, columns)
    services = []
    for row_number, row in enumerate(rows, start=2):
        if row.get("category", "").strip() != "Bills & Top-ups":
            continue

        service = {column: (row.get(column) or "").strip() for column in columns}
        if any(not value for value in service.values()):
            raise ValueError(f"A required service value is missing on row {row_number}.")
        try:
            minimum = int(service["min_price_pkr"])
            maximum = int(service["max_price_pkr"])
        except ValueError as error:
            raise ValueError(
                f"Service prices must be whole numbers on row {row_number}."
            ) from error
        if minimum < 0 or maximum < minimum:
            raise ValueError(f"The service price range is invalid on row {row_number}.")
        services.append(service)

    if not services:
        raise ValueError("The catalogue contains no Bills & Top-ups services.")
    return services


def create_bill(
    bill_name: str,
    service: dict[str, str],
    bill_month: str,
    amount_pkr: float,
    due_date: str,
    payment_status: str,
) -> dict[str, str]:
    name = (bill_name or "").strip()
    if not name:
        raise ValueError("Bill name cannot be empty.")
    required_service_fields = (
        "service_id",
        "service_name",
        "category",
        "min_price_pkr",
        "max_price_pkr",
    )
    if any(not (service.get(field) or "").strip() for field in required_service_fields):
        raise ValueError("Choose a valid bill service from the catalogue.")
    if service["category"] != "Bills & Top-ups":
        raise ValueError("Choose a service from the Bills & Top-ups category.")
    try:
        minimum = int(service["min_price_pkr"])
        maximum = int(service["max_price_pkr"])
    except ValueError as error:
        raise ValueError("Catalogue price range must use whole numbers.") from error
    if minimum < 0 or maximum < minimum:
        raise ValueError("Catalogue price range is invalid.")
    if payment_status not in PAYMENT_STATUSES:
        raise ValueError("Choose Paid or Unpaid for the payment status.")

    try:
        date.fromisoformat(f"{bill_month}-01")
    except ValueError as error:
        raise ValueError("Choose a valid bill month.") from error

    try:
        amount = float(amount_pkr)
    except (TypeError, ValueError) as error:
        raise ValueError("Bill amount must be a number.") from error
    if not math.isfinite(amount) or amount <= 0:
        raise ValueError("Bill amount must be greater than zero.")
    if amount < minimum or amount > maximum:
        raise ValueError(
            f"Amount for {service['service_name']} must be between "
            f"PKR {minimum:,} and PKR {maximum:,}."
        )

    try:
        parsed_due_date = date.fromisoformat(due_date)
    except (TypeError, ValueError) as error:
        raise ValueError("Choose a valid due date.") from error

    return {
        "bill_id": uuid.uuid4().hex,
        "bill_month": bill_month,
        "bill_name": name,
        "service_id": service["service_id"],
        "service_name": service["service_name"],
        "amount_pkr": f"{amount:.2f}",
        "min_price_pkr": str(minimum),
        "max_price_pkr": str(maximum),
        "due_date": parsed_due_date.isoformat(),
        "payment_status": payment_status,
    }


def _validate_loaded_bill(row: dict[str, str], row_number: int) -> dict[str, str]:
    bill = {column: (row.get(column) or "").strip() for column in BILL_COLUMNS}
    for column in ("bill_id", "bill_name", "service_id", "service_name"):
        if not bill[column]:
            raise ValueError(f"{column} is missing on CSV row {row_number}.")

    try:
        date.fromisoformat(f"{bill['bill_month']}-01")
        date.fromisoformat(bill["due_date"])
        amount = float(bill["amount_pkr"])
        minimum = int(bill["min_price_pkr"])
        maximum = int(bill["max_price_pkr"])
    except ValueError as error:
        raise ValueError(f"Invalid bill data on CSV row {row_number}: {error}") from error

    if not math.isfinite(amount):
        raise ValueError(f"Bill amount is invalid on CSV row {row_number}.")
    if minimum < 0 or maximum < minimum:
        raise ValueError(f"Catalogue range is invalid on CSV row {row_number}.")
    if bill["payment_status"] not in PAYMENT_STATUSES:
        raise ValueError(f"Payment status is invalid on CSV row {row_number}.")

    bill["range_valid"] = str(0 < amount and minimum <= amount <= maximum)
    return bill


def load_bills(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []

    rows = _read_csv(path, BILL_COLUMNS)
    return [
        _validate_loaded_bill(row, row_number)
        for row_number, row in enumerate(rows, start=2)
    ]


def save_bill(bill: dict[str, str], path: Path) -> None:
    if path.exists():
        load_bills(path)

    path.parent.mkdir(parents=True, exist_ok=True)
    needs_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=BILL_COLUMNS)
        if needs_header:
            writer.writeheader()
        writer.writerow({column: bill[column] for column in BILL_COLUMNS})


def _write_bills(bills: list[dict[str, str]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            newline="",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temporary_path = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=BILL_COLUMNS)
            writer.writeheader()
            writer.writerows(
                {column: bill[column] for column in BILL_COLUMNS} for bill in bills
            )
        os.replace(temporary_path, path)
    except Exception:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
        raise


def update_bill(bill_id: str, bill: dict[str, str], path: Path) -> None:
    bills = load_bills(path)
    matching_indexes = [
        index for index, saved_bill in enumerate(bills)
        if saved_bill["bill_id"] == bill_id
    ]
    if len(matching_indexes) != 1:
        raise ValueError("The bill record could not be found uniquely.")

    updated_bill = dict(bill)
    updated_bill["bill_id"] = bill_id
    validated_bill = _validate_loaded_bill(updated_bill, 1)
    if validated_bill["range_valid"] != "True":
        raise ValueError("Edited bill amount must be within its catalogue price range.")
    bills[matching_indexes[0]] = validated_bill
    _write_bills(bills, path)


def delete_bill(bill_id: str, path: Path) -> None:
    bills = load_bills(path)
    matching_indexes = [
        index for index, bill in enumerate(bills) if bill["bill_id"] == bill_id
    ]
    if len(matching_indexes) != 1:
        raise ValueError("The bill record could not be found uniquely.")

    del bills[matching_indexes[0]]
    _write_bills(bills, path)


def export_bills_csv(bills: list[dict[str, str]]) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=BILL_COLUMNS)
    writer.writeheader()
    writer.writerows(
        {column: bill[column] for column in BILL_COLUMNS} for bill in bills
    )
    return output.getvalue().encode("utf-8")


def month_total(bills: list[dict[str, str]], month: str, status: str) -> float:
    return sum(
        float(bill["amount_pkr"])
        for bill in bills
        if bill["bill_month"] == month and bill["payment_status"] == status
        and bill.get("range_valid", "True") == "True"
    )
