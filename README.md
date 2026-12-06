# Sahulat Data Pack - FemHack 2026 (synthetic data)

All records are synthetic and generated for the hackathon. No real people.

## clean/
| File | Rows | Use |
|---|---|---|
| customers.csv | 1200 | Customer profiles (Karachi areas) |
| services.csv | 17 | Service catalogue with PKR price ranges |
| providers.csv / providers.json | 180 | Service providers, areas served, ratings |
| bookings.csv | 8073 | Bookings Jan 2025 - Nov 2026 (seasonal peaks) |
| payments.csv | 5088 | Payments; is_flagged_fraud label (~1.2%) |
| reviews.csv | 2274 | Ratings + English/Roman Urdu comments |
| provider_availability.csv | 3166 | Slots 6-12 Dec 2026 for booking agents |
| customer_requests.xlsx | 40 | Support requests (Agentic Basic) |
| bookings_lookup.xlsx | ~60 | Booking lookup for order verification (Agentic Basic) |
| sahulat_policies_faq.md | - | Policy text for grounded answers (Agentic, AI&DS) |

## messy/
customers_messy.csv, bookings_messy.csv, payments_messy.csv contain planted issues:
duplicates, inconsistent area/city spelling and spacing, missing emails and prices,
mixed date formats, negative and extreme prices, lowercase statuses, orphan customer IDs,
'jazz cash' spelling, amounts stored as text ('1500 PKR').
Judges: the planted issues are listed here so you can check what was found.

## Keys
customers.customer_id -> bookings.customer_id; providers.provider_id -> bookings.provider_id;
services.service_id -> bookings.service_id, providers.service_id; bookings.booking_id -> payments.booking_id, reviews.booking_id.

## Monthly Bills Tracker

The app reads the bill-service choices and catalogue price ranges from
`clean/services.csv`, then lets a user enter their own bill amount, month, due
date, provider name, and payment status. The app rejects amounts below or above
the selected service's catalogue range; both endpoints are accepted.

Run from this folder:

```bash
streamlit run app.py
```

Bills are saved to `app_data/monthly_bills.csv`. The app shows saved bills by
month, with paid, unpaid, and total amounts. Use **Download CSV** to export all
saved bills. The saved-bill table can be filtered by search, service, and status
and sorted by common fields in either direction; column headers also support
sorting. Use the edit and delete icon columns to manage entries. Edits are
validated against the catalogue range, and deletion requires confirmation.
The interface can switch between English and Roman Urdu; this changes display
labels only, not saved bill values or CSV headers. It does not modify any files
in `clean/`.
Previously saved entries outside their service range are preserved and marked
for review, but excluded from totals; new invalid entries are not saved.
Validation and file-operation errors appear as Streamlit toast notifications.

### Test cases

Run the focused tests with:

```bash
python3 -m unittest -v test_bills_tracker.py
python3 -m unittest -v test_app_localization.py
```

| Case | Expected result | Actual result |
|---|---|---|
| Normal: save and reload a PKR 2,500 unpaid bill | One bill reloads and the unpaid total is PKR 2,500 | Passed: one bill reloaded; unpaid total was PKR 2,500 |
| Invalid: blank bill name, PKR -1,000, or amount outside the service range | Validation rejects the bill with a clear error and does not save it | Passed: negative, below-minimum, and above-maximum values were rejected |
| Edge: Internet bill at PKR 2,500 and PKR 6,000 (range endpoints) | Both inclusive boundaries and valid month-end due date are accepted | Passed: both endpoints and 2026-02-28 were accepted |
| Clean-data integration: load bill services and price ranges | Four catalogue choices with their price ranges are available | Passed: four bill services loaded from `clean/services.csv` |
| Existing saved out-of-range bill | Preserve it, flag it for review, and exclude it from totals | Passed: record was preserved, flagged, and excluded |
| Manage saved bills | Update a bill without changing its ID, reject invalid edits, delete a selected entry, and export the CSV columns | Passed: update, validation, delete, and CSV export helpers were tested |
| Switch interface language | Display payment status and saved-bill controls in Roman Urdu while retaining canonical English status values | Passed: localized widget labels map to `Paid` / `Unpaid` |

### Flowchart

```text
Start
  -> Load bill services from clean/services.csv
  -> Load saved personal bills from app_data/monthly_bills.csv
  -> Enter provider, bill service, month, amount, due date, and status
  -> Validate fields
      -> Invalid: show error and return to form
      -> Valid: save bill to CSV
  -> Select a month
  -> Show user's paid/unpaid summary and saved bills
  -> Edit a bill or confirm its deletion
  -> Download the saved bills CSV
  -> End / add another bill
```

### Five-slide presentation outline

1. **Problem:** People need a simple way to track household bills.
2. **Solution:** A Streamlit app to record monthly bills and payment status.
3. **Workflow and data:** Catalogue options from `clean/services.csv` and the
   separate user-entered bill ledger.
4. **Demonstration and tests:** Add a bill and show normal, invalid, and edge tests.
5. **Limitations and next steps:** User bills are local; the app does not fetch
   real bills or process payments.

### Two-minute demo outline

- **0:00–0:20:** Explain the bill-tracking problem and that entries are user-provided.
- **0:20–0:55:** Add an unpaid bill with category, month, amount, and due date.
- **0:55–1:20:** Show it in the saved-bill list and point out the paid/unpaid totals.
- **1:20–1:40:** Add or show a paid bill and explain the updated summary.
- **1:40–2:00:** Mention validation, local CSV persistence, and that the app
  records bills but does not process payments.

AI tools used: GitHub Copilot assisted with code development and review.
