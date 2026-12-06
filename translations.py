LANGUAGES = ("English", "Roman Urdu")
ROMAN_URDU_MONTHS = (
    "Janwari",
    "Farwari",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
)

TEXT = {
    "English": {
        "language": "Language",
        "page_title": "Monthly Bills Tracker",
        "tagline": (
            "Track your own bills using service options from the Sahulat catalogue."
        ),
        "load_error": "Error loading the bill service catalogue or saved bills",
        "out_of_range_warning": (
            "{count} previously saved bill(s) are outside their catalogue price "
            "range. They are preserved and shown for review, but excluded from "
            "monthly totals."
        ),
        "add_bill": "Add a bill",
        "bill_service": "Bill service",
        "bill_name": "Bill or provider name",
        "bill_name_placeholder": "For example, K-Electric",
        "amount_guidance": (
            "Enter the amount on your bill. It must be within the selected "
            "service's catalogue price range."
        ),
        "bill_month": "Bill month",
        "amount": "Amount (PKR)",
        "due_date": "Due date",
        "payment_status": "Payment status",
        "paid": "Paid",
        "unpaid": "Unpaid",
        "save_bill": "Save bill",
        "error_saving": "Error saving this bill",
        "bill_saved": "Bill saved.",
        "edit_saved_bill": "Edit saved bill",
        "edit_amount_guidance": (
            "Amount must be within the selected service's catalogue price range."
        ),
        "save_changes": "Save changes",
        "cancel": "Cancel",
        "error_updating": "Error updating this bill",
        "bill_updated": "Bill updated.",
        "confirm_delete_title": "Confirm bill deletion",
        "confirm_delete_message": "Are you sure you want to delete {name}?",
        "delete_action": "Yes, delete bill",
        "error_deleting": "Error deleting this bill",
        "bill_deleted": "Bill deleted.",
        "monthly_summary": "Monthly summary",
        "choose_month": "Choose a month to view",
        "total_bills": "Total bills",
        "saved_bills": "Saved bills",
        "search_bills": "Search bills",
        "search_placeholder": "Name, service, amount...",
        "service_filter": "Service",
        "all_services": "All services",
        "status_filter": "Status",
        "all_statuses": "All statuses",
        "sort_by": "Sort by",
        "sort_due_date": "Due date",
        "sort_bill_provider": "Bill / provider",
        "sort_service": "Service",
        "sort_amount": "Amount (PKR)",
        "sort_status": "Status",
        "order": "Order",
        "ascending": "Ascending",
        "descending": "Descending",
        "bill_provider": "Bill / provider",
        "service": "Service",
        "range_warning_help": "A ⚠ marks an amount outside the service catalogue range.",
        "edit": "Edit",
        "delete": "Delete",
        "edit_help": "Edit this bill",
        "delete_help": "Delete this bill",
        "table_help": (
            "Sort by a column header or use the controls above to filter and sort."
        ),
        "no_filter_matches": "No bills match these filters.",
        "no_saved_bills": "No bills saved for this month yet. Add a bill using the form above.",
        "download_csv": "Download CSV",
        "download_help": "Download all saved bills.",
        "bill_no_longer_editable": "That bill is no longer available to edit.",
        "bill_no_longer_deletable": "That bill is no longer available to delete.",
        "confirm_delete": "Confirm",
    },
    "Roman Urdu": {
        "language": "Zabaan",
        "page_title": "Mahinay ke Bills ka Tracker",
        "tagline": (
            "Sahulat catalogue ki services ke zariye apne bills ka record rakhein."
        ),
        "load_error": "Bill catalogue ya saved bills load karne mein masla",
        "out_of_range_warning": (
            "{count} pehle se save bill(s) catalogue price range se bahar hain. "
            "Review ke liye dikhaye gaye hain, lekin monthly total mein shamil nahi."
        ),
        "add_bill": "Bill add karein",
        "bill_service": "Bill ki service",
        "bill_name": "Bill ya provider ka naam",
        "bill_name_placeholder": "Misal ke taur par, K-Electric",
        "amount_guidance": (
            "Bill par likhi raqam darj karein. Yeh chuni hui service ki catalogue "
            "price range ke andar honi chahiye."
        ),
        "bill_month": "Bill ka mahina",
        "amount": "Raqam (PKR)",
        "due_date": "Aakhri tareekh",
        "payment_status": "Payment ki surat-e-haal",
        "paid": "Ada shuda",
        "unpaid": "Ghair ada shuda",
        "save_bill": "Bill save karein",
        "error_saving": "Bill save karne mein masla",
        "bill_saved": "Bill save ho gaya.",
        "edit_saved_bill": "Saved bill mein tabdeeli",
        "edit_amount_guidance": (
            "Raqam chuni hui service ki catalogue price range ke andar honi chahiye."
        ),
        "save_changes": "Tabdeeliyan save karein",
        "cancel": "Radd karein",
        "error_updating": "Bill update karne mein masla",
        "bill_updated": "Bill update ho gaya.",
        "confirm_delete_title": "Bill delete karne ki tasdeeq",
        "confirm_delete_message": "Kya aap waqai {name} ka bill delete karna chahte hain?",
        "delete_action": "Haan, bill delete karein",
        "error_deleting": "Bill delete karne mein masla",
        "bill_deleted": "Bill delete ho gaya.",
        "monthly_summary": "Mahinay ka khulasa",
        "choose_month": "Dekhne ke liye mahina chunein",
        "total_bills": "Kul bills",
        "saved_bills": "Saved bills",
        "search_bills": "Bills dhoondein",
        "search_placeholder": "Naam, service, raqam...",
        "service_filter": "Service",
        "all_services": "Tamam services",
        "status_filter": "Status",
        "all_statuses": "Tamam statuses",
        "sort_by": "Tarteeb lagayen",
        "sort_due_date": "Aakhri tareekh",
        "sort_bill_provider": "Bill / provider",
        "sort_service": "Service",
        "sort_amount": "Raqam (PKR)",
        "sort_status": "Status",
        "order": "Tarteeb",
        "ascending": "Seedhi tarteeb",
        "descending": "Ulti tarteeb",
        "bill_provider": "Bill / provider",
        "service": "Service",
        "range_warning_help": "⚠ ka nishan batata hai ke raqam catalogue range se bahar hai.",
        "edit": "Tabdeel karein",
        "delete": "Delete karein",
        "edit_help": "Is bill mein tabdeeli karein",
        "delete_help": "Is bill ko delete karein",
        "table_help": (
            "Column heading par click karein ya upar ke controls se filter aur sort karein."
        ),
        "no_filter_matches": "Koi bill in filters se match nahi hua.",
        "no_saved_bills": (
            "Is mahine ka koi bill save nahi. Upar diye gaye form se bill add karein."
        ),
        "download_csv": "CSV download karein",
        "download_help": "Tamam saved bills download karein.",
        "bill_no_longer_editable": "Yeh bill ab edit ke liye mojood nahi.",
        "bill_no_longer_deletable": "Yeh bill ab delete ke liye mojood nahi.",
    },
}


def canonical_payment_status(display_status, language):
    try:
        labels = TEXT[language]
        status_by_label = {
            labels["paid"]: "Paid",
            labels["unpaid"]: "Unpaid",
        }
        return status_by_label[display_status]
    except KeyError as error:
        raise ValueError("Unsupported payment status or language.") from error
