"""Read-only aviation portfolio dashboard; no database or API credentials required."""
from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

DATA = Path(__file__).with_name("aviation_dashboard_snapshot.csv")
TZ = "Australia/Sydney"
COLUMNS = ["total_aircraft", "airborne_aircraft", "ground_aircraft", "unknown_status"]
LABELS = dict(zip(COLUMNS, ["Observed targets", "Airborne", "Ground", "Unknown status"]))
COLORS = ["#234D91", "#1B98C6", "#13A38E", "#8594A8"]
GAP_THRESHOLD = 7.5
GITHUB = "https://github.com/fibonacci112358441/Aviation-operations-analysis"
TABLEAU = "https://public.tableau.com/views/FlightTrackingContinuityDashboard/Dashboard1"

@st.cache_data
def load_data(path, version):
    df = pd.read_csv(path)
    missing = set(["captured_at"] + COLUMNS) - set(df.columns)
    if missing:
        raise ValueError("Required columns missing: " + ", ".join(sorted(missing)))
    df["captured_at"] = pd.to_datetime(df["captured_at"], utc=True, format="mixed", errors="coerce")
    for c in COLUMNS:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    # Keep source-quality counts separate from the valid rows used for analysis.
    null_cells = int(df[["captured_at"] + COLUMNS].isna().sum().sum())
    bad = df[["captured_at"] + COLUMNS].isna().any(axis=1)
    bad |= (df[COLUMNS] < 0).any(axis=1) | (df[COLUMNS] % 1 != 0).any(axis=1)
    df = df.loc[~bad].copy()
    duplicate_times = int(df.captured_at.duplicated().sum())
    df = df.sort_values("captured_at", kind="stable").reset_index(drop=True)
    df["local_time"] = df.captured_at.dt.tz_convert(TZ).dt.tz_localize(None)
    return df, {"invalid_rows": int(bad.sum()), "missing_cells": null_cells, "duplicates": duplicate_times}

def select_period(df, choice, dates=None):
    hours = {"Last 24 hours": 24, "Last 12 hours": 12}
    if choice in hours:
        return df[df.captured_at >= df.captured_at.max() - pd.Timedelta(hours=hours[choice])].copy()
    if choice == "Custom dates" and dates and len(dates) == 2:
        start, end = map(pd.Timestamp, dates)
        return df[(df.local_time >= start) & (df.local_time < end + pd.Timedelta(days=1))].copy()
    return df.copy()

def summarize(df):
    intervals = df.captured_at.diff().dt.total_seconds().div(60)
    valid_intervals = intervals.dropna()
    peak = df.loc[df.total_aircraft.idxmax()]
    hour = df.assign(hour=df.local_time.dt.hour).groupby("hour", as_index=False).agg(
        total=("total_aircraft", "mean"), airborne=("airborne_aircraft", "mean"),
        ground=("ground_aircraft", "mean"), unknown=("unknown_status", "mean"),
        snapshots=("total_aircraft", "size"))
    return {"intervals": intervals, "valid_intervals": valid_intervals, "peak": peak, "hourly": hour,
            "span_hours": (df.captured_at.iloc[-1] - df.captured_at.iloc[0]).total_seconds()/3600,
            "mismatches": int((df.total_aircraft != df[COLUMNS[1:]].sum(axis=1)).sum())}

def style(chart):
    return chart.configure_view(stroke=None).configure_axis(
        labelFontSize=11, titleFontSize=12, gridColor="#DFE6EE"
    ).configure_legend(labelFontSize=12, titleFontSize=12)

def fmt(v, decimals=1):
    return "—" if pd.isna(v) else f"{v:.{decimals}f}"

