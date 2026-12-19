
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import datetime


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("Personal Expense Tracker")

st.write(
    "Track your daily expenses, monitor your spending habits, "
    "and analyze where your money goes."
)

st.divider()


# ==========================================
# 2. SESSION STATE INITIALIZATION
# ==========================================

if "expense_data" not in st.session_state:
    st.session_state.expense_data = []

if "selected_categories" not in st.session_state:
    st.session_state.selected_categories = []

if "monthly_budget" not in st.session_state:
    st.session_state.monthly_budget = 0.0


# ==========================================
# 3. DASHBOARD OVERVIEW
# ==========================================

df = pd.DataFrame(st.session_state.expense_data)

if df.empty:
    total_expenses = 0
    no_of_transactions = 0
    average_expense = 0
else:
    total_expenses = df["amount"].sum()
    no_of_transactions = len(df)
    average_expense = df["amount"].mean()

st.header("Dashboard Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Expenses", f"₹{total_expenses:,.2f}")

with col2:
    st.metric("Number of Transactions", no_of_transactions)

with col3:
    st.metric("Average Expense", f"₹{average_expense:,.2f}")


# ==========================================
# 4. EXPENSE MANAGEMENT
# ==========================================

st.header("Expense Management")

col1, col2 = st.columns([1, 2])


# ------------------------------------------
# 4.1 ADD NEW EXPENSE
# ------------------------------------------

with col1:

    st.subheader("Add New Expense")

    with st.form(key="ExpenseData", clear_on_submit=True):

        expense_title = st.text_input("Enter name of expense")

        amount = st.number_input(
            "Enter Amount in Rs.",
            min_value=0.01,
            value=0.01,
            step=0.01,
            format="%.2f"
        )

        category = st.selectbox(
            "Select an expense category",
            [
                "Food",
                "Travel",
                "Shopping",
                "Bills",
                "Entertainment",
                "Healthcare",
                "Other"
            ]
        )

        date = st.date_input(
            "Choose Date",
            value=datetime.date.today()
        )

        description = st.text_area("Enter Description")

        submitted = st.form_submit_button("Submit")

        if submitted:

            if not expense_title.strip():
                st.error("Expense title cannot be empty.")

            else:

                st.session_state.expense_data.append({
                    "expense_title": expense_title.strip(),
                    "amount": amount,
                    "category": category,
                    "date": date,
                    "description": description.strip()
                })

                # Reset filters after adding a new expense
                st.session_state.selected_categories = []

                all_dates = [
                    item["date"]
                    for item in st.session_state.expense_data
                ]

                st.session_state.date_range = (
                    min(all_dates),
                    max(all_dates)
                )

                st.success("Expense added successfully!")
                st.rerun()


# ------------------------------------------
# 4.2 EXPENSE HISTORY AND FILTERS
# ------------------------------------------

