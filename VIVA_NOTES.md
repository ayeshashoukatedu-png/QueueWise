# Viva preparation

**Why SQLite?** It is built into Python, needs no server and works offline.

**Why a heap?** It returns the smallest key first. Building it from the
database each time keeps memory and records consistent.

**How is FIFO kept among emergencies?** queue_order increases with every
registration, so it breaks ties inside a priority.

**What is a transaction?** A group of changes saved together or not at all.

**How do you prevent SQL injection?** Values are passed through ? placeholders.
Column names are checked against a fixed list.

**How can two customers never be served together?** The service checks first,
and a partial unique index enforces it in the database.

**Where are Pandas and NumPy used?** Pandas groups records and writes CSV.
NumPy calculates average, minimum and maximum times.

**What is starvation?** Normal customers may wait forever if emergencies keep
arriving. Ageing would fix it.

## Five-minute demo

1. Register two Normal customers and one Emergency.
2. Call Next: the emergency is served first.
3. Recall, then Skip, then Call Next.
4. Complete, open Reports and export CSV.
5. Close and reopen the app to show the records remain.
