import pandas as pd
import psycopg
import plotly.express as px
import streamlit as st


# 1. Page configuration
st.set_page_config(
    page_title="Aviation Analytics",
    layout="wide"
)

st.title("Aviation Operations Dashboard")
st.caption("Sydney Region | ADS-B Monitoring")


# 2. Read data from PostgreSQL
def query_data(sql):

    with psycopg.connect("dbname=aviation_db") as conn:
        with conn.cursor() as cursor:

            cursor.execute(sql)

            columns = [c.name for c in cursor.description]

            return pd.DataFrame(
                cursor.fetchall(),
                columns=columns
            )


# 3. Live aviation dashboard
@st.fragment(run_every=60)
def live_dashboard():

    df = query_data("""
        SELECT *
        FROM v_air_traffic_trends
        WHERE captured_at >= NOW() - INTERVAL '24 hours'
        ORDER BY captured_at
    """)

    if df.empty:
        st.warning("No recent aircraft observations.")
        return

    df["captured_at"] = pd.to_datetime(
        df["captured_at"], utc=True
    )

    latest = df.iloc[-1]

    st.caption(
        f"Latest capture (UTC): {latest['captured_at']}"
    )

    delay = (
        pd.Timestamp.now(tz="UTC") - latest["captured_at"]
    ).total_seconds()

    if delay > 600:
        st.warning("Data may be outdated.")

    # 4. Business metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Observed Targets",
        int(latest["total_aircraft"])
    )

    col2.metric(
        "Airborne",
        int(latest["airborne_aircraft"])
    )

    col3.metric(
        "Ground",
        int(latest["ground_aircraft"])
    )

    col4.metric(
        "Unknown Status",
        int(latest["unknown_status"])
    )

    # 5. Traffic trend chart
    st.subheader("Air Traffic Trends")

    fig = px.line(
        df,
        x="captured_at",
        y=[
            "total_aircraft",
            "airborne_aircraft",
            "ground_aircraft"
        ],
        markers=True,
        labels={
            "captured_at": "Time (UTC)",
            "value": "Observed Targets",
            "variable": "Status"
        }
    )

    st.plotly_chart(fig)

    # 6. Recent observations
    st.subheader("Recent Capture Statistics")

    st.dataframe(
        df.tail(10).iloc[::-1],
        hide_index=True
    )


live_dashboard()