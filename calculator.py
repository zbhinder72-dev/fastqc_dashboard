"""
calculator.py
-------------
Takes the parsed list from parser.py and adds three derived
fields to each record: quality_status, error_probability,
and recommendation.

Called by app.py only. Never touches files or Flask.
"""

Q30 = 30
Q20 = 20


def calculate_quality_metrics(records: list[dict]) -> list[dict]:
    """
    Adds quality_status, error_probability, and recommendation
    to every record in the list returned by parser.py.

    Parameters:
        records (list[dict]): Output from parse_per_base_quality()

    Returns:
        list[dict]: Same list with three new keys added per record.
    """
    if not records:
        raise ValueError(
            "No records to calculate. "
            "Make sure parser.py returned data before calling calculator.py."
        )

    enriched = []

    for i, record in enumerate(records):
        if "mean" not in record:
            raise KeyError(
                f"Record at index {i} is missing the 'mean' key. "
                "Make sure you are passing output directly from parser.py."
            )

        mean   = record["mean"]
        status = _get_quality_status(mean)
        prob   = _get_error_probability(mean)
        rec    = _get_recommendation(status, mean)

        enriched_record = {
            **record,
            "quality_status":    status,
            "error_probability": prob,
            "recommendation":    rec,
        }

        enriched.append(enriched_record)

    return enriched


def _get_quality_status(mean: float) -> str:
    """
    Returns pass, warn, or fail based on Phred score.

    Q30 and above  = pass  (error rate 0.1% or less)
    Q20 to Q29     = warn  (error rate 0.1% to 1%)
    Below Q20      = fail  (error rate above 1%)
    """
    if mean >= Q30:
        return "pass"
    elif mean >= Q20:
        return "warn"
    else:
        return "fail"


def _get_error_probability(mean: float) -> float:
    """
    Converts a Phred score to error probability.

    Formula: error_probability = 10 ^ (-Q / 10)

    Q30 = 0.001  (1 in 1000 chance of error)
    Q20 = 0.01   (1 in 100 chance of error)
    Q10 = 0.1    (1 in 10 chance of error)
    """
    probability = 10 ** (-mean / 10)
    return round(probability, 6)


def _get_recommendation(status: str, mean: float) -> str:
    """
    Returns a plain English recommendation for the hover tooltip.
    """
    if status == "pass":
        return (
            f"Quality is excellent (Q{mean:.0f}). "
            "No action needed at this position."
        )
    elif status == "warn":
        return (
            f"Quality is acceptable but below Q30 (Q{mean:.0f}). "
            "Consider quality trimming if downstream analysis is sensitive."
        )
    else:
        return (
            f"Quality is poor (Q{mean:.0f}). "
            "This position should be trimmed. "
            "Use Trimmomatic or fastp before proceeding."
        )


if __name__ == "__main__":
    fake_records = [
        {"position": "1",     "mean": 36.0, "median": 37.0,
         "lower_quartile": 34.0, "upper_quartile": 38.0},
        {"position": "2-3",   "mean": 25.0, "median": 26.0,
         "lower_quartile": 22.0, "upper_quartile": 28.0},
        {"position": "50-54", "mean": 15.0, "median": 14.0,
         "lower_quartile": 12.0, "upper_quartile": 17.0},
    ]

    results = calculate_quality_metrics(fake_records)

    for r in results:
        print(f"Position : {r['position']}")
        print(f"Mean     : {r['mean']}")
        print(f"Status   : {r['quality_status']}")
        print(f"Error %  : {r['error_probability']}")
        print(f"Advice   : {r['recommendation']}")
        print()