def trend_chart(df, series, peak, intervals):
    chart_df = df.assign(segment=intervals.gt(GAP_THRESHOLD).cumsum()).melt(
        id_vars=["local_time", "segment"], value_vars=series, var_name="series", value_name="count")
    chart_df["series"] = chart_df.series.map(LABELS)
    base = alt.Chart(chart_df).encode(
        x=alt.X("local_time:T", title="Sydney local time"),
        y=alt.Y("count:Q", title="Observed targets", scale=alt.Scale(zero=True)),
        color=alt.Color("series:N", title=None,
                        scale=alt.Scale(domain=list(LABELS.values()), range=COLORS),
                        legend=alt.Legend(orient="bottom")),
        detail="segment:N",
        tooltip=[alt.Tooltip("local_time:T", title="Sydney time", format="%d %b %H:%M"),
                 alt.Tooltip("series:N", title="Metric"), alt.Tooltip("count:Q", title="Count", format=".0f")]
    )
    chart = base.mark_line(strokeWidth=2.2) + base.mark_circle(size=18, opacity=.55)
    if "total_aircraft" in series:
        peak_df = pd.DataFrame({"local_time":[peak.local_time], "count":[peak.total_aircraft],
                                "label":[f"Peak {int(peak.total_aircraft)}"]})
        marker = alt.Chart(peak_df).encode(x="local_time:T", y="count:Q", tooltip=[
            alt.Tooltip("local_time:T", title="Peak (Sydney)", format="%d %b %H:%M"),
            alt.Tooltip("count:Q", title="Targets")])
        chart = chart + marker.mark_circle(size=100, color="#234D91", stroke="white", strokeWidth=1.5)
    return style(chart.properties(height=340))

def hourly_chart(hour):
    long = hour.melt(id_vars=["hour", "snapshots"], value_vars=["airborne","ground","unknown"],
                     var_name="status", value_name="mean")
    long["status"] = long.status.map({"airborne":"Airborne", "ground":"Ground", "unknown":"Unknown status"})
    return style(alt.Chart(long).mark_bar(cornerRadiusTopLeft=2, cornerRadiusTopRight=2).encode(
        x=alt.X("hour:O", title="Sydney hour of day", sort=list(range(24))),
        y=alt.Y("mean:Q", title="Mean observed targets", stack="zero"),
        color=alt.Color("status:N", title=None,
                        scale=alt.Scale(domain=list(LABELS.values())[1:], range=COLORS[1:]),
                        legend=alt.Legend(orient="bottom")),
        tooltip=[alt.Tooltip("hour:O", title="Local hour"), alt.Tooltip("status:N"),
                 alt.Tooltip("mean:Q", title="Mean", format=".1f"),
                 alt.Tooltip("snapshots:Q", title="Number of snapshots")]
    ).properties(height=250))

