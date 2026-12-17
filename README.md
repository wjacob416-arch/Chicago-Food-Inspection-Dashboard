
# Chicago Food Inspection Dashboard

A web application for searching Chicago food
establishments and analyzing inspection results
using official City of Chicago public data.

## Technology Stack

- Python
- Flask
- SQLite
- Chart.js
- REST API
- Render

## Features

- Search establishments by name and ZIP code.
- View inspection history within the imported dataset.
- Display inspection results and associated violations.
- Visualize inspection result distributions.
- Prevent duplicate inspections using official IDs.
- Support repeatable data imports.
- Use cached inspection data during application startup.
- Enforce relational database integrity.

## Database Architecture

Three related tables:

- Establishment
- Inspection
- Violation

Foreign key constraints and indexes support
data integrity and efficient queries.

A grouped LEFT JOIN retrieves inspection histories
and associated violations without counting an
inspection multiple times.

## Installation

    pip install -r requirements.txt

## Initialize Database and Import Data

    python database.py
    python fetch_data.py

## Run Application

    python app.py

Open http://127.0.0.1:5000

## Automated Testing

    python test_dashboard.py

The regression tests use an isolated temporary
SQLite database without requiring live API access.

## Validation Results

December 16, 2026:

- 6,681 establishments
- 9,964 unique inspections
- 27,481 violation records
- 36 source records skipped during validation
- 14/14 automated regression checks passed
- No record count increases after repeated
  imports of the same dataset

## Data Limitations

The importer requests the 10,000 most recent
inspection records available from the API.

The application does not represent the complete
historical inspection database.

Records missing required information or valid
positive license numbers are excluded.

Search is supported by establishment name
and ZIP code, not neighborhood.

## Data Source

City of Chicago Food Inspections:
https://data.cityofchicago.org/Health-Human-Services/Food-Inspections/4ijn-s7e5

## Author

Jacob Williams
