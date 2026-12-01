import streamlit as st
from pipeline import analyze, build
st.set_page_config(page_title="QuantIQ",layout="wide")
st.title("QuantIQ")
st.caption("Buy-and-hold portfolios · 1,008 synthetic daily asset returns · USD")
data = build()
portfolio = st.selectbox("Portfolio",data.portfolio.unique())
days = sorted(data.day.unique())
start,end = st.select_slider("Analysis window",days,value=(days[0],days[-1]))
if start == end:
    st.info("Select at least two dates to measure returns.")
    st.stop()
rows = data[(data.portfolio==portfolio)&data.day.between(start,end)]
nav,metrics = analyze(rows)
for col,(label,value) in zip(st.columns(4),metrics.items()):
    col.metric(label,"—" if value!=value else f"{value:.2%}")
st.subheader("Portfolio value (USD)")
st.line_chart(nav)
st.subheader("Closing positions")
st.dataframe(rows[rows.day==end],hide_index=True)
st.download_button("Download selected positions",rows.to_csv(index=False),"positions.csv")
