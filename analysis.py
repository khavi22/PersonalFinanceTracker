import pandas as pd


def add_month_column(df):
    df = df.copy()
    df["month"] = df["date"].dt.to_period("M").astype(str)
    return df


def available_months(df):
    if df.empty:
        return []
    return sorted(add_month_column(df)["month"].unique(), reverse=True)


def monthly_totals(df):
    if df.empty:
        return pd.DataFrame(columns=["month", "income", "expense", "net"])
    df = add_month_column(df)
    table = (
        df.pivot_table(
            index="month", columns="kind", values="amount", aggfunc="sum", fill_value=0
        )
        .reindex(columns=["income", "expense"], fill_value=0)
        .sort_index()
    )
    table["net"] = table["income"] - table["expense"]
    return table.reset_index()


def month_summary(df, month):
    empty = {"income": 0.0, "expense": 0.0, "net": 0.0, "savings_rate": 0.0}
    if df.empty:
        return empty
    df = add_month_column(df)
    chosen = df[df["month"] == month]
    income = float(chosen.loc[chosen["kind"] == "income", "amount"].sum())
    expense = float(chosen.loc[chosen["kind"] == "expense", "amount"].sum())
    net = income - expense
    rate = (net / income * 100) if income > 0 else 0.0
    return {"income": income, "expense": expense, "net": net, "savings_rate": rate}


def spending_by_category(df, month):
    if df.empty:
        return pd.DataFrame(columns=["category", "amount"])
    df = add_month_column(df)
    chosen = df[(df["month"] == month) & (df["kind"] == "expense")]
    return (
        chosen.groupby("category", as_index=False)["amount"]
        .sum()
        .sort_values("amount", ascending=False)
        .reset_index(drop=True)
    )


def daily_spending(df, month):
    if df.empty:
        return pd.DataFrame(columns=["date", "amount"])
    df = add_month_column(df)
    chosen = df[(df["month"] == month) & (df["kind"] == "expense")]
    return chosen.groupby("date", as_index=False)["amount"].sum().sort_values("date")
