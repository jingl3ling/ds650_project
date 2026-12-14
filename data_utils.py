import base64
import binascii
import csv
from io import StringIO

import pandas as pd

MAX_CSV_BYTES = 2_000_000
NUMERIC_COLUMNS = (
    "Hours_Studied", "Attendance", "Sleep_Hours", "Previous_Scores",
    "Exam_Score",
)
CATEGORICAL_COLUMNS = ("Motivation_Level", "School_Type", "Family_Income", "Parental_Involvement")
REQUIRED_COLUMNS = NUMERIC_COLUMNS + CATEGORICAL_COLUMNS
INVOLVEMENT_LEVELS = ("Low", "Medium", "High")


def parse_uploaded_csv(contents, filename):
    if not filename or not filename.lower().endswith(".csv"):
        raise ValueError("Select a CSV file.")

    header, _, payload = contents.partition(",")
    if not header.startswith("data:") or not header.endswith(";base64"):
        raise ValueError("The upload could not be read.")
    if len(payload) > 4 * ((MAX_CSV_BYTES + 2) // 3):
        raise ValueError("The CSV must be 2 MB or smaller.")

    try:
        raw = base64.b64decode(payload, validate=True)
        if len(raw) > MAX_CSV_BYTES:
            raise ValueError("The CSV must be 2 MB or smaller.")
        rows = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
        columns = next(rows, [])
        if not columns or len(set(columns)) != len(columns) or "" in columns:
            raise ValueError("The CSV needs unique, nonempty column names.")
        missing = [column for column in REQUIRED_COLUMNS if column not in columns]
        if missing:
            raise ValueError(f"Missing required columns: {', '.join(missing)}.")

        records = []
        for row in rows:
            if not row:
                continue
            if len(row) != len(columns):
                raise ValueError(f"CSV line {rows.line_num} has an unexpected number of fields.")
            records.append([value if value.strip() else None for value in row])
    except (binascii.Error, UnicodeError, csv.Error) as error:
        raise ValueError("Upload a valid UTF-8, comma-separated CSV.") from error

    if not records:
        raise ValueError("The CSV contains no student records.")

    data = pd.DataFrame(records, columns=columns)
    for column in NUMERIC_COLUMNS:
        values = pd.to_numeric(data[column], errors="coerce")
        invalid = data[column].notna() & values.isna()
        if invalid.any() or values.isin([float("inf"), float("-inf")]).any():
            raise ValueError(f"{column} must contain numbers or blanks.")
        data[column] = values

    return data
