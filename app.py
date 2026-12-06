import base64
import csv
import uuid
from datetime import date
from pathlib import Path

import streamlit as st

from bills_tracker import (
    PAYMENT_STATUSES,
    create_bill,
    delete_bill,
    export_bills_csv,
    load_bill_services,
    load_bills,
    month_total,
    save_bill,
    update_bill,
)


BILLS_FILE = Path(__file__).parent / "app_data" / "monthly_bills.csv"
LOGO_FILE = Path(__file__).parent / "assets" / "sahulatpay-logo.svg"

st.set_page_config(page_title="Sahulat Monthly Bills Tracker", page_icon="💡")
logo_data = base64.b64encode(LOGO_FILE.read_bytes()).decode("ascii")
st.markdown(
    """
    <style>
    .stApp {
        background: #f5f3f0;
        color: #1c1749;
    }
    [data-testid="stDataFrame"] .stDataFrameGlideDataEditor {
        --gdg-base-font-style: 400 23px !important;
        --gdg-header-font-style: 600 23px !important;
        --gdg-editor-font-size: 1.4375rem !important;
    }
    @keyframes sahulat-fade-up {
        from {
            opacity: 0;
            transform: translateY(12px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    @keyframes sahulat-dialog-in {
        from {
            opacity: 0;
            transform: translateY(10px) scale(0.98);
        }
        to {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }
    [data-testid="stDialog"] {
        animation: sahulat-dialog-in 240ms ease-out both;
    }
    .sahulat-brand {
        align-items: center;
        display: flex;
        flex-direction: column;
        gap: 0.6rem;
        margin-bottom: 1.25rem;
        text-align: center;
        animation: sahulat-fade-up 550ms ease-out both;
    }
    .sahulat-brand img {
        height: auto;
        width: 220px;
        transition: transform 220ms ease;
    }
    .sahulat-brand img:hover {
        transform: scale(1.035);
    }
    .sahulat-brand h1 {
        color: #1c1749;
        margin: 0;
    }
    .stApp .sahulat-tagline {
        color: #5f5a70;
        font-size: 13px !important;
        line-height: 1.45;
        margin: 0 0 1.25rem;
        text-align: center;
    }
    div[data-testid="stForm"] {
        animation: sahulat-fade-up 600ms ease-out 100ms both;
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    h1, h2, h3 {
        color: #1c1749;
    }
    div[data-testid="stFormSubmitButton"] button {
        background: #c8ff72;
        border: 1px solid #a9df4e;
        border-radius: 0.6rem;
        color: #1c1749;
        font-weight: 600;
        transition: background-color 180ms ease, box-shadow 180ms ease,
            transform 180ms ease;
    }
    div[data-testid="stFormSubmitButton"] button:hover {
        background: #e0ff98;
        border-color: #9c93e8;
        box-shadow: 0 4px 12px #1c17492b;
        color: #1c1749;
        transform: translateY(-1px);
    }
    div[data-testid="stMetric"] {
        background: #ffffff;
        border-top: 4px solid #e0ff98;
        border-radius: 0.6rem;
        padding: 1rem;
        transition: box-shadow 180ms ease, transform 180ms ease;
    }
    div[data-testid="stMetric"]:hover {
        box-shadow: 0 6px 16px #1c17491a;
        transform: translateY(-3px);
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            scroll-behavior: auto !important;
            transition-duration: 0.01ms !important;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    f"""
    <div class="sahulat-brand">
        <img src="data:image/svg+xml;base64,{logo_data}" alt="SahulatPay logo">
        <h1>Monthly Bills Tracker</h1>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown(
    '<p class="sahulat-tagline">Track your own bills using service options '
    "from the Sahulat catalogue.</p>",
    unsafe_allow_html=True,
)

try:
    bill_services = load_bill_services()
    bills = load_bills(BILLS_FILE)
except (OSError, csv.Error, ValueError) as error:
    st.toast(
        f"Error loading the bill service catalogue or saved bills: {error}",
        icon="🚨",
    )
    st.stop()

saved_out_of_range_count = sum(
    bill.get("range_valid", "True") != "True" for bill in bills
)
if saved_out_of_range_count:
    st.warning(
        f"{saved_out_of_range_count} previously saved bill(s) are outside their "
        "catalogue price range. They are preserved and shown for review, but "
        "excluded from monthly totals."
    )

st.subheader("Add a bill")
service = st.selectbox(
    "Bill service",
    bill_services,
    format_func=lambda item: (
        f'{item["service_name"]} '
        f'(PKR {int(item["min_price_pkr"]):,}–{int(item["max_price_pkr"]):,})'
    ),
)
with st.form("add_bill_form"):
    bill_name = st.text_input(
        "Bill or provider name", placeholder="For example, K-Electric"
    )
    st.caption(
        "Enter the amount on your bill. It must be within the selected service's "
        "catalogue price range."
    )
    bill_month_date = st.date_input("Bill month", value=date.today(), key="bill_month")
    amount_pkr = st.number_input(
        "Amount (PKR)",
        value=float(service["min_price_pkr"]),
        step=100.0,
        key=f'amount_{service["service_id"]}',
    )
    due_date = st.date_input("Due date", value=date.today(), key="due_date")
    payment_status = st.selectbox("Payment status", PAYMENT_STATUSES)
    submitted = st.form_submit_button("Save bill")

if submitted:
    try:
        bill = create_bill(
            bill_name=bill_name,
            service=service,
            bill_month=bill_month_date.strftime("%Y-%m"),
            amount_pkr=amount_pkr,
            due_date=due_date.isoformat(),
            payment_status=payment_status,
        )
        save_bill(bill, BILLS_FILE)
    except (OSError, csv.Error, ValueError) as error:
        st.toast(f"Error saving this bill: {error}", icon="🚨")
    else:
        st.success("Bill saved.")
        st.rerun()


def _close_edit_dialog():
    st.session_state.pop("editing_bill_id", None)
    st.session_state.pop("edit_form_token", None)


def _close_delete_dialog():
    st.session_state.pop("deleting_bill_id", None)


@st.dialog("Edit saved bill", width="small", on_dismiss=_close_edit_dialog)
def edit_bill_dialog(bill):
    form_token = st.session_state["edit_form_token"]
    service_index = next(
        (
            index
            for index, option in enumerate(bill_services)
            if option["service_id"] == bill["service_id"]
        ),
        0,
    )
    with st.form(f"edit_bill_form_{form_token}"):
        edited_service = st.selectbox(
            "Bill service",
            bill_services,
            index=service_index,
            format_func=lambda item: (
                f'{item["service_name"]} '
                f'(PKR {int(item["min_price_pkr"]):,}–'
                f'{int(item["max_price_pkr"]):,})'
            ),
            key=f"edit_service_{form_token}",
        )
        edited_name = st.text_input(
            "Bill or provider name",
            value=bill["bill_name"],
            key=f"edit_name_{form_token}",
        )
        edited_month = st.date_input(
            "Bill month",
            value=date.fromisoformat(f'{bill["bill_month"]}-01'),
            key=f"edit_month_{form_token}",
        )
        st.caption(
            "Amount must be within the selected service's catalogue price range."
        )
        edited_amount = st.number_input(
            "Amount (PKR)",
            value=float(bill["amount_pkr"]),
            step=100.0,
            key=f"edit_amount_{form_token}",
        )
        edited_due_date = st.date_input(
            "Due date",
            value=date.fromisoformat(bill["due_date"]),
            key=f"edit_due_date_{form_token}",
        )
        edited_status = st.selectbox(
            "Payment status",
            PAYMENT_STATUSES,
            index=PAYMENT_STATUSES.index(bill["payment_status"]),
            key=f"edit_status_{form_token}",
        )
        save_changes = st.form_submit_button("Save changes", type="primary")
        cancel = st.form_submit_button("Cancel")

    if cancel:
        _close_edit_dialog()
        st.rerun()
    if save_changes:
        try:
            updated_bill = create_bill(
                bill_name=edited_name,
                service=edited_service,
                bill_month=edited_month.strftime("%Y-%m"),
                amount_pkr=edited_amount,
                due_date=edited_due_date.isoformat(),
                payment_status=edited_status,
            )
            update_bill(bill["bill_id"], updated_bill, BILLS_FILE)
        except (OSError, csv.Error, ValueError) as error:
            st.toast(f"Error updating this bill: {error}", icon="🚨")
        else:
            _close_edit_dialog()
            st.toast("Bill updated.", icon="✅")
            st.rerun()


@st.dialog("Confirm bill deletion", width="small", on_dismiss=_close_delete_dialog)
def confirm_delete_dialog(bill):
    st.write(f'Are you sure you want to delete **{bill["bill_name"]}**?')
    st.caption(
        f'{bill["service_name"]} · {bill["bill_month"]} · '
        f'PKR {float(bill["amount_pkr"]):,.2f}'
    )
    cancel_column, delete_column = st.columns(2)
    if cancel_column.button("Cancel", use_container_width=True):
        _close_delete_dialog()
        st.rerun()
    if delete_column.button(
        "Yes, delete bill", type="primary", use_container_width=True
    ):
        try:
            delete_bill(bill["bill_id"], BILLS_FILE)
        except (OSError, csv.Error, ValueError) as error:
            st.toast(f"Error deleting this bill: {error}", icon="🚨")
        else:
            _close_delete_dialog()
            st.toast("Bill deleted.", icon="✅")
            st.rerun()


st.subheader("Monthly summary")
months = sorted(
    {bill["bill_month"] for bill in bills} | {date.today().strftime("%Y-%m")},
    reverse=True,
)
selected_month = st.selectbox(
    "Choose a month to view",
    months,
    format_func=lambda month: date.fromisoformat(f"{month}-01").strftime("%B %Y"),
)

paid_total = month_total(bills, selected_month, "Paid")
unpaid_total = month_total(bills, selected_month, "Unpaid")
total = paid_total + unpaid_total
paid_column, due_column, total_column = st.columns(3)
paid_column.metric("Paid", f"PKR {paid_total:,.2f}")
due_column.metric("Unpaid", f"PKR {unpaid_total:,.2f}")
total_column.metric("Total bills", f"PKR {total:,.2f}")

st.subheader("Saved bills")
month_bills = [bill for bill in bills if bill["bill_month"] == selected_month]

search_column, service_column, status_column, sort_column, order_column = st.columns(
    [1.7, 1.3, 1, 1.2, 1]
)
search_text = search_column.text_input(
    "Search bills",
    placeholder="Name, service, amount...",
    key="saved_bills_search",
)
service_options = ["All services", *sorted({bill["service_name"] for bill in bills})]
service_filter = service_column.selectbox(
    "Service",
    service_options,
    key="saved_bills_service_filter",
)
status_filter = status_column.selectbox(
    "Status",
    ("All statuses", *PAYMENT_STATUSES),
    key="saved_bills_status_filter",
)
sort_field = sort_column.selectbox(
    "Sort by",
    ("Due date", "Bill / provider", "Service", "Amount (PKR)", "Status"),
    key="saved_bills_sort_field",
)
sort_order = order_column.selectbox(
    "Order",
    ("Ascending", "Descending"),
    key="saved_bills_sort_order",
)

search_term = search_text.casefold().strip()
filtered_bills = [
    bill
    for bill in month_bills
    if (service_filter == "All services" or bill["service_name"] == service_filter)
    and (status_filter == "All statuses" or bill["payment_status"] == status_filter)
    and (
        not search_term
        or search_term
        in " ".join(
            (
                bill["bill_name"],
                bill["service_name"],
                bill["bill_month"],
                bill["amount_pkr"],
                bill["due_date"],
                bill["payment_status"],
            )
        ).casefold()
    )
]
sort_keys = {
    "Due date": lambda bill: bill["due_date"],
    "Bill / provider": lambda bill: bill["bill_name"].casefold(),
    "Service": lambda bill: bill["service_name"].casefold(),
    "Amount (PKR)": lambda bill: float(bill["amount_pkr"]),
    "Status": lambda bill: bill["payment_status"].casefold(),
}
filtered_bills.sort(
    key=sort_keys[sort_field],
    reverse=sort_order == "Descending",
)

if filtered_bills:
    display_rows = [
        {
            "Bill / provider": (
                f'⚠ {bill["bill_name"]}'
                if bill.get("range_valid", "True") != "True"
                else bill["bill_name"]
            ),
            "Service": bill["service_name"],
            "Amount (PKR)": float(bill["amount_pkr"]),
            "Due date": date.fromisoformat(bill["due_date"]),
            "Status": bill["payment_status"],
            "Edit": ":material/edit:",
            "Delete": ":material/delete:",
        }
        for bill in filtered_bills
    ]
    st.dataframe(
        display_rows,
        hide_index=True,
        width="stretch",
        row_height=48,
        column_config={
            "Bill / provider": st.column_config.TextColumn(
                width=120,
                help="A ⚠ marks an amount outside the service catalogue range.",
            ),
            "Service": st.column_config.TextColumn(width=100),
            "Amount (PKR)": st.column_config.NumberColumn(width=90),
            "Due date": st.column_config.DateColumn(
                format="YYYY-MM-DD",
                width=100,
            ),
            "Status": st.column_config.TextColumn(width=80),
            "Edit": st.column_config.ButtonColumn(
                "Edit",
                width=55,
                help="Edit this bill",
                type="tertiary",
                key="edit_bill_action",
            ),
            "Delete": st.column_config.ButtonColumn(
                "Delete",
                width=55,
                help="Delete this bill",
                type="tertiary",
                key="delete_bill_action",
            ),
        },
        key="saved_bills_grid",
    )
    st.caption("Sort by a column header or use the controls above to filter and sort.")

    edit_action = st.session_state.get("edit_bill_action")
    delete_action = st.session_state.get("delete_bill_action")
    if edit_action is not None:
        row_index = edit_action["row"]
        if 0 <= row_index < len(filtered_bills):
            st.session_state["editing_bill_id"] = filtered_bills[row_index]["bill_id"]
            st.session_state["edit_form_token"] = uuid.uuid4().hex
            st.rerun()
    if delete_action is not None:
        row_index = delete_action["row"]
        if 0 <= row_index < len(filtered_bills):
            st.session_state["deleting_bill_id"] = filtered_bills[row_index]["bill_id"]
            st.rerun()
else:
    if month_bills:
        st.info("No bills match these filters.")
    else:
        st.info("No bills saved for this month yet. Add a bill using the form above.")

st.download_button(
    "Download CSV",
    data=export_bills_csv(bills),
    file_name="monthly_bills.csv",
    mime="text/csv",
    help="Download all saved bills.",
)

bill_by_id = {bill["bill_id"]: bill for bill in bills}
editing_bill_id = st.session_state.get("editing_bill_id")
if editing_bill_id:
    bill = bill_by_id.get(editing_bill_id)
    if bill is None:
        _close_edit_dialog()
        st.toast("That bill is no longer available to edit.", icon="⚠️")
    else:
        edit_bill_dialog(bill)

deleting_bill_id = st.session_state.get("deleting_bill_id")
if deleting_bill_id:
    bill = bill_by_id.get(deleting_bill_id)
    if bill is None:
        _close_delete_dialog()
        st.toast("That bill is no longer available to delete.", icon="⚠️")
    else:
        confirm_delete_dialog(bill)
