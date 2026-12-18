import html
import sqlite3
from datetime import date
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

import analysis
import database

st.set_page_config(page_title="Personal Finance Tracker", layout="wide")
database.init_db()

PALETTE = [
    "#3B82F6", "#14B8A6", "#F59E0B", "#8B5CF6", "#EF4444", "#64748B", "#22C55E",
    "#EC4899", "#0EA5E9", "#F97316", "#6366F1", "#84CC16", "#06B6D4", "#A8A29E",
]
INCOME_COLOR = "#2EAD7B"
EXPENSE_COLOR = "#E5645F"
NET_COLOR = "#F5B942"
ACCENT = "#3B82F6"

STYLES_PATH = Path(__file__).with_name("styles.css")


def load_css():
    return f"<style>{STYLES_PATH.read_text(encoding='utf-8')}</style>"


def money(value):
    return f"R {value:,.2f}"


def card(label, value, accent, sub):
    return (
        f'<div class="card" style="--accent:{accent}">'
        f'<div class="card-label">{label}</div>'
        f'<div class="card-value">{value}</div>'
        f'<div class="card-sub">{sub}</div></div>'
    )


def section(title):
    st.markdown(f'<div class="section-title">{title}</div>', unsafe_allow_html=True)


def category_scale(data):
    categories = list(data["category"])
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(categories))]
    return alt.Scale(domain=categories, range=colors)


def finish(chart):
    return (
        chart.configure(background="rgba(0,0,0,0)")
        .configure_view(strokeWidth=0)
        .configure_axis(
            labelColor="#94A3B8",
            titleColor="#94A3B8",
            gridColor="rgba(148,163,184,0.12)",
            domainColor="rgba(148,163,184,0.25)",
            tickColor="rgba(148,163,184,0.25)",
        )
        .configure_legend(labelColor="#CBD5E1", titleColor="#CBD5E1", orient="bottom")
    )


def donut_chart(data):
    total = float(data["amount"].sum())
    arcs = (
        alt.Chart(data)
        .mark_arc(innerRadius=90, outerRadius=145, cornerRadius=3, padAngle=0.015)
        .encode(
            theta=alt.Theta("amount:Q", stack=True),
            color=alt.Color("category:N", scale=category_scale(data), legend=alt.Legend(title=None)),
            tooltip=[
                alt.Tooltip("category:N", title="Category"),
                alt.Tooltip("amount:Q", title="Amount (R)", format=",.2f"),
            ],
        )
    )
    center = (
        alt.Chart(pd.DataFrame({"label": [money(total)]}))
        .mark_text(size=22, fontWeight="bold", color="#F8FAFC")
        .encode(text="label:N")
    )
    return finish(alt.layer(arcs, center).properties(height=360))


def category_bar_chart(data):
    bars = (
        alt.Chart(data)
        .mark_bar(cornerRadiusEnd=4, size=22)
        .encode(
            x=alt.X("amount:Q", title="Amount (R)"),
            y=alt.Y("category:N", sort="-x", title=None),
            color=alt.Color("category:N", scale=category_scale(data), legend=None),
            tooltip=[
                alt.Tooltip("category:N", title="Category"),
                alt.Tooltip("amount:Q", title="Amount (R)", format=",.2f"),
            ],
        )
    )
    labels = (
        alt.Chart(data)
        .mark_text(align="left", dx=8, color="#E2E8F0", fontWeight="bold")
        .encode(
            x="amount:Q",
            y=alt.Y("category:N", sort="-x"),
            text=alt.Text("amount:Q", format=",.0f"),
        )
    )
    return finish(alt.layer(bars, labels).properties(height=max(220, 44 * len(data))))


def daily_chart(data):
    gradient = alt.Gradient(
        gradient="linear",
        stops=[
            alt.GradientStop(color="rgba(59,130,246,0.02)", offset=0),
            alt.GradientStop(color="rgba(59,130,246,0.40)", offset=1),
        ],
        x1=1, x2=1, y1=1, y2=0,
    )
    chart = (
        alt.Chart(data)
        .mark_area(
            line={"color": ACCENT, "strokeWidth": 2.5},
            point={"color": ACCENT, "size": 55, "filled": True},
            color=gradient,
            interpolate="monotone",
        )
        .encode(
            x=alt.X("date:T", title=None, axis=alt.Axis(format="%d %b")),
            y=alt.Y("amount:Q", title="Spent (R)"),
            tooltip=[
                alt.Tooltip("date:T", title="Date", format="%d %b %Y"),
                alt.Tooltip("amount:Q", title="Spent (R)", format=",.2f"),
            ],
        )
        .properties(height=300)
    )
    return finish(chart)


