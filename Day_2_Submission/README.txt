Bluestock MF Day 2 submission

Contents: 10 cleaned CSVs under data/processed/, SQLite database, schema.sql, queries.sql, data_dictionary.md, validation_report.txt.

Important: 02_nav_history.csv includes the six supplied *_live_nav.csv files and has been expanded to a daily calendar per AMFI code with forward-filled NAV values for non-trading days. Therefore its cleaned row count is expected to exceed the original 02_nav_history.csv count. The other cleaned row counts may differ where invalid rows or duplicates were removed. See validation_report.txt.

To inspect the SQLite database, open bluestock_mf.db with DB Browser for SQLite or use Python sqlite3. Execute queries.sql against this database.