def main():
    st.set_page_config(page_title="Aviation Operations Intelligence", page_icon="✈️", layout="wide")
    st.markdown("""
    <style>
    .block-container {max-width: 1500px; padding-top: 2rem; padding-bottom: 2.5rem;}
    [data-testid="stMetric"] {border-radius: 12px; padding: 1rem 1.05rem;}
    [data-testid="stMetricValue"] {font-weight: 650; font-size: 2rem;}
    [data-testid="stMetricLabel"] {font-weight: 500;}
    .aviation-hero {background: linear-gradient(115deg,#102947,#1e446b); color: #fff;
        border-radius: 15px; padding: 1.65rem 2rem; margin-bottom: 1.15rem;}
    .aviation-hero h1 {color:#fff; font-size: clamp(1.5rem,3.2vw,2.35rem); margin: .3rem 0 .5rem; padding:0; line-height:1.15;}
    .aviation-hero p {color:#D4E4F4; margin:0; font-size: .94rem;}
    .aviation-hero .eyebrow {color:#9BCDE9; font-size:.76rem; letter-spacing:.14em; font-weight:650;}
    </style>
    <div class="aviation-hero">
      <div class="eyebrow">SYDNEY REGION · AVIATION ANALYTICS</div>
      <h1>Aviation Operations Intelligence</h1>
      <p>ADS-B traffic observations, capture integrity and data engineering workflow</p>
    </div>
    """, unsafe_allow_html=True)
    try:
        df, audit = load_data(str(DATA), DATA.stat().st_mtime_ns)
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        st.error(f"Could not load the snapshot: {exc}")
        st.stop()
    if df.empty:
        st.error("No valid observations in the snapshot.")
        st.stop()

    st.sidebar.header("Explore observations")
    st.sidebar.caption("All dates and chart times are in Sydney local time.")
    choice = st.sidebar.radio("Time range", ["All available", "Last 24 hours", "Last 12 hours", "Custom dates"])
    dates = None
    if choice == "Custom dates":
        lo, hi = df.local_time.min().date(), df.local_time.max().date()
        dates = st.sidebar.date_input("Date range", (lo, hi), min_value=lo, max_value=hi)
        if len(dates) != 2:
            st.info("Select both a start and an end date.")
            st.stop()
    st.sidebar.divider()
    st.sidebar.markdown("**Project resources**")
    st.sidebar.link_button("GitHub repository", GITHUB, use_container_width=True)
    st.sidebar.link_button("Tableau Public dashboard", TABLEAU, use_container_width=True)
    st.sidebar.caption("The Tableau dashboard is a related analysis, not a live view of this CSV.")
    selected = select_period(df, choice, dates)
    if selected.empty:
        st.warning("No observations in this period. Choose another date range.")
        st.stop()
    stats = summarize(selected)
    last = selected.iloc[-1]
    first = selected.iloc[0]
    peak = stats["peak"]
    hourly = stats["hourly"]
    gaps = stats["valid_intervals"]
    busiest = hourly.loc[hourly.total.idxmax()]
    st.info("Historical snapshot • previously collected aggregate ADS-B observations. Not a live feed or official airport traffic count.", icon="ℹ️")
    st.caption(f"Selected period: {first.local_time:%d %b %Y %H:%M} – {last.local_time:%d %b %Y %H:%M} (Sydney) · {stats['span_hours']:.1f} hours · {len(selected):,} captures")
    if audit["invalid_rows"]:
        st.warning(f"{audit['invalid_rows']} invalid source rows were excluded from analysis. See Data quality.")
    for col, field in zip(st.columns(4), COLUMNS):
        col.metric(LABELS[field], f"{int(last[field]):,}", border=True)
    st.caption("At the final observation in the selected period; not cumulative unique aircraft.")
    overview, quality, methodology = st.tabs(["Traffic analysis", "Data quality", "Methodology"])
    with overview:
        a,b,c = st.columns(3)
        a.metric("Captured snapshots", f"{len(selected):,}", border=True)
        b.metric("Mean observed targets", f"{selected.total_aircraft.mean():.1f}", border=True)
        c.metric("Peak observed targets", f"{int(peak.total_aircraft):,}", border=True)
        st.subheader("Observed targets over time")
        series = st.multiselect("Show series", COLUMNS, default=COLUMNS[:3], format_func=LABELS.get)
        if series:
            st.altair_chart(trend_chart(selected, series, peak, stats["intervals"]), use_container_width=True)
        else:
            st.info("Select at least one series.")
        st.caption(f"Peak: {peak.local_time:%d %b %Y %H:%M} Sydney time. Lines break at intervals over 7.5 minutes; no missing observations are imputed.")
        with st.container(border=True):
            st.markdown("**Hourly traffic profile**")
            st.altair_chart(hourly_chart(hourly), use_container_width=True)
            st.caption("Each bar is the mean of available snapshots at that local hour, not a sum of flights. Sample sizes vary.")
        st.subheader("Key observations")
        x,y = st.columns(2)
        with x:
            with st.container(border=True):
                st.markdown("**Highest observed count**")
                st.markdown(f"**{int(peak.total_aircraft)}** targets at {peak.local_time:%H:%M} on {peak.local_time:%d %b}.")
                st.caption("An observed maximum within this dataset, not a measure of airport capacity.")
        with y:
            with st.container(border=True):
                st.markdown("**Highest hourly mean**")
                st.markdown(f"**{busiest.total:.1f}** targets during the {int(busiest.hour):02d}:00 hour (Sydney).")
                st.caption(f"Based on {int(busiest.snapshots)} selected snapshots; not a long-term demand pattern.")
        st.subheader("Recent observations")
        display = selected[["local_time"] + COLUMNS].tail(20).sort_values("local_time", ascending=False)
        st.dataframe(display.rename(columns={"local_time":"Sydney time", **LABELS}), hide_index=True, use_container_width=True)
        st.download_button("Download selected aggregate CSV",
                           selected[["captured_at"] + COLUMNS].to_csv(index=False).encode("utf-8"),
                           "aviation_observations.csv", "text/csv")

    with quality:
        st.subheader("Capture quality & scheduling")
        st.caption("Nominal schedule: 5 minutes. These checks evaluate exported data, not Prefect workflow success.")
        a,b,c,d = st.columns(4)
        a.metric("Observation span", f"{stats['span_hours']:.1f} h", border=True)
        b.metric("Median interval", fmt(gaps.median(), 2) + (" min" if len(gaps) else ""), border=True)
        c.metric("Intervals > 7.5 min", f"{int((gaps>7.5).sum()):,}", border=True)
        d.metric("Longest interval", fmt(gaps.max()) + (" min" if len(gaps) else ""), border=True)
        a,b,c,d = st.columns(4)
        a.metric("Invalid rows (entire CSV)", audit["invalid_rows"], border=True, help="Excluded missing, invalid, negative or non-integer counts/timestamps.")
        b.metric("Duplicate timestamps", int(selected.captured_at.duplicated().sum()), border=True)
        c.metric("Status count mismatches", stats["mismatches"], border=True)
        d.metric("Intervals < 2.5 min", int((gaps<2.5).sum()), border=True)
        if len(gaps):
            gap_df = selected.assign(minutes=stats["intervals"]).dropna(subset=["minutes"])
            base = alt.Chart(gap_df).mark_circle(size=40, opacity=.8).encode(
                x=alt.X("local_time:T", title="Sydney local time"),
                y=alt.Y("minutes:Q", title="Minutes since previous observation"),
                color=alt.condition("datum.minutes > 7.5 || datum.minutes < 2.5", alt.value("#E18A37"), alt.value("#3168A6")),
                tooltip=[alt.Tooltip("local_time:T", title="Sydney time", format="%d %b %H:%M"),
                         alt.Tooltip("minutes:Q", title="Interval (min)", format=".2f")])
            rules = alt.Chart(pd.DataFrame({"minutes":[2.5, 5, 7.5]})).mark_rule(
                color="#8292A7", strokeDash=[5,4]).encode(y="minutes:Q")
            st.altair_chart(style((base+rules).properties(height=280)), use_container_width=True)
        st.caption("Intervals outside 2.5–7.5 minutes are investigation flags, not proof of failed or duplicate jobs.")
        st.markdown("**Interpretation**")
        st.write(f"The selected records contain {stats['mismatches']} status-count mismatches. Across the source CSV, {audit['missing_cells']} required cells are missing or unparseable. Workflow execution logs are required to calculate actual scheduling success and failure rates.")
        st.subheader("Sampling by local hour")
        st.dataframe(hourly[["hour","snapshots"]].rename(columns={"hour":"Sydney hour","snapshots":"Snapshots"}), hide_index=True, use_container_width=True)

    with methodology:
        st.subheader("From collection to presentation")
        with st.container(border=True):
            st.markdown("**Local data pipeline**")
            st.markdown("ADS-B source → Prefect scheduled ETL → PostgreSQL aggregate view → exported CSV")
            st.markdown("**Independent portfolio demonstration**")
            st.markdown("Exported CSV → Streamlit interactive analytics")
        st.markdown("**Data definition**")
        st.write("One row contains aggregated target counts at one capture time. Aircraft may recur across captures. Counts do not represent individual flights, arrivals, departures, or official airport traffic. Source: PostgreSQL view v_air_traffic_trends.")
        st.markdown("**Deployment scope**")
        st.write("The project’s local Docker services perform data collection and storage. This demonstration reads a fixed exported dataset and does not require access to the private database or API credentials.")
        st.markdown("**Limitations**")
        st.write("ADS-B coverage, sampling irregularity and a short observation period limit comparisons. No missing captures are filled. The average is calculated across available observations, not time-weighted. A longer dataset is needed for reliable seasonal or predictive analysis.")
        st.caption("All displayed timestamps use Australia/Sydney. CSV downloads retain UTC capture timestamps.")

    st.divider()
    st.caption("Aviation Operations Intelligence · Portfolio demonstration · Historical observations")
    st.markdown(
        "Data source: [adsb.lol](https://www.adsb.lol/) | "
        "Data license: [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)"
    )
if __name__ == "__main__":
    main()
