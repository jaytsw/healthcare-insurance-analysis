# Healthcare insurance charges dashboard (Unit 1, Task 2)
# Run it from the project folder with:  streamlit run app.py
# It reads the cleaned file made by the notebook and uses the same
# calculations, so its figures match the notebook.

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st

# ---------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------
DATA_PATH = "data/cleaned/insurance_cleaned.csv"

# The same colours as the notebook charts
SMOKING_COLOURS = {"Non-smoker": "#257de0", "Smoker": "#f47230"}
MEAN_COLOUR = "#00b894"
MEDIAN_COLOUR = "#6a4ce2"
ALL_RECORDS_COLOUR = "#8d99ae"

CHARGES_LABEL = "Recorded charges (currency not stated in source)"
BMI_ORDER = ["Underweight", "Healthy weight", "Overweight", "Obese"]

# Task 3.2: paste the verified management summary between the quotes.
# It appears above the tabs once it is filled in.
MANAGEMENT_SUMMARY = ""


# ---------------------------------------------------------------------
# Functions
# ---------------------------------------------------------------------
# Read the cleaned file. st.cache_data keeps it in memory, so the file
# is not read again every time a filter changes.
@st.cache_data
def load_data():
    return pd.read_csv(DATA_PATH)


# Summary statistics of charges for each group in a column
# (the same function as in the notebook, Section 7)
def summarise_charges(df, group_column):
    summary = df.groupby(group_column)["charges"].describe()
    summary = summary.rename(columns={"count": "people", "25%": "Q1",
                                      "50%": "median", "75%": "Q3"})
    summary["people"] = summary["people"].astype(int)
    return summary.round(2)


# Show a chart on the page, then close it to free memory
def show_chart(fig):
    st.pyplot(fig)
    plt.close(fig)


# ---------------------------------------------------------------------
# Page title
# ---------------------------------------------------------------------
st.set_page_config(page_title="Healthcare insurance charges", layout="wide")
st.title("Healthcare insurance charges")
st.write(
    "How do recorded medical insurance charges vary with smoking status, "
    "age, BMI and region? Use the filters on the left to focus on a group. "
    "All figures show associations in this dataset, not causes."
)

# ---------------------------------------------------------------------
# Load the data (stop with a clear message if the file is missing)
# ---------------------------------------------------------------------
try:
    insurance_df = load_data()
except FileNotFoundError:
    st.error(
        "The cleaned data file was not found. Run the notebook first to "
        "create data/cleaned/insurance_cleaned.csv, then refresh this page."
    )
    st.stop()

# ---------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------
st.sidebar.header("Filters")
smoking_options = sorted(insurance_df["smoking_status"].unique())
region_options = sorted(insurance_df["region"].unique())
age_options = sorted(insurance_df["age_band"].unique())

chosen_smoking = st.sidebar.multiselect(
    "Smoking status", smoking_options, default=smoking_options)
chosen_regions = st.sidebar.multiselect(
    "Region", region_options, default=region_options)
chosen_ages = st.sidebar.multiselect(
    "Age band", age_options, default=age_options)

# Keep only the rows that match all three filters
filtered = insurance_df[
    insurance_df["smoking_status"].isin(chosen_smoking)
    & insurance_df["region"].isin(chosen_regions)
    & insurance_df["age_band"].isin(chosen_ages)
]

# An empty selection gets a warning instead of an error
if len(filtered) == 0:
    st.warning(
        "No records match the current filters. "
        "Choose at least one option in each filter."
    )
    st.stop()

# ---------------------------------------------------------------------
# Key figures
# ---------------------------------------------------------------------
smokers = filtered[filtered["smoker"] == "yes"]
smoker_share = len(smokers) / len(filtered) * 100

# :,.0f shows a number with commas and no decimal places
col1, col2, col3, col4 = st.columns(4)
col1.metric("Records selected", f"{len(filtered):,} of {len(insurance_df):,}")
col2.metric("Mean charge", f"{filtered['charges'].mean():,.0f}")
col3.metric("Median charge", f"{filtered['charges'].median():,.0f}")
col4.metric("Smokers", f"{smoker_share:.1f}%")

