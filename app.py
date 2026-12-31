import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from utils.azure_loader import load_data

st.set_page_config(
    page_title="GuardianTwin",
    layout="wide"
)

with open(
    "assets/style.css"
) as f:

    st.markdown(
        f"<style>{f.read()}</style>",
        unsafe_allow_html=True
    )

df = load_data()


st.sidebar.markdown("# 🩺 GuardianTwin")


patients = sorted(
    df["deviceId"].unique()
)

selected_patient = st.sidebar.selectbox(
    "Select Patient",
    patients,
    key="patient_selector"
)

if "last_patient" not in st.session_state:
    st.session_state.last_patient = selected_patient

if selected_patient != st.session_state.last_patient:

    # Reset replay
    st.session_state.window_idx = 0

    # Auto-play
    st.session_state.playing = True

    st.session_state.last_patient = selected_patient

patient_df = df[
    df["deviceId"] == selected_patient
].copy()

patient_df["ts_start"] = pd.to_datetime(
    patient_df["ts_start"],
    unit="ms"
    
)

patient_df = patient_df.sort_values(
    "ts_start"
)

if "window_idx" not in st.session_state:
    st.session_state.window_idx = 0

if "playing" not in st.session_state:
    st.session_state.playing = True


st.sidebar.markdown(
    """
    <div style="
        background:#08101f;
        padding:15px;
        border-radius:15px;
        border:1px solid #1f2937;
        margin-bottom:20px;
    ">

    <p style="
        color:white;
        font-size:15px;
        line-height:2;
    ">
    GuardianTwin is an AI-powered Digital Twin platform
    for continuous patient monitoring, anomaly detection,
    fall risk assessment, stress analysis, and health
    forecasting using physiological sensor data.
    </p>

    </div>
    """,
    unsafe_allow_html=True
)
st.sidebar.markdown(
    """
    <h3 style="
        color:#00ff99;
        margin-bottom:10px;
    ">
    ✨ Features
    </h3>

    <div style="
        color:#00ff99;
        font-size:16px;
        line-height:2;
    ">
    
    ✓ Real-Time Patient Monitoring<br>
    
    ✓ Stress Detection Engine<br>
    
    ✓ Fall Risk Prediction<br>
    
    ✓ Physiological Baseline Tracking<br>
    
    ✓ Sleep Forecasting<br>
    
    ✓ Explainable AI Insights<br>
    
    ✓ Event & Alert Monitoring<br>
    
    ✓ Azure Cloud Integration<br>
    
    
    </div>
    """,
    unsafe_allow_html=True
)
    


# Slider synced with replay

#window = st.sidebar.slider(
#    "Replay Window",
#    0,
#    len(patient_df)-1,
 #   st.session_state.window_idx,
 #   key="window_slider"
#)

# Update current position from slider
window = st.session_state.window_idx 
current = patient_df.iloc[
    st.session_state.window_idx
]



current = patient_df.iloc[
    st.session_state.window_idx
]


tab1, tab2, tab3, tab4 = st.tabs(
    [
        "🩺 Caregiver View",
        "🏃 Activity Distribution & Sleep",
        "🤖 ML Insights",
        "📜 Event Log"
    ]
)

