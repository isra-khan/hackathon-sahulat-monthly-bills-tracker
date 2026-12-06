import tempfile
import unittest
from pathlib import Path

from bills_tracker import (
    create_bill,
    delete_bill,
    export_bills_csv,
    load_bill_services,
    load_bills,
    month_total,
    save_bill,
    update_bill,
)


ELECTRICITY_SERVICE = {
    "service_id": "S011",
    "category": "Bills & Top-ups",
    "service_name": "Electricity Bill",
    "min_price_pkr": "2000",
    "max_price_pkr": "25000",
}


class BillsTrackerTests(unittest.TestCase):
    def test_normal_bill_can_be_saved_loaded_and_summarized(self):
        bill = create_bill(
            "K-Electric",
            ELECTRICITY_SERVICE,
            "2026-12",
            2500,
            "2026-12-20",
            "Unpaid",
        )
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "monthly_bills.csv"
            save_bill(bill, path)
            loaded_bills = load_bills(path)

        self.assertEqual(len(loaded_bills), 1)
        self.assertEqual(loaded_bills[0]["bill_name"], "K-Electric")
        self.assertEqual(month_total(loaded_bills, "2026-12", "Unpaid"), 2500)

    def test_invalid_empty_name_negative_and_out_of_range_amounts_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "name"):
            create_bill(
                "", ELECTRICITY_SERVICE, "2026-12", 100, "2026-12-20", "Unpaid"
            )
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            create_bill(
                "Power",
                ELECTRICITY_SERVICE,
                "2026-12",
                -1000,
                "2026-12-20",
                "Unpaid",
            )
        with self.assertRaisesRegex(ValueError, "between PKR 2,000 and PKR 25,000"):
            create_bill(
                "Power", ELECTRICITY_SERVICE, "2026-12", 1999, "2026-12-20", "Unpaid"
            )
        with self.assertRaisesRegex(ValueError, "between PKR 2,000 and PKR 25,000"):
            create_bill(
                "Power", ELECTRICITY_SERVICE, "2026-12", 25001, "2026-12-20", "Unpaid"
            )

    def test_edge_price_range_endpoints_and_month_end_due_date(self):
        minimum_bill = create_bill(
            "Internet",
            {
                "service_id": "S013",
                "category": "Bills & Top-ups",
                "service_name": "Internet Bill",
                "min_price_pkr": "2500",
                "max_price_pkr": "6000",
            },
            "2026-02",
            2500,
            "2026-02-28",
            "Paid",
        )
        maximum_bill = create_bill(
            "Internet",
            {
                "service_id": "S013",
                "category": "Bills & Top-ups",
                "service_name": "Internet Bill",
                "min_price_pkr": "2500",
                "max_price_pkr": "6000",
            },
            "2026-02",
            6000,
            "2026-02-28",
            "Paid",
        )

        self.assertEqual(minimum_bill["amount_pkr"], "2500.00")
        self.assertEqual(maximum_bill["amount_pkr"], "6000.00")
        self.assertEqual(minimum_bill["due_date"], "2026-02-28")

    def test_clean_catalogue_supplies_bill_services_and_price_ranges(self):
        project_directory = Path(__file__).parent
        services = load_bill_services(project_directory / "clean" / "services.csv")

        self.assertEqual(len(services), 4)
        self.assertEqual(
            {service["service_name"] for service in services},
            {
                "Electricity Bill",
                "Mobile Top-up",
                "Internet Bill",
                "Gas Bill",
            },
        )

    def test_existing_out_of_range_bill_is_preserved_and_excluded_from_totals(self):
        bill = create_bill(
            "K-Electric",
            ELECTRICITY_SERVICE,
            "2026-12",
            2500,
            "2026-12-20",
            "Unpaid",
        )
        bill["amount_pkr"] = "30000.00"

        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "monthly_bills.csv"
            save_bill(bill, path)
            loaded_bills = load_bills(path)

        self.assertEqual(loaded_bills[0]["amount_pkr"], "30000.00")
        self.assertEqual(loaded_bills[0]["range_valid"], "False")
        self.assertEqual(month_total(loaded_bills, "2026-12", "Unpaid"), 0)

    def test_bill_can_be_updated_without_changing_its_id(self):
        bill = create_bill(
            "K-Electric",
            ELECTRICITY_SERVICE,
            "2026-12",
            2500,
            "2026-12-20",
            "Unpaid",
        )
        updated_bill = create_bill(
            "Power",
            ELECTRICITY_SERVICE,
            "2026-12",
            5000,
            "2026-12-25",
            "Paid",
        )
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "monthly_bills.csv"
            save_bill(bill, path)
            update_bill(bill["bill_id"], updated_bill, path)
            loaded_bills = load_bills(path)

        self.assertEqual(len(loaded_bills), 1)
        self.assertEqual(loaded_bills[0]["bill_id"], bill["bill_id"])
        self.assertEqual(loaded_bills[0]["bill_name"], "Power")
        self.assertEqual(loaded_bills[0]["amount_pkr"], "5000.00")
        self.assertEqual(loaded_bills[0]["payment_status"], "Paid")

    def test_updating_bill_rejects_out_of_range_amount_without_changing_record(self):
        bill = create_bill(
            "K-Electric",
            ELECTRICITY_SERVICE,
            "2026-12",
            2500,
            "2026-12-20",
            "Unpaid",
        )
        invalid_update = dict(bill)
        invalid_update["amount_pkr"] = "25001.00"
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "monthly_bills.csv"
            save_bill(bill, path)

            with self.assertRaisesRegex(ValueError, "within its catalogue"):
                update_bill(bill["bill_id"], invalid_update, path)

            loaded_bills = load_bills(path)

        self.assertEqual(loaded_bills[0]["amount_pkr"], "2500.00")

    def test_bill_can_be_deleted_and_csv_export_uses_tracker_columns(self):
        first_bill = create_bill(
            "K-Electric",
            ELECTRICITY_SERVICE,
            "2026-12",
            2500,
            "2026-12-20",
            "Unpaid",
        )
        second_bill = create_bill(
            "Power",
            ELECTRICITY_SERVICE,
            "2026-12",
            5000,
            "2026-12-25",
            "Paid",
        )
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "monthly_bills.csv"
            save_bill(first_bill, path)
            save_bill(second_bill, path)
            delete_bill(first_bill["bill_id"], path)
            loaded_bills = load_bills(path)
            csv_data = export_bills_csv(loaded_bills).decode("utf-8")

        self.assertEqual(
            [bill["bill_id"] for bill in loaded_bills], [second_bill["bill_id"]]
        )
        self.assertIn("bill_id,bill_month,bill_name", csv_data)
        self.assertIn("Power", csv_data)
        self.assertNotIn("range_valid", csv_data)

        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "monthly_bills.csv"
            with self.assertRaisesRegex(ValueError, "could not be found"):
                delete_bill(first_bill["bill_id"], path)


if __name__ == "__main__":
    unittest.main()
