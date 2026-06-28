"""Pure CSV logic for the Anki deck, kept free of any Drive/network code so it's trivial to unit test."""
import csv
import io


def parse_csv(content: str) -> list[tuple[str, str]]:
    if not content.strip():
        return []
    reader = csv.reader(io.StringIO(content))
    return [(row[0], row[1]) for row in reader if row]


def serialize_csv(rows: list[tuple[str, str]]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, quoting=csv.QUOTE_ALL, lineterminator="\n")
    writer.writerows(rows)
    return buf.getvalue()


def is_duplicate(rows: list[tuple[str, str]], german: str) -> bool:
    target = german.strip().casefold()
    return any(row[0].strip().casefold() == target for row in rows)


def add_card(content: str, german: str, italian: str) -> tuple[str, bool]:
    """Returns (new_content, was_added). If the German sentence already exists, content is unchanged."""
    rows = parse_csv(content)
    if is_duplicate(rows, german):
        return content, False
    rows.append((german, italian))
    return serialize_csv(rows), True
