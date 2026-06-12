"""
parser.py
---------
Reads fastqc_data.txt and extracts the Per Base Sequence Quality
section into a list of dictionaries.
Called by app.py only.
"""

SECTION_HEADER = ">>Per base sequence quality"
SECTION_END    = ">>END_MODULE"
EXPECTED_COLS  = ["Base", "Mean", "Median", "Lower Quartile", "Upper Quartile"]


def parse_per_base_quality(filepath: str) -> list[dict]:
    lines         = _read_file(filepath)
    section_lines = _extract_section(lines)
    _validate_header(section_lines)
    data          = _parse_rows(section_lines[1:])
    if not data:
        raise ValueError("No valid data rows found in the file.")
    return data


def _read_file(filepath: str) -> list[str]:
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f.readlines()]
    except FileNotFoundError:
        raise FileNotFoundError(f"File not found: '{filepath}'.")
    except UnicodeDecodeError:
        raise ValueError(f"Could not read '{filepath}' as a text file.")
    lines = [line for line in lines if line]
    if not lines:
        raise ValueError(f"The file at '{filepath}' is empty.")
    return lines


def _extract_section(lines: list[str]) -> list[str]:
    inside  = False
    section = []
    for line in lines:
        if line.startswith(SECTION_HEADER):
            inside = True
            continue
        if inside:
            if line.startswith(SECTION_END):
                break
            section.append(line)
    if not inside:
        raise ValueError(f"Section '{SECTION_HEADER}' was not found in the file.")
    if not section:
        raise ValueError(f"Section '{SECTION_HEADER}' was found but is empty.")
    return section


def _validate_header(section_lines: list[str]) -> None:
    if not section_lines:
        raise ValueError("Cannot validate header — section is empty.")
    header = section_lines[0].lstrip("#")
    cols   = [c.strip() for c in header.split("\t")]
    for expected in EXPECTED_COLS:
        if expected not in cols:
            raise ValueError(
                f"Expected column '{expected}' not found. "
                f"Columns found: {cols}."
            )


def _parse_rows(data_lines: list[str]) -> list[dict]:
    results = []
    skipped = 0
    for i, line in enumerate(data_lines, start=2):
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) < 5:
            print(f"[parser] Skipping row {i}: expected 5+ columns, got {len(parts)}.")
            skipped += 1
            continue
        position = parts[0].strip()
        try:
            mean   = float(parts[1].strip())
            median = float(parts[2].strip())
            q1     = float(parts[3].strip())
            q3     = float(parts[4].strip())
        except ValueError:
            print(f"[parser] Skipping row {i}: could not convert values to float.")
            skipped += 1
            continue
        if not _is_valid_position(position):
            print(f"[parser] Skipping row {i}: invalid position '{position}'.")
            skipped += 1
            continue
        results.append({
            "position":       position,
            "mean":           mean,
            "median":         median,
            "lower_quartile": q1,
            "upper_quartile": q3,
        })
    if skipped > 0:
        print(f"[parser] {skipped} row(s) skipped.")
    return results


def _is_valid_position(value: str) -> bool:
    if not value:
        return False
    if "-" in value:
        parts = value.split("-")
        if len(parts) != 2:
            return False
        return parts[0].isdigit() and parts[1].isdigit()
    return value.isdigit()