with col2:

    st.subheader("Expense History")

    df = pd.DataFrame(st.session_state.expense_data)

    if df.empty:

        st.info("No expenses have been added yet.")

    else:

        # Create expense IDs
        df = df.reset_index().rename(
            columns={"index": "expense_id"}
        )

        st.subheader("Filter Expenses")

        min_date = df["date"].min()
        max_date = df["date"].max()

        # Remove categories that no longer exist
        valid_categories = df["category"].unique().tolist()

        st.session_state.selected_categories = [
            category
            for category in st.session_state.selected_categories
            if category in valid_categories
        ]

        # Reset callback
        def reset_filters():

            st.session_state.selected_categories = []

            st.session_state.date_range = (
                min_date,
                max_date
            )

        # Category Filter
        selected_categories = st.multiselect(
            "Select categories",
            options=valid_categories,
            key="selected_categories"
        )

        # Initialize date range if required
        if st.session_state.get("date_range") is None:
            st.session_state.date_range = (
                min_date,
                max_date
            )

        # Date Range Filter
        date_range = st.date_input(
            "Select date range",
            value=(min_date, max_date),
            key="date_range"
        )

        # Reset Filters
        st.button(
            "Reset Filters",
            on_click=reset_filters
        )

        # Apply filters
        filtered_df = df.copy()

        if selected_categories:

            filtered_df = filtered_df[
                filtered_df["category"].isin(selected_categories)
            ]

        if len(date_range) == 2:

            start_date, end_date = date_range

            if start_date <= end_date:

                filtered_df = filtered_df[
                    (filtered_df["date"] >= start_date) &
                    (filtered_df["date"] <= end_date)
                ]

            else:

                st.error("Start date cannot be after end date.")

        # Display filtered records
        st.subheader("Filtered Expense Records")

        if filtered_df.empty:

            st.info("No expenses match the selected filters.")

        else:

            st.dataframe(
                filtered_df.drop(columns=["expense_id"]),
                width="stretch"
            )

        # Delete Expense
        st.divider()

        st.subheader("Delete Expense")

        expense_options = {
            (
                f"{row['expense_title']} | "
                f"₹{row['amount']:.2f} | "
                f"{row['date']} | ID: {row['expense_id']}"
            ): row["expense_id"]

            for _, row in df.iterrows()
        }

        selected_expense = st.selectbox(
            "Select expense to delete",
            options=list(expense_options.keys())
        )

        # Confirmation before deletion
        if st.button("Delete Selected Expense"):

            st.session_state.confirm_delete = True
            st.session_state.expense_to_delete = (
                expense_options[selected_expense]
            )

        if st.session_state.get("confirm_delete", False):

            st.warning("Are you sure you want to delete this expense?")

            confirm_col1, confirm_col2 = st.columns(2)

            with confirm_col1:

                if st.button("Yes, Delete"):

                    expense_id = st.session_state.expense_to_delete

                    st.session_state.expense_data.pop(expense_id)

                    st.session_state.confirm_delete = False
                    st.session_state.pop("expense_to_delete", None)

                    st.success("Expense deleted successfully!")
                    st.rerun()

            with confirm_col2:

                if st.button("Cancel"):

                    st.session_state.confirm_delete = False
                    st.session_state.pop("expense_to_delete", None)

                    st.rerun()


# ==========================================
# 5. SPENDING ANALYSIS
# ==========================================

st.divider()

st.header("Spending Analysis")

analysis_df = pd.DataFrame(st.session_state.expense_data)

if analysis_df.empty:

    st.info("Add expenses to see spending analysis.")

