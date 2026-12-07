
import pandas as pd
import streamlit as st
from pathlib import Path

st.set_page_config(
    page_title="Weather Intelligence",
    page_icon="🌤️",
    layout="wide"
)

# WEBSITE DESIGN
st.markdown("""
<style>
    [data-testid="stMetric"] {
        background-color: #142B49;
        padding: 22px;
        border-radius: 16px;
        border: 1px solid #345578;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 12px;
    }

    .stTabs [data-baseweb="tab"] {
        background-color: #142B49;
        border-radius: 10px;
        padding: 12px 24px;
        height: 50px;
    }

    .stTabs [aria-selected="true"] {
        background-color: #245C98;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# 1. THE QUESTION
st.markdown("""
<div style="
    background: linear-gradient(120deg, #142B49, #245C98);
    padding: 40px;
    border-radius: 20px;
    border: 1px solid #41658C;
    margin-bottom: 25px;
">
    <p style="color: #93C5FD; letter-spacing: 3px;">
        DATA QUEST • WEATHER INTELLIGENCE
    </p>
    <h1 style="color: white; font-size: 42px;">
        Does the weather decide what is for lunch? 🌤️
    </h1>
    <p style="color: #CBDDF5; font-size: 18px;">
        Exploring the connection between weather and cafeteria sales.
    </p>
    <hr style="border-color: #41658C;">
    <p style="color: #BFDBFE;">
        By Ali Al-Qallaf · Mr. Munir's Institution of NAS
    </p>
</div>
""", unsafe_allow_html=True)

# 2. LOAD THE DATA
@st.cache_data
def load_data():
    file_path = Path(__file__).parent / "Cafeteria_sales.csv"
    return pd.read_csv(file_path)

df = load_data()
df.info()

# 3. CLEAN IT
clean = df.copy()

clean["temperature_c"] = clean["temperature_c"].fillna(
    clean.groupby("date")["temperature_c"].transform("mean")
)

clean["weather"] = clean["weather"].str.strip().str.title()
clean["item"] = clean["item"].str.strip().str.title()
clean["category"] = clean["category"].str.strip().str.title()

clean["date"] = pd.to_datetime(clean["date"])

clean = clean.drop_duplicates()

# NAVIGATION TABS
overview, dataset, analysis, findings = st.tabs([
    "🏠 Overview",
    "📁 Dataset",
    "📊 Analysis",
    "💡 Findings"
])

# OVERVIEW PAGE
with overview:
    st.header("Welcome to Weather Intelligence")

    st.write(
        "Does a sunny day make students crave cold drinks? "
        "Does rainy weather increase demand for hot food? "
        "Explore the data to discover the connection."
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Cleaned Records", len(clean))
    col2.metric("Menu Items", clean["item"].nunique())
    col3.metric("Weather Conditions", clean["weather"].nunique())
    col4.metric("Missing Values", int(clean.isna().sum().sum()))

    st.divider()

    st.header("Explore the weather")

    sunny, rainy, hot = st.columns(3)

    with sunny:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #174B85, #3984C6);
            padding: 30px;
            border-radius: 18px;
            text-align: center;
        ">
            <div style="font-size: 65px;">☀️</div>
            <h2 style="color: white;">Sunny Days</h2>
            <p style="color: #DCEEFF;">Clear skies and cafeteria choices</p>
        </div>
        """, unsafe_allow_html=True)

        sunny_data = clean[clean["weather"] == "Sunny"]

        st.metric(
            "Average Temperature",
            f"{sunny_data['temperature_c'].mean():.1f} °C"
        )

    with rainy:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #243B55, #526D82);
            padding: 30px;
            border-radius: 18px;
            text-align: center;
        ">
            <div style="font-size: 65px;">🌧️</div>
            <h2 style="color: white;">Rainy Days</h2>
            <p style="color: #DCEEFF;">Rain, clouds and warm meals</p>
        </div>
        """, unsafe_allow_html=True)

        rainy_data = clean[clean["weather"] == "Rainy"]

        st.metric(
            "Average Temperature",
            f"{rainy_data['temperature_c'].mean():.1f} °C"
        )

    with hot:
        st.markdown("""
        <div style="
            background: linear-gradient(135deg, #93451D, #D98B36);
            padding: 30px;
            border-radius: 18px;
            text-align: center;
        ">
            <div style="font-size: 65px;">🌡️</div>
            <h2 style="color: white;">Hot Days</h2>
            <p style="color: #FFF1D6;">Rising temperatures and refreshments</p>
        </div>
        """, unsafe_allow_html=True)

        hot_data = clean[clean["weather"] == "Hot"]

        st.metric(
            "Average Temperature",
            f"{hot_data['temperature_c'].mean():.1f} °C"
        )

# DATASET PAGE
with dataset:
    st.header("Data Explorer")

    with st.expander("Peek at the raw data"):
        st.dataframe(df.head(20))
        st.write("Missing values:", df.isna().sum())

    st.header("What I cleaned")

    st.write(
        "I filled missing temperatures using readings from the same date, "
        "corrected inconsistent capitalization, removed unnecessary spaces, "
        "and removed duplicate records."
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Missing Values Fixed",
        int(df.isna().sum().sum() - clean.isna().sum().sum())
    )

    col2.metric(
        "Duplicates Removed",
        len(df) - len(clean)
    )

    col3.metric(
        "Remaining Missing Values",
        int(clean.isna().sum().sum())
    )

    st.subheader("Cleaned Dataset")
    st.dataframe(clean)

    with st.expander("Verify remaining missing values"):
        st.dataframe(clean.isna().sum())

    st.download_button(
        label="⬇️ Download Cleaned Dataset",
        data=clean.to_csv(index=False),
        file_name="cleaned_cafeteria.csv",
        mime="text/csv"
    )

# 4. CHARTS
with analysis:
    st.header("Visual Analysis")

    st.write("Use the filters below to explore cafeteria sales.")

    col1, col2 = st.columns(2)

    with col1:
        selected_weather = st.multiselect(
            "Select weather conditions",
            options=sorted(clean["weather"].unique()),
            default=sorted(clean["weather"].unique())
        )

    with col2:
        selected_items = st.multiselect(
            "Select menu items",
            options=sorted(clean["item"].unique()),
            default=sorted(clean["item"].unique())
        )

    filtered = clean[
        clean["weather"].isin(selected_weather) &
        clean["item"].isin(selected_items)
    ]

    if filtered.empty:
        st.warning(
            "Please select at least one weather condition and menu item."
        )

    else:
        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Units Sold",
            f"{filtered['units_sold'].sum():,.0f}"
        )

        col2.metric(
            "Total Revenue",
            f"{filtered['revenue'].sum():,.2f}"
        )

        col3.metric(
            "Average Temperature",
            f"{filtered['temperature_c'].mean():.1f} °C"
        )

        st.divider()

        st.subheader("Chart 1: Temperature over time")

        daily_temperature = filtered.groupby(
            "date"
        )["temperature_c"].mean()

        st.line_chart(daily_temperature)

        st.subheader("Chart 2: Average sales by weather")

        weather_sales = filtered.groupby(
            ["weather", "item"]
        )["units_sold"].mean().unstack()

        st.bar_chart(weather_sales, stack=False)

        st.subheader("Chart 3: Temperature and food sales")

        chosen_item = st.selectbox(
            "Choose an item to investigate",
            options=sorted(filtered["item"].unique()),
            index=0
        )

        item_data = filtered[
            filtered["item"] == chosen_item
        ]

        st.scatter_chart(
            item_data,
            x="temperature_c",
            y="units_sold"
        )

        st.subheader("Chart 4: Daily cafeteria sales")

        daily_sales = filtered.groupby(
            "date"
        )["units_sold"].sum()

        st.area_chart(daily_sales)

# 5. THE ANSWER
with findings:
    st.header("Research Findings")

    ice_cream = clean[clean["item"] == "Ice Cream Cup"]

    hot_sales = ice_cream.loc[
        ice_cream["weather"] == "Hot", "units_sold"
    ].mean()

    rainy_sales = ice_cream.loc[
        ice_cream["weather"] == "Rainy", "units_sold"
    ].mean()

    if pd.notna(hot_sales) and pd.notna(rainy_sales):

        col1, col2 = st.columns(2)

        col1.metric(
            "Ice Cream Sales on Hot Days",
            f"{hot_sales:.1f}"
        )

        col2.metric(
            "Ice Cream Sales on Rainy Days",
            f"{rainy_sales:.1f}"
        )

        st.subheader("The answer")

        st.success(
            f"Weather appears to influence what students purchase. "
            f"On hot days, an average of {hot_sales:.1f} ice cream cups are sold, "
            f"compared to {rainy_sales:.1f} on rainy days."
        )

        if rainy_sales > 0:
            difference = (
                (hot_sales - rainy_sales) / rainy_sales
            ) * 100

            st.metric(
                "Change in Ice Cream Sales: Rainy to Hot",
                f"{difference:+.1f}%"
            )

        st.info(
            "The results show a relationship between weather and food choices, "
            "but weather may not be the only factor influencing purchases."
        )

    else:
        st.info(
            "Explore the charts to see how weather relates to cafeteria sales."
        )

# FOOTER
st.divider()

st.markdown("""
<div style="text-align: center; color: #93A9C5; padding: 25px;">
    <p style="letter-spacing: 3px;">
        WEATHER INTELLIGENCE • DATA QUEST 2026
    </p>
    <p style="color: #BFDBFE;">
        Designed by Ali Al-Qallaf
    </p>
    <p style="color: #93C5FD;">
        Mr. Munir's Institution of NAS
    </p>
</div>
""", unsafe_allow_html=True)
