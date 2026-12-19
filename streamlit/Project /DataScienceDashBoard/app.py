
import streamlit as st
import pandas as pd
import io
import hashlib
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(
    page_title="Data Science Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("Interactive Data Science Dashboard")
st.write("Upload, explore, analyze, clean and visualize your dataset.")

# ==========================================
# STAGE 1: CSV UPLOAD
# ==========================================

uploaded_file = st.file_uploader(
    "Upload CSV file",
    type="csv"
)

if uploaded_file is not None:

    df = pd.read_csv(uploaded_file)

    # Identify the uploaded file so session state resets
    # when a different file is uploaded.
    file_signature = hashlib.md5(
        uploaded_file.getvalue()
    ).hexdigest()

    if st.session_state.get("file_signature") != file_signature:
        st.session_state.file_signature = file_signature
        st.session_state.cleaned_df = df.copy()

    # Original dataset remains unchanged.
    cleaned_df = st.session_state.cleaned_df

    st.success("Dataset uploaded successfully!")

    # ==========================================
    # STAGE 1: DATASET OVERVIEW
    # ==========================================

    st.header("1. Dataset Overview")
    st.dataframe(df)

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Rows", df.shape[0])

    with col2:
        st.metric("Total Columns", df.shape[1])

    st.subheader("Column Names")
    st.write(df.columns.to_list())

    st.subheader("Column Data Types")
    st.dataframe(df.dtypes)

    buffer = io.StringIO()
    df.info(buf=buffer)
    st.text(buffer.getvalue())

    # ==========================================
    # STAGE 2: DATA EXPLORATION
    # ==========================================

    st.header("2. Data Exploration")

    numerical_columns = df.select_dtypes(
        include="number"
    ).columns

    categorical_columns = df.select_dtypes(
        include=["object", "category", "string", "bool"]
    ).columns

    if len(numerical_columns) > 0:
        st.subheader("Numerical Statistical Summary")
        st.dataframe(df[numerical_columns].describe())
    else:
        st.info("No numerical columns found.")

    if len(categorical_columns) > 0:
        st.subheader("Categorical Statistical Summary")
        st.dataframe(df[categorical_columns].describe())
    else:
        st.info("No categorical columns found.")

    st.subheader("Unique Values Count")
    st.dataframe(df.nunique())

    if len(df.columns) > 0:
        selected_col = st.selectbox(
            "Choose a column to explore",
            df.columns,
            key="explore_column"
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.subheader("Column Values")
            st.dataframe(df[selected_col])

        with col2:
            st.subheader("Unique Values")
            st.write(df[selected_col].unique())

        with col3:
            st.subheader("Value Counts")
            st.dataframe(df[selected_col].value_counts())

    # ==========================================
    # STAGE 3: DATA QUALITY ANALYSIS
    # ==========================================

    st.header("3. Data Quality Analysis")

    # Missing value analysis
    st.subheader("Missing Value Analysis")

    missing_report = pd.DataFrame({
        "Missing Values": df.isnull().sum(),
        "Missing Percentage": (
            df.isnull().sum() / len(df) * 100
            if len(df) > 0 else 0
        )
    })

    missing_report = missing_report[
        missing_report["Missing Values"] > 0
    ]

    if missing_report.empty:
        st.success("No missing values found!")
    else:
        st.dataframe(missing_report)

    # Duplicate analysis
    st.subheader("Duplicate Analysis")

    total_duplicates = df.duplicated().sum()

    duplicate_percentage = (
        total_duplicates / len(df) * 100
        if len(df) > 0 else 0
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Duplicate Rows", total_duplicates)

    with col2:
        st.metric(
            "Duplicate Percentage",
            f"{duplicate_percentage:.2f}%"
        )

    if total_duplicates > 0:
        st.dataframe(df[df.duplicated()])
    else:
        st.success("No duplicate records found!")

    # Data type analysis
    st.subheader("Data Type Analysis")

    dtype_report = pd.DataFrame({
        "Column": df.columns,
        "Data Type": df.dtypes.astype(str).values
    })

    st.dataframe(dtype_report)
    st.write("Column Count by Data Type")
    st.dataframe(df.dtypes.value_counts())

    # Complete quality report
    st.subheader("Complete Data Quality Report")

    quality_report = pd.DataFrame({
        "Data Type": df.dtypes.astype(str),
        "Missing Values": df.isnull().sum(),
        "Missing Percentage": (
            df.isnull().sum() / len(df) * 100
            if len(df) > 0 else 0
        ),
        "Unique Values": df.nunique()
    })

    st.dataframe(quality_report)

    # ==========================================
    # STAGE 4: DATA CLEANING
    # ==========================================

    st.header("4. Data Cleaning")

    st.write(
        "Apply cleaning operations to your dataset. "
        "The original uploaded dataset will remain unchanged."
    )

    # ------------------------------------------
    # GROUP 1: MISSING VALUE HANDLING
    # ------------------------------------------

    st.subheader("4.1 Handle Missing Values")

    missing_count = cleaned_df.isnull().sum().sum()

    st.metric("Current Missing Values", missing_count)

    missing_action = st.radio(
        "Choose a missing value handling method",
        [
            "Drop rows with missing values",
            "Fill numerical values with mean",
            "Fill numerical values with median",
            "Fill categorical values with mode"
        ],
        key="missing_action"
    )

    if st.button("Apply Missing Value Treatment"):

        if missing_action == "Drop rows with missing values":

            cleaned_df = cleaned_df.dropna()

        elif missing_action in [
            "Fill numerical values with mean",
            "Fill numerical values with median"
        ]:

            numeric_cols = cleaned_df.select_dtypes(
                include="number"
            ).columns

            for col in numeric_cols:

                if cleaned_df[col].notna().any():

                    if missing_action.endswith("mean"):
                        fill_value = cleaned_df[col].mean()
                    else:
                        fill_value = cleaned_df[col].median()

                    cleaned_df[col] = cleaned_df[col].fillna(
                        fill_value
                    )

        elif missing_action == "Fill categorical values with mode":

            categorical_cols = cleaned_df.select_dtypes(
                include=["object", "category", "string"]
            ).columns

            for col in categorical_cols:

                modes = cleaned_df[col].mode()

                if not modes.empty:
                    cleaned_df[col] = cleaned_df[col].fillna(
                        modes[0]
                    )

        st.session_state.cleaned_df = cleaned_df
        st.success("Missing value treatment applied!")

    # ------------------------------------------
    # GROUP 2: DUPLICATE REMOVAL
    # ------------------------------------------

    st.subheader("4.2 Remove Duplicate Rows")

    duplicate_count = cleaned_df.duplicated().sum()

    st.metric("Current Duplicate Rows", duplicate_count)

    if st.button("Remove Duplicate Rows"):

        cleaned_df = cleaned_df.drop_duplicates()

        st.session_state.cleaned_df = cleaned_df

        st.success("Duplicate rows removed!")

    # ------------------------------------------
    # GROUP 3: DATA TYPE CONVERSION
    # ------------------------------------------

    st.subheader("4.3 Convert Data Types")

    if len(cleaned_df.columns) > 0:

        selected_dtype_col = st.selectbox(
            "Select column for conversion",
            cleaned_df.columns,
            key="dtype_column"
        )

        target_dtype = st.selectbox(
            "Choose target data type",
            ["Integer", "Float", "String", "Datetime"],
            key="target_dtype"
        )

        if st.button("Convert Data Type"):

            try:

                if target_dtype == "Integer":
                    converted = pd.to_numeric(
                        cleaned_df[selected_dtype_col],
                        errors="coerce"
                    ).astype("Int64")

                elif target_dtype == "Float":
                    converted = pd.to_numeric(
                        cleaned_df[selected_dtype_col],
                        errors="coerce"
                    )

                elif target_dtype == "String":
                    converted = cleaned_df[
                        selected_dtype_col
                    ].astype("string")

                else:
                    converted = pd.to_datetime(
                        cleaned_df[selected_dtype_col],
                        errors="coerce"
                    )

                cleaned_df[selected_dtype_col] = converted

                st.session_state.cleaned_df = cleaned_df

                st.success(
                    f"{selected_dtype_col} converted to {target_dtype}!"
                )

            except (ValueError, TypeError, OverflowError) as error:
                st.error(f"Conversion failed: {error}")

    # ------------------------------------------
    # GROUP 4: COLUMN OPERATIONS
    # ------------------------------------------

    st.subheader("4.4 Column Operations")

    if len(cleaned_df.columns) > 0:

        columns_to_drop = st.multiselect(
            "Select columns to remove",
            cleaned_df.columns,
            key="columns_to_drop"
        )

        if st.button("Remove Selected Columns"):

            if columns_to_drop:

                cleaned_df = cleaned_df.drop(
                    columns=columns_to_drop
                )

                st.session_state.cleaned_df = cleaned_df

                st.success("Selected columns removed!")

            else:
                st.warning("Please select at least one column.")

    if len(cleaned_df.columns) > 0:

        rename_col = st.selectbox(
            "Select column to rename",
            cleaned_df.columns,
            key="rename_column"
        )

        new_name = st.text_input(
            "Enter new column name",
            key="new_column_name"
        )

        if st.button("Rename Column"):

            new_name = new_name.strip()

            if not new_name:
                st.warning("Column name cannot be empty.")

            elif new_name in cleaned_df.columns and new_name != rename_col:
                st.warning("A column with this name already exists.")

            else:
                cleaned_df = cleaned_df.rename(
                    columns={rename_col: new_name}
                )

                st.session_state.cleaned_df = cleaned_df

                st.success("Column renamed successfully!")

    # ------------------------------------------
    # GROUP 5: FINAL CLEANED DATASET
    # ------------------------------------------

    st.subheader("4.5 Original vs Cleaned Dataset")

    # Always retrieve the latest saved version
    cleaned_df = st.session_state.cleaned_df

    col1, col2 = st.columns(2)

    with col1:
        st.write("Original Dataset")
        st.dataframe(df)

    with col2:
        st.write("Cleaned Dataset")
        st.dataframe(cleaned_df)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Original Rows", len(df))

    with col2:
        st.metric("Cleaned Rows", len(cleaned_df))

    with col3:
        st.metric(
            "Remaining Missing Values",
            cleaned_df.isnull().sum().sum()
        )

    st.subheader("Updated Data Types")
    st.dataframe(cleaned_df.dtypes)


    # ==========================================
    # STAGE 5: DATA VISUALIZATION
    # ==========================================

    st.header("5. Data Visualization")

    # Always use the latest cleaned dataset
    cleaned_df = st.session_state.cleaned_df

    if cleaned_df.empty:
        st.warning("The cleaned dataset has no rows to visualize.")

    else:

        # ------------------------------------------
        # GROUP 1: AVAILABLE COLUMNS
        # ------------------------------------------

        numerical_columns = cleaned_df.select_dtypes(
            include="number"
        ).columns.tolist()

        categorical_columns = cleaned_df.select_dtypes(
            include=["object", "category", "string", "bool"]
        ).columns.tolist()

        datetime_columns = cleaned_df.select_dtypes(
            include=["datetime"]
        ).columns.tolist()

        # ------------------------------------------
        # GROUP 2: CHART TYPE SELECTION
        # ------------------------------------------

        chart_type = st.selectbox(
            "Choose Visualization Type",
            [
                "Histogram",
                "Box Plot",
                "Bar Chart",
                "Scatter Plot",
                "Line Chart",
                "Correlation Heatmap"
            ],
            key="chart_type"
        )

        # ------------------------------------------
        # GROUP 3: HISTOGRAM
        # ------------------------------------------

        if chart_type == "Histogram":

            st.subheader("Histogram")

            if not numerical_columns:
                st.warning("No numerical columns available.")

            else:

                selected_column = st.selectbox(
                    "Select numerical column",
                    numerical_columns,
                    key="hist_column"
                )

                bins = st.slider(
                    "Number of bins",
                    min_value=5,
                    max_value=100,
                    value=20,
                    key="hist_bins"
                )

                show_kde = st.checkbox(
                    "Show KDE curve",
                    value=True,
                    key="hist_kde"
                )

                fig, ax = plt.subplots(figsize=(10, 5))

                sns.histplot(
                    data=cleaned_df,
                    x=selected_column,
                    bins=bins,
                    kde=show_kde,
                    ax=ax
                )

                ax.set_title(
                    f"Distribution of {selected_column}"
                )

                ax.set_xlabel(selected_column)
                ax.set_ylabel("Frequency")

                st.pyplot(fig)
                plt.close(fig)

        # ------------------------------------------
        # GROUP 4: BOX PLOT
        # ------------------------------------------

        elif chart_type == "Box Plot":

            st.subheader("Box Plot")

            if not numerical_columns:
                st.warning("No numerical columns available.")

            else:

                selected_column = st.selectbox(
                    "Select numerical column",
                    numerical_columns,
                    key="box_column"
                )

                fig, ax = plt.subplots(figsize=(10, 5))

                sns.boxplot(
                    data=cleaned_df,
                    y=selected_column,
                    ax=ax
                )

                ax.set_title(
                    f"Box Plot of {selected_column}"
                )

                st.pyplot(fig)
                plt.close(fig)

        # ------------------------------------------
        # GROUP 5: BAR CHART
        # ------------------------------------------

        elif chart_type == "Bar Chart":

            st.subheader("Bar Chart")

            if not categorical_columns:
                st.warning("No categorical columns available.")

            else:

                selected_column = st.selectbox(
                    "Select categorical column",
                    categorical_columns,
                    key="bar_column"
                )

                top_n = st.slider(
                    "Number of categories to display",
                    min_value=1,
                    max_value=30,
                    value=10,
                    key="bar_top_n"
                )

                value_counts = (
                    cleaned_df[selected_column]
                    .value_counts()
                    .head(top_n)
                )

                fig, ax = plt.subplots(figsize=(10, 5))

                sns.barplot(
                    x=value_counts.index.astype(str),
                    y=value_counts.values,
                    ax=ax
                )

                ax.set_title(
                    f"Top {top_n} Categories in {selected_column}"
                )

                ax.set_xlabel(selected_column)
                ax.set_ylabel("Count")

                plt.xticks(rotation=45, ha="right")
                fig.tight_layout()

                st.pyplot(fig)
                plt.close(fig)

        # ------------------------------------------
        # GROUP 6: SCATTER PLOT
        # ------------------------------------------

        elif chart_type == "Scatter Plot":

            st.subheader("Scatter Plot")

            if len(numerical_columns) < 2:
                st.warning(
                    "At least two numerical columns are required."
                )

            else:

                col1, col2 = st.columns(2)

                with col1:
                    x_column = st.selectbox(
                        "Select X-axis column",
                        numerical_columns,
                        key="scatter_x"
                    )

                with col2:
                    y_options = [
                        col for col in numerical_columns
                        if col != x_column
                    ]

                    y_column = st.selectbox(
                        "Select Y-axis column",
                        y_options,
                        key="scatter_y"
                    )

                hue_column = st.selectbox(
                    "Color points by category (optional)",
                    ["None"] + categorical_columns,
                    key="scatter_hue"
                )

                fig, ax = plt.subplots(figsize=(10, 5))

                sns.scatterplot(
                    data=cleaned_df,
                    x=x_column,
                    y=y_column,
                    hue=None if hue_column == "None" else hue_column,
                    ax=ax
                )

                ax.set_title(
                    f"{x_column} vs {y_column}"
                )

                st.pyplot(fig)
                plt.close(fig)

        # ------------------------------------------
        # GROUP 7: LINE CHART
        # ------------------------------------------

        elif chart_type == "Line Chart":

            st.subheader("Line Chart")

            x_options = (
                numerical_columns
                + datetime_columns
            )

            if not numerical_columns or not x_options:
                st.warning(
                    "A numerical Y-axis column and a numerical "
                    "or datetime X-axis column are required."
                )

            else:

                col1, col2 = st.columns(2)

                with col1:
                    x_column = st.selectbox(
                        "Select X-axis column",
                        x_options,
                        key="line_x"
                    )

                with col2:
                    y_column = st.selectbox(
                        "Select Y-axis column",
                        numerical_columns,
                        key="line_y"
                    )

                line_df = cleaned_df[
                    [x_column, y_column]
                ].dropna().sort_values(by=x_column)

                fig, ax = plt.subplots(figsize=(10, 5))

                sns.lineplot(
                    data=line_df,
                    x=x_column,
                    y=y_column,
                    ax=ax
                )

                ax.set_title(
                    f"{y_column} Trend"
                )

                ax.set_xlabel(x_column)
                ax.set_ylabel(y_column)

                plt.xticks(rotation=45, ha="right")
                fig.tight_layout()

                st.pyplot(fig)
                plt.close(fig)

        # ------------------------------------------
        # GROUP 8: CORRELATION HEATMAP
        # ------------------------------------------

        elif chart_type == "Correlation Heatmap":

            st.subheader("Correlation Heatmap")

            if len(numerical_columns) < 2:
                st.warning(
                    "At least two numerical columns are required."
                )

            else:

                selected_columns = st.multiselect(
                    "Select columns for correlation",
                    numerical_columns,
                    default=numerical_columns,
                    key="heatmap_columns"
                )

                if len(selected_columns) < 2:

                    st.warning(
                        "Select at least two numerical columns."
                    )

                else:

                    correlation = cleaned_df[
                        selected_columns
                    ].corr()

                    fig, ax = plt.subplots(
                        figsize=(10, 6)
                    )

                    sns.heatmap(
                        correlation,
                        annot=True,
                        cmap="coolwarm",
                        fmt=".2f",
                        vmin=-1,
                        vmax=1,
                        ax=ax
                    )

                    ax.set_title(
                        "Correlation Heatmap"
                    )

                    st.pyplot(fig)
                    plt.close(fig)


    # Reset cleaned dataset
    if st.button("Reset to Original Dataset"):

        st.session_state.cleaned_df = df.copy()

        st.success("Cleaned dataset has been reset.")

        st.rerun()

else:

    st.info("Please upload a CSV file to get started.")
