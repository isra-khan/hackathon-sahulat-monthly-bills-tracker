import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from translations import LANGUAGES, TEXT, canonical_payment_status


class AppLocalizationTests(unittest.TestCase):
    def test_language_switch_localizes_form_without_changing_status_value(self):
        app = AppTest.from_file(Path(__file__).parent / "app.py").run(timeout=15)
        if app.exception:
            self.fail("\n".join(error.message for error in app.exception))

        self.assertEqual(app.text_input(key="bill_name").label, "Bill or provider name")
        self.assertEqual(app.selectbox(key="payment_status_English").value, "Unpaid")

        app.selectbox(key="ui_language").set_value("Roman Urdu").run(timeout=15)
        if app.exception:
            self.fail("\n".join(error.message for error in app.exception))

        self.assertEqual(
            app.text_input(key="bill_name").label, "Bill ya provider ka naam"
        )
        self.assertEqual(
            app.selectbox(key="payment_status_Roman Urdu").label,
            "Payment ki surat-e-haal",
        )
        status_label = app.selectbox(key="payment_status_Roman Urdu").value
        self.assertEqual(status_label, "Ghair ada shuda")
        self.assertEqual(canonical_payment_status(status_label, "Roman Urdu"), "Unpaid")
        self.assertEqual(
            app.selectbox(key="saved_bills_service_filter_Roman Urdu").value,
            "Tamam services",
        )
        self.assertEqual(
            app.selectbox(key="saved_bills_status_filter_Roman Urdu").value,
            "Tamam statuses",
        )
        self.assertEqual(
            app.selectbox(key="saved_bills_sort_field_Roman Urdu").value,
            "Aakhri tareekh",
        )
        self.assertEqual(
            app.selectbox(key="saved_bills_sort_order_Roman Urdu").value,
            "Seedhi tarteeb",
        )

    def test_payment_status_labels_keep_canonical_csv_values(self):
        for language in LANGUAGES:
            with self.subTest(language=language):
                self.assertEqual(
                    canonical_payment_status(TEXT[language]["paid"], language), "Paid"
                )
                self.assertEqual(
                    canonical_payment_status(TEXT[language]["unpaid"], language),
                    "Unpaid",
                )


if __name__ == "__main__":
    unittest.main()
