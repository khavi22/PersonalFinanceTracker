PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    kind TEXT NOT NULL CHECK (kind IN ('income', 'expense')),
    UNIQUE (name, kind)
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    amount REAL NOT NULL CHECK (amount > 0),
    kind TEXT NOT NULL CHECK (kind IN ('income', 'expense')),
    category_id INTEGER NOT NULL,
    description TEXT,
    FOREIGN KEY (category_id) REFERENCES categories (id)
);

CREATE INDEX IF NOT EXISTS idx_transactions_date ON transactions (date);
CREATE INDEX IF NOT EXISTS idx_transactions_kind ON transactions (kind);

INSERT OR IGNORE INTO categories (name, kind) VALUES
    ('Salary', 'income'),
    ('Bursary', 'income'),
    ('Allowance', 'income'),
    ('Side Hustle', 'income'),
    ('Other Income', 'income'),
    ('Food', 'expense'),
    ('Transport', 'expense'),
    ('Rent', 'expense'),
    ('Data and Airtime', 'expense'),
    ('Books and Study', 'expense'),
    ('Entertainment', 'expense'),
    ('Health', 'expense'),
    ('Clothing', 'expense'),
    ('Other Expense', 'expense');
