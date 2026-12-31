"""Table definitions. Safe to run at every start-up."""
SCHEMA = (
    """CREATE TABLE IF NOT EXISTS customers (
        customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
        token_number TEXT NOT NULL,
        queue_date TEXT NOT NULL,
        queue_order INTEGER NOT NULL UNIQUE,
        customer_name TEXT NOT NULL CHECK (length(trim(customer_name)) > 0),
        contact_number TEXT,
        service_category TEXT NOT NULL CHECK (service_category IN
            ('General Service', 'Account Services', 'Information Desk',
             'Technical Support', 'Other')),
        priority_type TEXT NOT NULL
            CHECK (priority_type IN ('Normal', 'Emergency')),
        registration_timestamp TEXT NOT NULL,
        service_start_timestamp TEXT,
        service_completion_timestamp TEXT,
        waiting_time REAL CHECK (waiting_time >= 0),
        service_duration REAL CHECK (service_duration >= 0),
        status TEXT NOT NULL DEFAULT 'WAITING' CHECK (status IN
            ('WAITING', 'SERVING', 'COMPLETED', 'NO_SHOW', 'EXPIRED')),
        skip_hold INTEGER NOT NULL DEFAULT 0 CHECK (skip_hold IN (0, 1)),
        skip_count INTEGER NOT NULL DEFAULT 0 CHECK (skip_count >= 0),
        UNIQUE (queue_date, token_number)
    )""",
    """CREATE TABLE IF NOT EXISTS queue_history (
        history_id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL
            REFERENCES customers (customer_id) ON DELETE CASCADE,
        action TEXT NOT NULL,
        action_timestamp TEXT NOT NULL,
        previous_status TEXT,
        new_status TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS daily_token_counter (
        counter_id INTEGER PRIMARY KEY AUTOINCREMENT,
        queue_date TEXT NOT NULL UNIQUE,
        last_token_number INTEGER NOT NULL CHECK (last_token_number >= 0)
    )""",
    """CREATE TABLE IF NOT EXISTS settings (
        setting_id INTEGER PRIMARY KEY AUTOINCREMENT,
        setting_name TEXT NOT NULL UNIQUE,
        setting_value TEXT NOT NULL
    )""",
    # Only one row in the whole table may have status SERVING.
    """CREATE UNIQUE INDEX IF NOT EXISTS one_serving
        ON customers (status) WHERE status = 'SERVING'""",
    """CREATE INDEX IF NOT EXISTS customers_by_day
        ON customers (queue_date, status)""",
    """CREATE INDEX IF NOT EXISTS history_by_customer
        ON queue_history (customer_id)""",
    """INSERT OR IGNORE INTO settings (setting_name, setting_value)
        VALUES ('organization_name', 'QueueWise'), ('max_skips', '3')""",
)


def initialize_database(database):
    with database.transaction() as connection:
        for statement in SCHEMA:
            connection.execute(statement)