def monthly_chart(totals):
    long = totals.melt(
        id_vars="month", value_vars=["income", "expense"], var_name="type", value_name="amount"
    )
    bars = (
        alt.Chart(long)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X("month:N", title=None, axis=alt.Axis(labelAngle=0)),
            xOffset="type:N",
            y=alt.Y("amount:Q", title="Amount (R)"),
            color=alt.Color(
                "type:N",
                scale=alt.Scale(domain=["income", "expense"], range=[INCOME_COLOR, EXPENSE_COLOR]),
                legend=alt.Legend(title=None),
            ),
            tooltip=[
                alt.Tooltip("month:N", title="Month"),
                alt.Tooltip("type:N", title="Type"),
                alt.Tooltip("amount:Q", title="Amount (R)", format=",.2f"),
            ],
        )
    )
    line = (
        alt.Chart(totals)
        .mark_line(color=NET_COLOR, strokeWidth=2.5, point=alt.OverlayMarkDef(size=70, filled=True, color=NET_COLOR))
        .encode(
            x="month:N",
            y="net:Q",
            tooltip=[
                alt.Tooltip("month:N", title="Month"),
                alt.Tooltip("net:Q", title="Net (R)", format=",.2f"),
            ],
        )
    )
    return finish(alt.layer(bars, line).properties(height=340))


def breakdown_html(data):
    total = float(data["amount"].sum())
    rows = ""
    for i, (category, amount) in enumerate(zip(data["category"], data["amount"])):
        percent = amount / total * 100
        color = PALETTE[i % len(PALETTE)]
        rows += (
            '<div class="bk-row"><div class="bk-top">'
            f'<span class="dot" style="background:{color}"></span>'
            f'<span class="bk-name">{html.escape(category)}</span>'
            f'<span class="bk-amt">{money(amount)}</span>'
            f'<span class="bk-pct">{percent:.0f}%</span></div>'
            f'<div class="bar"><div class="fill" style="width:{percent:.1f}%;'
            f'background:{color}"></div></div></div>'
        )
    return rows


def transactions_html(df):
    rows = ""
    for _, r in df.iterrows():
        isIncome = r["kind"] == "income"
        css = "pos" if isIncome else "neg"
        sign = "+" if isIncome else "−"
        rows += (
            f"<tr><td>{int(r['id'])}</td>"
            f"<td>{r['date'].strftime('%d %b %Y')}</td>"
            f"<td><span class='pill {css}'>{r['kind'].title()}</span></td>"
            f"<td>{html.escape(str(r['category']))}</td>"
            f"<td>{html.escape(str(r['description'] or ''))}</td>"
            f"<td class='amt {css}'>{sign} {money(r['amount'])}</td></tr>"
        )
    return (
        "<div class='table-wrap'><table class='tx'><thead><tr>"
        "<th>ID</th><th>Date</th><th>Type</th><th>Category</th><th>Description</th>"
        "<th class='r'>Amount</th></tr></thead><tbody>" + rows + "</tbody></table></div>"
    )


def months_html(totals):
    rows = ""
    for _, r in totals.sort_values("month", ascending=False).iterrows():
        css = "pos" if r["net"] >= 0 else "neg"
        rows += (
            f"<tr><td>{r['month']}</td>"
            f"<td class='amt pos'>{money(r['income'])}</td>"
            f"<td class='amt neg'>{money(r['expense'])}</td>"
            f"<td class='amt {css}'>{money(r['net'])}</td></tr>"
        )
    return (
        "<div class='table-wrap'><table class='tx'><thead><tr><th>Month</th>"
        "<th class='r'>Income</th><th class='r'>Expenses</th><th class='r'>Net</th>"
        "</tr></thead><tbody>" + rows + "</tbody></table></div>"
    )


