"""Daily buy-and-hold portfolios with synthetic business-day closes."""
import math
import sqlite3
from pathlib import Path
import pandas as pd

def build():
    dates = pd.bdate_range("2025-01-02", periods=253)
    with sqlite3.connect(":memory:") as db:
        db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE asset(symbol TEXT PRIMARY KEY, sector TEXT NOT NULL);
        CREATE TABLE holding(portfolio TEXT, symbol TEXT REFERENCES asset, units INTEGER CHECK(units>0), PRIMARY KEY(portfolio,symbol));
        CREATE TABLE price(day TEXT, symbol TEXT REFERENCES asset, close REAL CHECK(close>0), PRIMARY KEY(day,symbol));
        """)
        for j,(symbol,sector) in enumerate([("LUM","Technology"),("ELM","Industrials"),("COV","Consumer"),("BAY","Utilities")]):
            db.execute("INSERT INTO asset VALUES (?,?)",(symbol,sector))
            for name,units in [("Balanced",[80,80,80,80]),("Growth",[140,50,25,20])]:
                db.execute("INSERT INTO holding VALUES (?,?,?)",(name,symbol,units[j]))
            prices = [(d.date().isoformat(),symbol,round(70+12*j+i*(.09-.02*j)+6*math.sin(i/(9+2*j)+j),2)) for i,d in enumerate(dates)]
            db.executemany("INSERT INTO price VALUES (?,?,?)",prices)
        return pd.read_sql_query("""SELECT day,portfolio,symbol,sector,units,close,units*close AS value
        FROM holding JOIN price USING(symbol) JOIN asset USING(symbol) ORDER BY day,portfolio,symbol""", db)

def analyze(data):
    nav = data.groupby("day").value.sum().sort_index()
    returns = nav.pct_change().dropna()
    drawdown = nav / nav.cummax() - 1
    return nav, {"Total return":nav.iloc[-1]/nav.iloc[0]-1, "Annualized volatility":returns.std()*252**.5,
                 "Maximum drawdown":drawdown.min(), "Historical 95% daily VaR":max(0.,-returns.quantile(.05))}

def asset_returns(data):
    prices = data[["day", "symbol", "close"]].drop_duplicates().sort_values(["symbol", "day"])
    prices["daily_return"] = prices.groupby("symbol").close.pct_change()
    return prices.dropna(subset=["daily_return"]).reset_index(drop=True)

def export():
    out = Path("reports")
    out.mkdir(exist_ok=True)
    data = build()
    asset_returns(data).to_csv(out/"asset_returns.csv",index=False)
    data.to_csv(out/"positions.csv",index=False)
    metrics = {name:analyze(rows)[1] for name,rows in data.groupby("portfolio")}
    pd.DataFrame.from_dict(metrics,orient="index").rename_axis("portfolio").to_csv(out/"risk.csv")

if __name__ == "__main__":
    export()