if MANAGEMENT_SUMMARY != "":
    st.subheader("Management summary")
    st.write(MANAGEMENT_SUMMARY)

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Overview", "Q1 Smoking", "Q2 Age and BMI", "Q3 Regions",
     "About the data"])

# ---------------------------------------------------------------------
# Overview tab: how charges are distributed
# ---------------------------------------------------------------------
with tab1:
    st.subheader("How are recorded charges distributed?")
    mean_charge = filtered["charges"].mean()
    median_charge = filtered["charges"].median()

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.hist(filtered["charges"], bins=40, color=ALL_RECORDS_COLOUR,
            edgecolor="white")
    ax.axvline(mean_charge, color=MEAN_COLOUR, linestyle="--", linewidth=2,
               label=f"Mean: {mean_charge:,.0f}")
    ax.axvline(median_charge, color=MEDIAN_COLOUR, linewidth=2,
               label=f"Median: {median_charge:,.0f}")
    ax.set_title(f"Distribution of recorded charges "
                 f"({len(filtered):,} records)")
    ax.set_xlabel(CHARGES_LABEL)
    ax.set_ylabel("Number of records")
    ax.legend()
    show_chart(fig)

    st.caption(
        "When the mean is well above the median, a few very high charges "
        "are pulling the mean up, so the median is the better guide to a "
        "typical charge."
    )

# ---------------------------------------------------------------------
# Q1 tab: smokers and non-smokers
# ---------------------------------------------------------------------
with tab2:
    st.subheader("Q1: How do charges differ between smokers and "
                 "non-smokers?")

    # Collect the charges of each smoking group that has records
    groups = []
    labels = []
    colours = []
    for status in ["Non-smoker", "Smoker"]:
        group = filtered[filtered["smoking_status"] == status]["charges"]
        if len(group) > 0:
            groups.append(group)
            labels.append(f"{status} (n = {len(group):,})")
            colours.append(SMOKING_COLOURS[status])

    fig, ax = plt.subplots(figsize=(8, 4.5))
    boxes = ax.boxplot(groups, patch_artist=True,
                       medianprops={"color": "black"})
    for box, colour in zip(boxes["boxes"], colours):
        box.set_facecolor(colour)
    ax.set_xticks(range(1, len(labels) + 1), labels)
    ax.set_title("Recorded charges by smoking status")
    ax.set_xlabel("Smoking status")
    ax.set_ylabel(CHARGES_LABEL)
    show_chart(fig)

    st.dataframe(summarise_charges(filtered, "smoking_status"))

    if len(groups) == 2:
        ratio = groups[1].median() / groups[0].median()
        st.caption(
            f"For this selection, the smokers' median charge is "
            f"{ratio:.1f} times the non-smokers' median. This is an "
            f"association, not proof that smoking causes the difference."
        )
    else:
        st.caption("Select both smoking groups to compare them.")

# ---------------------------------------------------------------------
# Q2 tab: age, BMI and charges
# ---------------------------------------------------------------------
with tab3:
    st.subheader("Q2: What relationships are visible between age, BMI "
                 "and charges?")
    statuses = sorted(filtered["smoking_status"].unique())
    left, right = st.columns(2)

    with left:
        fig, ax = plt.subplots(figsize=(6, 4.5))
        sns.scatterplot(data=filtered, x="age", y="charges",
                        hue="smoking_status", hue_order=statuses,
                        palette=SMOKING_COLOURS, alpha=0.7, ax=ax)
        ax.set_title("Age and recorded charges")
        ax.set_xlabel("Age (years)")
        ax.set_ylabel(CHARGES_LABEL)
        ax.legend(title="Smoking status")
        show_chart(fig)

    with right:
        fig, ax = plt.subplots(figsize=(6, 4.5))
        sns.scatterplot(data=filtered, x="bmi", y="charges",
                        hue="smoking_status", hue_order=statuses,
                        palette=SMOKING_COLOURS, alpha=0.7, ax=ax)
        ax.axvline(30, color="grey", linestyle=":", label="BMI 30")
        ax.set_title("BMI and recorded charges")
        ax.set_xlabel("BMI")
        ax.set_ylabel(CHARGES_LABEL)
        ax.legend(title="Smoking status")
        show_chart(fig)

    # Correlation with charges (only worked out for 3 or more records)
    # (worked out on a small table, the same way as the notebook)
    if len(filtered) >= 3:
        columns = ["age", "bmi", "charges"]
        pearson = filtered[columns].corr()
        spearman = filtered[columns].corr(method="spearman")
        correlation = pd.DataFrame({"Pearson r": pearson["charges"],
                                    "Spearman rho": spearman["charges"]})
        st.dataframe(correlation.drop("charges").round(2))

    # Median charges by BMI category, for each smoking group
    bmi_table = filtered.pivot_table(values="charges", index="bmi_category",
                                     columns="smoking_status",
                                     aggfunc="median")
    st.dataframe(bmi_table.reindex(BMI_ORDER).round(2))

    st.caption(
        "In the full dataset, charges rise with age, and BMI is strongly "
        "linked to charges among smokers but hardly at all among "
        "non-smokers. These are associations, not causes."
    )