st.markdown(load_css(), unsafe_allow_html=True)
st.markdown(
    '<div class="page-header"><div class="page-title">Personal Finance Tracker</div>'
    '<div class="page-sub">Track income and spending, and review your monthly position.</div></div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### New transaction")
    kind = st.radio("Type", ["expense", "income"], horizontal=True)
    categories = database.get_categories(kind)
    names = {c["name"]: c["id"] for c in categories}
    with st.form("add_transaction", clear_on_submit=True):
        txDate = st.date_input("Date", value=date.today())
        amount = st.number_input("Amount (R)", min_value=0.0, step=10.0, format="%.2f")
        categoryName = st.selectbox("Category", list(names.keys()))
        description = st.text_input("Description")
        submitted = st.form_submit_button("Save transaction", width="stretch")
    if submitted:
        if amount <= 0:
            st.error("Amount must be more than zero.")
        else:
            database.add_transaction(txDate, amount, kind, names[categoryName], description)
            st.success("Transaction saved.")

    st.markdown("### New category")
    with st.form("add_category", clear_on_submit=True):
        newName = st.text_input("Category name")
        newKind = st.selectbox("Category type", ["expense", "income"])
        categorySubmitted = st.form_submit_button("Add category", width="stretch")
    if categorySubmitted:
        try:
            database.add_category(newName, newKind)
            st.success("Category added.")
            st.rerun()
        except ValueError as error:
            st.error(str(error))
        except sqlite3.IntegrityError:
            st.error("That category already exists.")

df = database.get_transactions()
months = analysis.available_months(df)

tabOverview, tabCharts, tabTransactions = st.tabs(["Overview", "Charts", "Transactions"])

with tabOverview:
    if not months:
        st.info("No transactions yet. Add your first one from the sidebar.")
    else:
        month = st.selectbox("Month", months, key="overview_month")
        summary = analysis.month_summary(df, month)
        netPositive = summary["net"] >= 0
        c1, c2, c3, c4 = st.columns(4)
        c1.markdown(card("Income", money(summary["income"]), INCOME_COLOR, "Money in"), unsafe_allow_html=True)
        c2.markdown(card("Expenses", money(summary["expense"]), EXPENSE_COLOR, "Money out"), unsafe_allow_html=True)
        c3.markdown(
            card(
                "Net",
                money(summary["net"]),
                ACCENT if netPositive else NET_COLOR,
                "Left over" if netPositive else "Overspent",
            ),
            unsafe_allow_html=True,
        )
        c4.markdown(
            card("Savings rate", f"{summary['savings_rate']:.1f}%", "#8B5CF6", "Of income saved"),
            unsafe_allow_html=True,
        )

        byCategory = analysis.spending_by_category(df, month)
        if byCategory.empty:
            st.markdown('<div class="insight">No expenses recorded in this month.</div>', unsafe_allow_html=True)
        else:
            top = byCategory.iloc[0]
            share = top["amount"] / byCategory["amount"].sum() * 100
            st.markdown(
                f'<div class="insight">Your largest expense this month is <b>{html.escape(top["category"])}</b> '
                f'at <b>{money(top["amount"])}</b>, which is <b>{share:.0f}%</b> of total expenses.</div>',
                unsafe_allow_html=True,
            )
            section("Spending breakdown")
            st.markdown(breakdown_html(byCategory), unsafe_allow_html=True)

        section("All months")
        st.markdown(months_html(analysis.monthly_totals(df)), unsafe_allow_html=True)

with tabCharts:
    if not months:
        st.info("Add some transactions to see your charts.")
    else:
        month = st.selectbox("Month", months, key="chart_month")
        byCategory = analysis.spending_by_category(df, month)
        if byCategory.empty:
            st.info("No expenses in this month.")
        else:
            left, right = st.columns(2)
            with left:
                section("Share of spending")
                st.altair_chart(donut_chart(byCategory), theme=None, width="stretch")
            with right:
                section("Spending per category")
                st.altair_chart(category_bar_chart(byCategory), theme=None, width="stretch")

            section("Daily spending")
            st.altair_chart(daily_chart(analysis.daily_spending(df, month)), theme=None, width="stretch")

        section("Income vs expenses by month")
        st.altair_chart(monthly_chart(analysis.monthly_totals(df)), theme=None, width="stretch")
        st.markdown('<div class="legend-note">The line shows net for each month.</div>', unsafe_allow_html=True)

with tabTransactions:
    if df.empty:
        st.info("No transactions yet.")
    else:
        kindFilter = st.multiselect("Filter by type", ["income", "expense"], default=["income", "expense"])
        view = df[df["kind"].isin(kindFilter)]
        st.markdown(transactions_html(view), unsafe_allow_html=True)

        section("Delete a transaction")
        colId, colBtn = st.columns([1, 3])
        deleteId = colId.number_input("Transaction ID", min_value=1, step=1)
        colBtn.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        if colBtn.button("Delete"):
            database.delete_transaction(int(deleteId))
            st.rerun()