else:

    analysis_df["date"] = pd.to_datetime(analysis_df["date"])

    # --------------------------------------
    # 5.1 CATEGORY-WISE SPENDING
    # --------------------------------------

    st.subheader("Category-wise Spending")

    category_summary = (
        analysis_df.groupby("category")["amount"]
        .sum()
        .reset_index()
        .sort_values("amount", ascending=False)
    )

    st.dataframe(
        category_summary,
        width="stretch"
    )

    # Chart controls
    col1, col2 = st.columns(2)

    with col1:

        chart_type = st.radio(
            "Select category chart",
            ["Pie Chart", "Bar Chart"],
            horizontal=True
        )

    with col2:

        show_values = st.checkbox(
            "Show chart values",
            value=True
        )

    top_n = st.slider(
        "Number of top categories",
        min_value=1,
        max_value=len(category_summary),
        value=min(5, len(category_summary))
    )

    top_categories = category_summary.head(top_n)

    # --------------------------------------
    # 5.2 PIE / BAR CHART
    # --------------------------------------

    fig, ax = plt.subplots(figsize=(8, 5))

    if chart_type == "Pie Chart":

        ax.pie(
            top_categories["amount"],
            labels=top_categories["category"],
            autopct="%1.1f%%" if show_values else None,
            startangle=90
        )

        ax.set_title("Category-wise Spending Distribution")

    else:

        sns.barplot(
            data=top_categories,
            x="category",
            y="amount",
            ax=ax
        )

        ax.set_title("Category-wise Spending")
        ax.set_xlabel("Category")
        ax.set_ylabel("Amount (₹)")

        if show_values:

            ax.bar_label(
                ax.containers[0],
                fmt="₹%.2f",
                padding=3
            )

    st.pyplot(fig)
    plt.close(fig)

    # --------------------------------------
    # 5.3 MONTHLY SPENDING TREND
    # --------------------------------------

    st.subheader("Monthly Spending Trend")

    analysis_df["month"] = (
        analysis_df["date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly_summary = (
        analysis_df.groupby("month")["amount"]
        .sum()
        .reset_index()
        .sort_values("month")
    )

    fig2, ax2 = plt.subplots(figsize=(10, 5))

    sns.lineplot(
        data=monthly_summary,
        x="month",
        y="amount",
        marker="o",
        ax=ax2
    )

    ax2.set_title("Monthly Expense Trend")
    ax2.set_xlabel("Month")
    ax2.set_ylabel("Total Spending (₹)")
    ax2.tick_params(axis="x", rotation=45)

    st.pyplot(fig2)
    plt.close(fig2)

    # --------------------------------------
    # 5.4 DAILY SPENDING ANALYSIS
    # --------------------------------------

    st.subheader("Daily Spending Analysis")

    daily_summary = (
        analysis_df.groupby("date")["amount"]
        .sum()
        .reset_index()
        .sort_values("date")
    )

    fig3, ax3 = plt.subplots(figsize=(10, 5))

    sns.barplot(
        data=daily_summary,
        x="date",
        y="amount",
        ax=ax3
    )

    ax3.set_title("Daily Expense Analysis")
    ax3.set_xlabel("Date")
    ax3.set_ylabel("Total Spending (₹)")
    ax3.tick_params(axis="x", rotation=45)

    st.pyplot(fig3)
    plt.close(fig3)


# ==========================================
# 6. ADVANCED DASHBOARD & INSIGHTS
# ==========================================

st.divider()

st.header("Advanced Dashboard & Insights")

insights_df = pd.DataFrame(st.session_state.expense_data)

if insights_df.empty:

    st.info("Add expenses to see advanced dashboard insights.")

else:

    insights_df["date"] = pd.to_datetime(insights_df["date"])

    current_date = pd.Timestamp.today()

    current_month = current_date.month
    current_year = current_date.year

    previous_month_date = current_date - pd.DateOffset(months=1)

    previous_month = previous_month_date.month
    previous_year = previous_month_date.year

    # --------------------------------------
    # 6.1 HIGHEST EXPENSE
    # --------------------------------------

    st.subheader("Highest Expense")

    highest_expense_index = insights_df["amount"].idxmax()

    highest_expense = insights_df.loc[highest_expense_index]

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Highest Amount",
            f"₹{highest_expense['amount']:,.2f}"
        )

    with col2:

        st.metric(
            "Expense Title",
            highest_expense["expense_title"]
        )

    with col3:

        st.metric(
            "Category",
            highest_expense["category"]
        )

    st.caption(
        f"Transaction Date: {highest_expense['date'].date()}"
    )

    st.divider()

    # --------------------------------------
    # 6.2 MOST-USED CATEGORY
    # --------------------------------------

    st.subheader("Most-used Category")

    category_counts = insights_df["category"].value_counts()

    most_used_category = category_counts.idxmax()

    most_used_count = category_counts.max()

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Most-used Category",
            most_used_category
        )

    with col2:

        st.metric(
            "Number of Transactions",
            most_used_count
        )

    st.divider()

    # --------------------------------------
    # 6.3 SPENDING SUMMARY
    # --------------------------------------

    st.subheader("Spending Summary")

    category_totals = (
        insights_df.groupby("category")["amount"]
        .sum()
        .sort_values(ascending=False)
    )

    highest_spending_category = category_totals.idxmax()

    lowest_spending_category = category_totals.idxmin()

    unique_categories = insights_df["category"].nunique()

    current_month_df = insights_df[
        (insights_df["date"].dt.month == current_month) &
        (insights_df["date"].dt.year == current_year)
    ]

    current_month_expenses = current_month_df["amount"].sum()

    current_month_transactions = len(current_month_df)

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "Highest Spending Category",
            highest_spending_category,
            f"₹{category_totals.max():,.2f}"
        )

        st.metric(
            "Unique Categories Used",
            unique_categories
        )

    with col2:

        st.metric(
            "Lowest Spending Category",
            lowest_spending_category,
            f"₹{category_totals.min():,.2f}"
        )

        st.metric(
            "Transactions This Month",
            current_month_transactions
        )

    st.divider()

    # --------------------------------------
    # 6.4 MONTHLY BUDGET TRACKING
    # --------------------------------------

    st.subheader("Monthly Budget Tracking")

    monthly_budget = st.number_input(
        "Set Your Monthly Budget (₹)",
        min_value=0.0,
        step=500.0,
        key="monthly_budget"
    )

    if monthly_budget > 0:

        remaining_budget = (
            monthly_budget - current_month_expenses
        )

        budget_percentage = (
            current_month_expenses / monthly_budget
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Monthly Budget",
                f"₹{monthly_budget:,.2f}"
            )

        with col2:

            st.metric(
                "Amount Spent",
                f"₹{current_month_expenses:,.2f}"
            )

        with col3:

            st.metric(
                "Remaining Budget",
                f"₹{remaining_budget:,.2f}"
            )

        st.write("Budget Consumption")

        st.progress(
            min(budget_percentage, 1.0)
        )

        st.write(
            f"{budget_percentage * 100:.1f}% of your budget used"
        )

        if budget_percentage > 1:

            st.error("You have exceeded your monthly budget!")

        elif budget_percentage >= 0.9:

            st.warning(
                "You have used at least 90% of your monthly budget."
            )

        else:

            st.success("Your spending is within budget.")

    else:

        st.info("Set a monthly budget to track your spending.")

    st.divider()

    # --------------------------------------
    # 6.5 MONTHLY SPENDING COMPARISON
    # --------------------------------------

    st.subheader("Monthly Spending Comparison")

    previous_month_df = insights_df[
        (insights_df["date"].dt.month == previous_month) &
        (insights_df["date"].dt.year == previous_year)
    ]

    previous_month_expenses = previous_month_df["amount"].sum()

    spending_difference = (
        current_month_expenses - previous_month_expenses
    )

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Current Month",
            f"₹{current_month_expenses:,.2f}"
        )

    with col2:

        st.metric(
            "Previous Month",
            f"₹{previous_month_expenses:,.2f}"
        )

    with col3:

        if previous_month_expenses > 0:

            percentage_change = (
                spending_difference / previous_month_expenses
            ) * 100

            st.metric(
                "Spending Change",
                f"{percentage_change:+.2f}%",
                delta=f"₹{spending_difference:+,.2f}",
                delta_color="inverse"
            )

        elif current_month_expenses > 0:

            st.metric(
                "Spending Change",
                "New spending",
                delta=f"₹{spending_difference:+,.2f}",
                delta_color="inverse"
            )

        else:

            st.metric(
                "Spending Change",
                "No change"
            )

    if spending_difference > 0:

        st.warning(
            "Your spending has increased compared to the previous month."
        )

    elif spending_difference < 0:

        st.success(
            "Your spending has decreased compared to the previous month."
        )

    else:

        st.info(
            "Your spending is equal to the previous month."
        )


# ==========================================
# 7. FOOTER
# ==========================================

st.divider()

st.caption(
    "Personal Expense Tracker | Built with Python, "
    "Streamlit, Pandas, Matplotlib and Seaborn"
)
