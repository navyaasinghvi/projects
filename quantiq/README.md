# QuantIQ
Compare balanced and growth allocations over a selectable date window. Each portfolio holds fixed quantities of four fictional securities. The pipeline joins daily closes to positions in SQLite. pandas produces portfolio NAV and risk metrics.

    pip install -r requirements.txt
    streamlit run dashboard.py
    python pipeline.py

Run from this directory. The last command regenerates reports/positions.csv, reports/risk.csv and reports/asset_returns.csv for batch reporting. Each run reproduces the same synthetic business-day series. It omits fees, dividends, cash flows and exchange holidays.

## Power BI Desktop
Import reports/positions.csv as Positions. Assign day the Date type and value the Decimal number type. Import reports/risk.csv for full-period risk cards, with portfolio as the filter. For interactive date-window performance, add the measures in measures.dax individually. Build a line chart with day on the axis and Portfolio NAV as the value. Add a portfolio slicer with single selection and a date slicer. Use Closing NAV and Window return on cards. The Python dashboard measures daily sample volatility annualized with 252 periods, peak-to-trough drawdown, and the nonnegative loss at the fifth percentile of daily returns.

Run `python -m http.server 8070` from this folder and open http://localhost:8070/returns.html for the JavaScript asset-return chart. Four assets each contribute 252 daily returns between 253 closes.