with tab1:
    st.markdown(
    f"""
    # 👤 Patient {selected_patient}
    
    **Timestamp:** {current['ts_start']}
    """
    )
    col1,col2,col3,col4,col5 = st.columns(5)

    col1.metric(
    "❤️ Heart Rate",
    f"{current['HR']:.1f}",
    delta=None
    )

    col2.metric(
    "🏃 Activity",
    current["activity"]
    )

    col3.metric(
    "🧠 Stress",
    current["stress"]
    )

    col4.metric(
    "⚠️ Fall Risk",
    current["fall_risk"]
    )

    col5.metric(
    "🚨 Event",
    current["event"]
    )

    severity_colors = {

        "Normal":"#00ff66",

        "Minor":"#00bfff",

        "Moderate":"#ff9900",

        "Urgent":"#ff3333",

        "Critical":"#ff0000"
    }

    st.markdown(
        f"""
        <div style="
            background:{severity_colors[current['severity']]};
            padding:35px;
            border-radius:20px;
            text-align:center;
            color:white;
            font-size:42px;
            font-weight:bold;
        ">
            {current['severity']}
            <br>
            <span style="font-size:18px;">
            Confidence: {current['severity_confidence']:.1f}%
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
    '<div style="height:20px;"></div>',
    unsafe_allow_html=True
    )

    st.markdown("## 🚨 Alert Panel")

    if current["event"] != "Normal":

        alert_text = current["anomaly_reason"]

    else:

        alert_text = "Patient stable. No active alerts."

    st.markdown(
        f"""
        <div class="alert-card">
            <h3>{current['event']}</h3>
            <p>{alert_text}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    

    st.markdown(
    '<div style="height:20px;"></div>',
    unsafe_allow_html=True
    )


    history = patient_df.iloc[
        max(0, window-50):window+1
    ].copy()
    history["window_id"] = range(len(history))

    baseline_rmssd = patient_df["rmssd"].mean()

    current_rmssd = current["rmssd"]

    if current_rmssd > baseline_rmssd * 1.1:

        baseline_status = "Above Baseline"

        baseline_text = (
        "Current HRV is higher than the patient's "
        "typical historical pattern."
        )

    elif current_rmssd < baseline_rmssd * 0.9:

        baseline_status = "Below Baseline"

        baseline_text = (
        "Current HRV is lower than the patient's "
        "typical historical pattern."
        )

    else:

        baseline_status = "Near Baseline"

        baseline_text = (
        "Current HRV is consistent with the patient's "
        "historical pattern."
        )

    st.markdown("## 📈 Baseline Comparison")

    st.markdown(
    f"""
    <div class="alert-card">
        <h2>{baseline_status}</h2>
        <p>{baseline_text}</p>
    </div>
    """,
    unsafe_allow_html=True
    )

    st.markdown(
    '<div style="height:30px;"></div>',
    unsafe_allow_html=True
    )

    


    history = patient_df.iloc[
    max(0, window-50):window+1
    ].copy()

    history["window_id"] = range(
    len(history)
    )

    fall_fig = go.Figure()

    fall_fig.add_trace(
    go.Scatter(
        x=history["window_id"],
        y=history["fall_probability"],
        mode="lines"
    )
    )

    fall_fig.update_layout(
    title={
        "text": "⚠️ Fall Probability Trend",
        "font": {
            "size": 24,
            "color": "white"
        }
    },
    paper_bgcolor="#0B1120",
    plot_bgcolor="#0B1120",
    font=dict(color="white"),
    height=300
    )

    st.plotly_chart(
    fall_fig,
    use_container_width=True
    )

    hr_fig = go.Figure()

    hr_fig.add_trace(
        go.Scatter(
        x=history["window_id"],
        y=history["HR"],
        mode="lines",
        line=dict(width=3)
    )
    )

    hr_fig.update_layout(
    title="Heart Rate Trend",
    paper_bgcolor="#0B1120",
    plot_bgcolor="#0B1120",

    font=dict(
        color="white",
        size=12
    ),

    xaxis=dict(
        title="Window",
        showgrid=True,
        gridcolor="rgba(255,255,255,0.05)"
    ),

    yaxis=dict(
        title="HR",
        showgrid=True,
        gridcolor="rgba(255,255,255,0.05)"
    ),

    height=350,

    margin=dict(
        l=20,
        r=20,
        t=40,
        b=20
    )
    )

    st.plotly_chart(
    hr_fig,
    use_container_width=True,
    key=f"hr_{window}"
    )
with tab2:

    col1, col2 = st.columns([2,1])

    activity_window = patient_df.iloc[
    max(0, st.session_state.window_idx-50):
    st.session_state.window_idx+1
]

    activity_counts = (
    activity_window["activity"]
    .value_counts()
    )

    activity_weights = {
    "Sedentary": 1,
    "Light": 2,
    "Moderate": 3,
    "Vigorous": 4
    }

    mobility_score = sum(
    activity_counts.get(a, 0) * w
    for a, w in activity_weights.items()
    )

    mobility_score = (
    mobility_score
    / len(activity_window)
    ) * 2.5

    col2.markdown(
    """
    <h2 style="
        color:white;
        font-size:28px;
        margin-bottom:15px;
    ">
    🏃 Mobility Score
    </h2>
    """,
    unsafe_allow_html=True
    )

    col2.markdown(
    f"""
    <div style="
    background:#08101f;
    padding:30px;
    border-radius:20px;
    text-align:center;
    border:1px solid #1f2937;
    box-shadow:0 0 20px rgba(0,255,153,0.15);
    ">

    <p style="
        color:#9CA3AF;
        font-size:18px;
        margin-bottom:10px;
    ">
        Activity-based mobility estimate
    </p>

    <h1 style="
        color:#00ff99;
        font-size:70px;
        margin:0;
    ">
        {mobility_score:.1f}/10
    </h1>

    </div>
    """,
    unsafe_allow_html=True
    )

    fig = go.Figure(
    data=[
        go.Pie(
            labels=activity_counts.index,
            values=activity_counts.values,
            hole=0.55,          # donut chart
            textinfo="percent",
            textfont=dict(
                color="white",
                size=14
            )
        )
    ]
    )

    fig.update_layout(
    title="",
    paper_bgcolor="#08101f",
    plot_bgcolor="#08101f",
    font=dict(
        color="white",
        size=12
    ),
    legend=dict(
        x=0.75,
        y=0.9,
        font=dict(color="white",
                  size=18)
    )
    )
        
    
    fig.update_traces(
    marker=dict(
        colors=[
            "#00ff99",
            "#00d4ff",
            "#ffb000",
            "#ff4d6d"
        ]
    )
    
)

    col1.markdown(
    """
    <h2 style="
        color:white;
        font-size:28px;
        margin-bottom:15px;
    ">
    🏃 Activity Distribution
    </h2>
    """,
    unsafe_allow_html=True
    )

    col1.plotly_chart(
    fig,
    use_container_width=True
    )
    st.markdown(
    '<div style="height:40px;"></div>',
    unsafe_allow_html=True
    )

    

    


    

    sleep_score = 50

# Activity

    if current["activity"] == "Vigorous":
        sleep_score += 15

    elif current["activity"] == "Moderate":
        sleep_score += 10

    elif current["activity"] == "Light":
        sleep_score += 5

# Stress

    if current["stress"] == "Low":
        sleep_score += 15

    elif current["stress"] == "Moderate":
        sleep_score += 5

    else:
        sleep_score -= 15

# HRV

    if current["rmssd"] > patient_df["rmssd"].mean():
        sleep_score += 10

# Clamp

    sleep_score = max(
    0,
    min(100, sleep_score)
    )


    if sleep_score >= 80:

        sleep_quality = "Excellent"

    elif sleep_score >= 65:

        sleep_quality = "Good"

    elif sleep_score >= 50:

        sleep_quality = "Fair"

    else:

        sleep_quality = "Poor"

    predicted_sleep_hours = round(
    5 + (sleep_score / 100) * 4,
    1
    )


    st.markdown(
    f"""
    <div class="alert-card">
    <h2>🌙 Sleep Forecast</h2>

    <h1 style="
        color:#00ff99;
        margin-bottom:10px;
    ">
        {sleep_quality}
    </h1>

    <p>
        Predicted Sleep Duration:
        <b>{predicted_sleep_hours} hrs</b>
    </p>

    <p>
        Sleep Score:
        <b>{sleep_score}/100</b>
    </p>

    </div>
    """,
    unsafe_allow_html=True
    )

    st.markdown(
    '<div style="height:40px;"></div>',
    unsafe_allow_html=True
    )


    latest_rmssd = current["rmssd"]

    sleep_score = predicted_sleep_hours

    stress_level = current["stress"]

    if (
    latest_rmssd > baseline_rmssd
    and stress_level == "Low"
    and sleep_score >= 7
    ):
        readiness = "🟢 Ready for Activity"

    elif (
    latest_rmssd > baseline_rmssd * 0.8
    and sleep_score >= 6
    ):
        readiness = "🟡 Monitor Closely"

    else:
        readiness = "🔴 Needs Recovery"

    st.markdown(
    f"""
    <div class="alert-card">

    <h2>⚡Recovery Readiness</h2>

    <h3 style="
    color:#00ff99;
    margin-top:15px;
    ">
    {readiness}
    </h3>

    <p>
    Based on:
    <br>
    • RMSSD: {current['rmssd']:.1f}
    <br>
    • Stress Level: {current['stress']}
    <br>
    • Predicted Sleep: {predicted_sleep_hours:.1f} hrs
    </p>

    </div>
    """,
    unsafe_allow_html=True
    )

    

with tab3:
    c1, c2 = st.columns(2)

    c1.metric(
    "🧠 Stress Model",
    f"{current['stress_confidence']:.1f}%"
    )

    c2.metric(
    "🚨 Severity Model",
    f"{current['severity_confidence']:.1f}%"
    )

    reasons = []

    if current["stress"] == "High":
        reasons.append("🧠 Elevated Stress Level")

    if current["rmssd"] < baseline_rmssd:
        reasons.append("🫀 HRV Below Baseline")

    if current["activity"] == "Sedentary":
        reasons.append("🏃 Reduced Physical Activity")

    if current["fall_probability"] > 50:
        reasons.append("⚠️ Elevated Fall Probability")

    explanation = "<br>".join(reasons)

    st.markdown(
    f"""
    <div class="alert-card">

    <h2>🤖 Twin Explanation</h2>

    <p>
    {explanation}
    </p>

    <br>

    <b>Conclusion:</b><br>

    {current['event']}

    </div>
    """,
    unsafe_allow_html=True
    )

    

    st.markdown(
    '<div style="height:40px;"></div>',
    unsafe_allow_html=True
    )

    stress_map = {
    "Low": 20,
    "Moderate": 60,
    "High": 90
    }

    stress_probability = stress_map.get(
    current["stress"],
    20
    )

    severity_map = {
    "Normal": 10,
    "Minor": 30,
    "Moderate": 60,
    "Urgent": 85,
    "Critical": 100
    }

    severity_probability = severity_map.get(
    current["severity"],
    10
    )

    risk_score = (
    current["fall_probability"] * 0.4
    +
    severity_probability * 0.35
    +
    stress_probability * 0.25
)

    risk_score = round(
    min(100, risk_score),
    1
    )

    risk_score = min(
    100,
    round(risk_score, 1)
    )

    st.markdown(
    f"""
    <div class="alert-card">

    <h2>🔥 Overall Risk Score</h2>

    <h1 style="color:#ffb000;">
    {risk_score}/100
    </h1>

    <p>
    ⚠️ Fall Probability: {current['fall_probability']:.1f}%<br>
    🚨 Severity Risk: {severity_probability}%<br>
    🧠 Stress Risk: {stress_probability}%
    </p>

    </div>
    """,
    unsafe_allow_html=True
    )

    recent_events = patient_df[
    patient_df["event"] != "Normal"
    ].tail(10)

    st.markdown(
    '<div style="height:40px;"></div>',
    unsafe_allow_html=True
    )

    recommendations = []
    if current["stress"] == "High":

        recommendations.append(
            "🧘 Encourage relaxation exercises or breathing techniques."
        )
    if current["activity"] == "Sedentary":

        recommendations.append(
        "🚶 Consider light movement or short walks to improve circulation."
        )
    if current["fall_probability"] > 60:

        recommendations.append(
        "⚠️ Increased supervision recommended due to elevated fall risk."
    )
    
    if sleep_score < 60:

        recommendations.append(
        "🌙 Promote a consistent sleep routine and reduce evening stimulation."
    )
    if baseline_status == "Below Baseline":

        recommendations.append(
        "📈 Monitor physiological recovery as current HRV is below baseline."
    )
    if "Needs Recovery" in readiness:

        recommendations.append(
        "💤 Additional rest may be beneficial before strenuous activity."
    )
    
    recommendation_text = "<br><br>".join(recommendations)

    st.markdown(
    f"""
    <div class="alert-card">

    <h2>💡 Personalized Recommendations</h2>

    <p>
    {recommendation_text}
    </p>

    </div>
    """,
    unsafe_allow_html=True
    )
    st.markdown(
    '<div style="height:40px;"></div>',
    unsafe_allow_html=True
    )
    

    rmssd_fig = go.Figure()

    rmssd_fig.add_trace(
        go.Scatter(
        x=history["window_id"],
        y=history["rmssd"],
        mode="lines",
        name="RMSSD"
    )
    )

    

    rmssd_fig.update_layout(
    title="RMSSD Trend",
    paper_bgcolor="#0B1120",
    plot_bgcolor="#0B1120",

    font=dict(
        color="white",
        size=12
    ),

    xaxis=dict(
        title="Window",
        showgrid=True,
        gridcolor="rgba(255,255,255,0.05)"
    ),

    yaxis=dict(
        title="HR",
        showgrid=True,
        gridcolor="rgba(255,255,255,0.05)"
    ),

    height=350,

    margin=dict(
        l=20,
        r=20,
        t=40,
        b=20
    )
    )

    st.plotly_chart(
    rmssd_fig,
    use_container_width=True,
    key=f"rmssd_{window}"
    )

    sdnn_fig = go.Figure()

    sdnn_fig.add_trace(
        go.Scatter(
        x=history["window_id"],
        y=history["sdnn"],
        mode="lines",
        name="SDNN"
    )
    )

    
    sdnn_fig.update_layout(
    title="SDNN Trend",
    paper_bgcolor="#0B1120",
    plot_bgcolor="#0B1120",

    font=dict(
        color="white",
        size=12
    ),

    xaxis=dict(
        title="Window",
        showgrid=True,
        gridcolor="rgba(255,255,255,0.05)"
    ),

    yaxis=dict(
        title="HR",
        showgrid=True,
        gridcolor="rgba(255,255,255,0.05)"
    ),

    height=350,

    margin=dict(
        l=20,
        r=20,
        t=40,
        b=20
    )
    )

    st.plotly_chart(
    sdnn_fig,
    use_container_width=True,
    key=f"sdnn_{window}"
    )


    


with tab4:
    st.markdown("## 📜 Event Log")
    events = patient_df.iloc[
    :st.session_state.window_idx+1
    ]

    events = events[
    events["event"] != "Normal"
    ]
    st.dataframe(
    events[
        [
            "ts_start",
            "event",
            "severity"
        ]
    ].style.set_properties(
        **{
            "background-color": "#08101f",
            "color": "white"
        }
    ),
    use_container_width=True,
    hide_index=True
    )   




import time

if st.session_state.playing:
    
    time.sleep(0.5)

    if (
        st.session_state.window_idx
        < len(patient_df)-1
    ):

        st.session_state.window_idx += 1
    else:
        st.session_state.window_idx =0
    st.rerun()




