# Personal Finance Tracker

A web app for recording income and expenses, sorting them into categories, and seeing where your money goes each month.

**Live demo:** [Open the app](https://personalfinancetracker-yfjka3qrthbtbcmxwc9vaw.streamlit.app/)

> The demo uses a shared sample database. Please do not enter real financial details. Data can reset when the server restarts.

## Features

- Record income and expenses with a date, amount, category and description
- Use 14 default categories, or add your own
- See monthly income, expenses, net balance and savings rate
- See a spending breakdown by category with percentages
- View interactive charts: spending share, spending per category, daily spending, and income against expenses by month
- Browse, filter and delete transactions

## Tech stack

| Area | Tool |
|---|---|
| Language | Python |
| Database | SQLite, created from a SQL schema file |
| Data analysis | pandas |
| Charts | Altair |
| Interface | Streamlit with custom CSS |
| Hosting | Streamlit Community Cloud |

## Project structure

```
PersonalFinanceTracker
├── app.py             Streamlit interface and charts
├── database.py        Database connection, inserts, deletes and queries
├── analysis.py        pandas functions for monthly totals and breakdowns
├── schema.sql         Table definitions and default categories
├── styles.css         Page styling
└── requirements.txt   Python packages
```

## How it works

1. `schema.sql` creates the tables and adds the default categories the first time the app starts.
2. `database.py` saves each transaction to SQLite and reads them back into a pandas DataFrame.
3. `analysis.py` groups the data by month and category to produce totals, savings rate and breakdowns.
4. `app.py` shows the results as cards, tables and charts.

### Database design

| Table | Columns |
|---|---|
| `categories` | `id`, `name`, `kind` (income or expense) |
| `transactions` | `id`, `date`, `amount`, `kind`, `category_id`, `description` |

Each transaction links to a category through a foreign key. Amounts must be greater than zero, and the type must be income or expense. These rules are enforced in the database with `CHECK` constraints.

## Run it on your computer

You need Python 3.10 or newer.

```
git clone https://github.com/khavi22/PersonalFinanceTracker.git
cd PersonalFinanceTracker
python -m venv .venv
```

Activate the environment.

On Windows (PowerShell):

```
.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```
source .venv/bin/activate
```

Install the packages and start the app:

```
pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`. A `finance.db` file is created in the project folder on the first run.

## Limitations

- There is no login, so everyone who opens the app sees the same data.
- On the hosted demo, the database file can reset when the server restarts.

## Ideas for future work

- User accounts, so each person has private data
- Monthly budgets with warnings when spending goes over
- CSV export and import
- Editing existing transactions
- A permanent hosted database
