import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="Digit Intelligence Dashboard",
    layout="wide"
)

# ===============================
# LOAD DATA
# ===============================
@st.cache_data
def load_data():
    df = pd.read_csv("lottery_4digit_split_with_time.csv", dtype=str)
    df["first_2"] = df["first_2"].str.zfill(2)
    df["last_2"] = df["last_2"].str.zfill(2)
    df["draw_time"] = df["draw_time"].astype(str)
    return df

df = load_data()

# ===============================
# SIDEBAR FILTERS
# ===============================
st.sidebar.title("Filters")

first2_list = sorted(df["first_2"].unique())
selected_first2 = st.sidebar.selectbox(
    "Select First-2 Digits",
    first2_list
)

draw_time_list = ["All"] + sorted(df["draw_time"].dropna().unique())
selected_time = st.sidebar.selectbox(
    "Select Draw Time",
    draw_time_list
)

# ===============================
# APPLY FILTERS
# ===============================
filtered = df[df["first_2"] == selected_first2]

if selected_time != "All":
    filtered = filtered[filtered["draw_time"] == selected_time]

# ===============================
# ===============================
# INTELLIGENCE CALCULATIONS
# ===============================
ALL_LAST2 = {f"{i:02d}" for i in range(100)}

observed = filtered["last_2"].tolist()
observed_set = set(observed)

# 1️⃣ Missing last-2 digits
missing_last2 = sorted(ALL_LAST2 - observed_set)

# 2️⃣ Repeating last-2 digits
repeat_df = (
    filtered["last_2"]
    .value_counts()
    .reset_index()
    .rename(columns={"index": "last_2", "last_2": "repeat_count"})
)

# 🔥 FIX: convert count to int
repeat_df["repeat_count"] = repeat_df["repeat_count"].astype(int)

repeating_last2 = repeat_df[repeat_df["repeat_count"] > 1]

# ===============================
# DASHBOARD UI
# ===============================
st.title("🎯 Digit Intelligence Dashboard")

subtitle = f"First-2: {selected_first2}"
if selected_time != "All":
    subtitle += f" | Draw Time: {selected_time}"

st.subheader(subtitle)

col1, col2 = st.columns(2)

# -------------------------------
# MISSING LAST-2
# -------------------------------
with col1:
    st.markdown("## ❌ Missing Last-2 Digits")
    st.markdown(f"**Count:** {len(missing_last2)}")

    if missing_last2:
        st.dataframe(
            pd.DataFrame({"Missing Last-2": missing_last2}),
            height=420,
            width="stretch"
        )
    else:
        st.success("No missing last-2 digits")

# -------------------------------
# REPEATING LAST-2
# -------------------------------
with col2:
    st.markdown("## 🔁 Repeating Last-2 Digits")
    st.markdown(f"**Count:** {len(repeating_last2)}")

    if not repeating_last2.empty:
        st.dataframe(
            repeating_last2.sort_values("repeat_count", ascending=False),
            height=420,
            width="stretch"
        )
    else:
        st.warning("No repeating last-2 digits")

# ===============================
# FOOTER INSIGHT
# ===============================
st.markdown("---")
st.markdown(
    """
### 🧠 How to read this intelligence

- **❌ Missing** → unexplored combinations for this *exact time slot*
- **🔁 Repeating** → sticky / biased last-2 digits for this *exact time slot*

**High-interest candidates often are:**
> Repeating in one draw time but missing in another
"""
)