# ---------------------------------------------------------------------
# Q3 tab: regions
# ---------------------------------------------------------------------
with tab4:
    st.subheader("Q3: How do charges compare across regions?")
    region_table = summarise_charges(filtered, "region")

    fig, ax = plt.subplots(figsize=(9, 4.5))
    region_table[["mean", "median"]].plot(
        kind="bar", ax=ax, color=[MEAN_COLOUR, MEDIAN_COLOUR])

    # Show the number of people under each region name
    labels = []
    for region in region_table.index:
        people = region_table.loc[region, "people"]
        labels.append(f"{region}\n(n = {people:,})")
    ax.set_xticklabels(labels, rotation=0)

    ax.set_title("Mean and median recorded charges by region")
    ax.set_xlabel("Region")
    ax.set_ylabel(CHARGES_LABEL)
    ax.legend(["Mean", "Median"])
    show_chart(fig)
    st.dataframe(region_table)

    # The same comparison within each smoking group
    region_by_smoking = filtered.pivot_table(
        values="charges", index="region", columns="smoking_status",
        aggfunc="median")
    colours = []
    for status in region_by_smoking.columns:
        colours.append(SMOKING_COLOURS[status])

    fig, ax = plt.subplots(figsize=(9, 4.5))
    region_by_smoking.plot(kind="bar", ax=ax, color=colours, rot=0)
    ax.set_title("Median recorded charges by region, within each "
                 "smoking group")
    ax.set_xlabel("Region")
    ax.set_ylabel(CHARGES_LABEL)
    ax.legend(title="Smoking status")
    show_chart(fig)

    # Share of smokers in each region (0 where a region has no smokers)
    smokers_per_region = smokers.groupby("region").size()
    people_per_region = filtered.groupby("region").size()
    smoker_share_by_region = smokers_per_region / people_per_region * 100
    smoker_share_by_region = smoker_share_by_region.fillna(0).round(1)
    st.dataframe(smoker_share_by_region.rename("smokers (%)"))

    st.caption(
        "If the order of the regions changes once smokers and non-smokers "
        "are compared separately, the overall differences partly reflect "
        "how many smokers each region has (confounding)."
    )

# ---------------------------------------------------------------------
# About tab: source, cleaning and limitations
# ---------------------------------------------------------------------
with tab5:
    st.subheader("About the data")
    duplicates = insurance_df["possible_duplicate"].sum()
    high_charges = insurance_df["high_charge_flag"].sum()
    st.markdown(
        f"""
- **Source:** Healthcare Insurance dataset on Kaggle (user
  willianoliveiragibin), downloaded as `insurance.csv`. It is secondary
  data.
- **Records:** {len(insurance_df):,} people. Fields: age, sex, BMI, number
  of children, smoker, region and recorded charges.
- **Cleaning:** no missing values were found and no records were removed.
  {duplicates} repeated row and {high_charges} unusually high charges are
  flagged, not deleted.
- **Charges** are shown as recorded. The source file does not state the
  currency, or whether charges are premiums or claims.
- **Limits:** there are no dates, diagnoses or treatments, so the
  dashboard shows associations, not causes. Results describe this
  dataset only and must not be used to price or refuse cover for
  individuals.
- **Method:** `notebooks/healthcare_insurance_analysis.ipynb`.
"""
    )
