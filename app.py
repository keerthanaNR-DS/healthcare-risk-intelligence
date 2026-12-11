import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Heart Risk Intelligence", page_icon="❤️", layout="wide")

st.markdown("""
<style>
.stApp { background: linear-gradient(135deg, #0a1a3f 0%, #1e40af 100%); }
[data-testid="stMetric"] {
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.25);
    border-radius: 16px;
    padding: 16px;
}
</style>
""", unsafe_allow_html=True)

CHART_BG = dict(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
COLORS = {"Heart disease": "#ff4b8b", "No heart disease": "#22d3ee"}


@st.cache_data
def load_data():
    df = pd.read_csv("heart.csv")
    # In this dataset a 0 means "not recorded", so treat it as missing
    df.loc[df["Cholesterol"] == 0, "Cholesterol"] = float("nan")
    df.loc[df["RestingBP"] == 0, "RestingBP"] = float("nan")
    df["Outcome"] = df["HeartDisease"].map({0: "No heart disease", 1: "Heart disease"})
    df["AgeGroup"] = pd.cut(df["Age"], bins=[0, 40, 50, 60, 70, 120],
                            labels=["Under 40", "40-49", "50-59", "60-69", "70+"])
    return df


df = load_data()

st.title("❤️ Heart Risk Intelligence")
st.caption("Healthcare risk patterns for preventive awareness | Data source: Kaggle Heart Failure Prediction Dataset (fedesoriano)")
st.warning("Educational awareness only. This is not a medical diagnosis or a replacement for advice from a doctor.")

# Filters
f1, f2 = st.columns(2)
ages = f1.slider("Age range", int(df["Age"].min()), int(df["Age"].max()),
                 (int(df["Age"].min()), int(df["Age"].max())))
sexes = f2.multiselect("Sex", ["M", "F"], default=["M", "F"])
data = df[df["Age"].between(*ages) & df["Sex"].isin(sexes)]

if len(data) == 0:
    st.warning("No patients match these filters. Adjust the age range or Sex selection.")
    st.stop()

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["🏠 Overview", "📊 Risk Patterns", "🩺 Risk Screening", "🗂️ Data", "ℹ️ About & Limitations"])

# ---------- Overview ----------
with tab1:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Patients", len(data))
    m2.metric("Heart disease rate", f"{data['HeartDisease'].mean() * 100:.1f}%")
    m3.metric("Average age", f"{data['Age'].mean():.1f}")
    m4.metric("Average max heart rate", f"{data['MaxHR'].mean():.0f}")

    st.info(f"💡 In this selection, {data['HeartDisease'].mean() * 100:.0f}% of patients had heart disease.")

    fig = px.histogram(data, x="Age", color="Outcome", barmode="overlay",
                       color_discrete_map=COLORS, title="Age distribution",
                       template="plotly_dark")
    fig.update_layout(**CHART_BG)
    st.plotly_chart(fig, use_container_width=True)

# ---------- Risk Patterns ----------
with tab2:
    factor = st.selectbox("Compare heart disease rate by:",
                          ["AgeGroup", "Sex", "ChestPainType", "ExerciseAngina",
                           "FastingBS", "RestingECG", "ST_Slope"])
    rates = (data.groupby(factor, observed=True)["HeartDisease"].mean() * 100).reset_index()
    rates[factor] = rates[factor].astype(str)
    rates = rates.rename(columns={"HeartDisease": "Heart disease rate (%)"})

    fig1 = px.bar(rates, x=factor, y="Heart disease rate (%)", color=factor,
                  color_discrete_sequence=px.colors.qualitative.Vivid,
                  title=f"Heart disease rate by {factor}", template="plotly_dark")
    fig1.update_layout(**CHART_BG)
    st.plotly_chart(fig1, use_container_width=True)

    measure = st.selectbox("Compare a measurement:",
                           ["Cholesterol", "RestingBP", "MaxHR", "Oldpeak"])
    fig2 = px.box(data, x="Outcome", y=measure, color="Outcome",
                  color_discrete_map=COLORS, title=f"{measure} by outcome",
                  template="plotly_dark")
    fig2.update_layout(**CHART_BG)
    st.plotly_chart(fig2, use_container_width=True)
    st.caption("Cholesterol and blood pressure values recorded as 0 are treated as missing.")

# ---------- Risk Screening ----------
with tab3:
    st.subheader("Awareness screening")
    st.write("Enter some details to see how patients with similar profiles appear in the dataset.")

    c1, c2, c3 = st.columns(3)
    age = c1.number_input("Age", 20, 90, 50)
    sex = c2.selectbox("Sex", ["M", "F"])
    bp = c3.number_input("Resting blood pressure (mm Hg)", 80, 220, 120)
    c4, c5, c6 = st.columns(3)
    chol = c4.number_input("Cholesterol (mg/dl)", 100, 600, 200)
    sugar = c5.selectbox("Fasting blood sugar above 120 mg/dl?", ["No", "Yes"])
    angina = c6.selectbox("Chest pain during exercise?", ["No", "Yes"])

    similar = df[(df["Age"].between(age - 5, age + 5)) & (df["Sex"] == sex)]
    overall = df["HeartDisease"].mean() * 100

    if len(similar) < 20:
        st.warning("Too few similar patients in the dataset to compare reliably.")
    else:
        rate = similar["HeartDisease"].mean() * 100
        s1, s2 = st.columns(2)
        s1.metric(f"Heart disease rate in similar patients ({len(similar)})", f"{rate:.0f}%")
        s2.metric("Rate in the whole dataset", f"{overall:.0f}%")

    flags = []
    if bp >= 130:
        flags.append("Blood pressure is in a higher range. Regular blood pressure checks are worth considering.")
    if chol >= 240:
        flags.append("Cholesterol is in a higher range. A lipid check with a doctor is worth considering.")
    if sugar == "Yes":
        flags.append("Higher fasting blood sugar. Regular sugar monitoring is worth considering.")
    if angina == "Yes":
        flags.append("Chest pain during exercise should be discussed with a doctor.")

    st.markdown("#### Awareness points")
    if flags:
        for f in flags:
            st.write("• " + f)
    else:
        st.success("No higher-range indicators from these inputs. Keep up regular checkups.")

    st.markdown("#### General preventive habits")
    st.write("• Regular physical activity\n\n• A balanced diet low in salt and processed food\n\n"
             "• No smoking\n\n• Regular health checkups")
    st.caption("This compares you with patterns in a small dataset. It does not predict your personal risk.")

# ---------- Data ----------
with tab4:
    st.dataframe(data, use_container_width=True)
    st.download_button("Download filtered data (CSV)", data.to_csv(index=False),
                       "heart_filtered.csv")

# ---------- About ----------
with tab5:
    st.subheader("Data source")
    st.write("Heart Failure Prediction Dataset by fedesoriano on Kaggle "
             "(918 patient records, 11 features, merged from five cardiology datasets).")
    st.subheader("Limitations")
    st.write(
        "• Small dataset (918 records), so patterns may not apply to everyone.\n\n"
        "• Cholesterol and blood pressure values recorded as 0 were treated as missing.\n\n"
        "• The data shows associations, not causes.\n\n"
        "• The screening tab compares you with similar patients and is not a diagnosis.\n\n"
        "• Thresholds shown are general awareness values, not clinical advice."
    )
    st.subheader("Responsible use")
    st.write("Built for educational and preventive health awareness only. "
             "No private patient information is collected or stored.")
