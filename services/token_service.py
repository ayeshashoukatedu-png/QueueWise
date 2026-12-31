"""Daily token numbers: QW-001, QW-002, ..."""


def next_token(connection, queue_date):
    connection.execute(
        "INSERT OR IGNORE INTO daily_token_counter"
        " (queue_date, last_token_number) VALUES (?, 0)", (queue_date,))
    connection.execute(
        "UPDATE daily_token_counter SET last_token_number ="
        " last_token_number + 1 WHERE queue_date = ?", (queue_date,))
    number = connection.execute(
        "SELECT last_token_number FROM daily_token_counter"
        " WHERE queue_date = ?", (queue_date,)).fetchone()[0]
    return f"QW-{number:03d}"
