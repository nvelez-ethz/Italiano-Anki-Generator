from anki_sync.csv_logic import add_card, is_duplicate, parse_csv, serialize_csv


def test_parse_csv_empty():
    assert parse_csv("") == []


def test_parse_csv_basic():
    content = '"Hallo","Ciao"\n"Wie geht es dir?","Come stai?"\n'
    assert parse_csv(content) == [("Hallo", "Ciao"), ("Wie geht es dir?", "Come stai?")]


def test_serialize_csv_roundtrip():
    rows = [("Hallo", "Ciao"), ("Danke", "Grazie")]
    content = serialize_csv(rows)
    assert parse_csv(content) == rows


def test_is_duplicate_case_insensitive():
    rows = [("Hallo", "Ciao")]
    assert is_duplicate(rows, "hallo")
    assert is_duplicate(rows, "  Hallo  ")
    assert not is_duplicate(rows, "Tschuess")


def test_add_card_appends_new():
    content = '"Hallo","Ciao"\n'
    new_content, was_added = add_card(content, "Danke", "Grazie")
    assert was_added is True
    assert parse_csv(new_content) == [("Hallo", "Ciao"), ("Danke", "Grazie")]


def test_add_card_skips_duplicate():
    content = '"Hallo","Ciao"\n'
    new_content, was_added = add_card(content, "hallo", "Ciao ciao")
    assert was_added is False
    assert new_content == content


def test_add_card_handles_quotes_and_commas():
    content = ""
    new_content, was_added = add_card(content, 'Er sagt: "Ciao, amico"', "Lui dice: \"ciao, amico\"")
    assert was_added is True
    rows = parse_csv(new_content)
    assert rows == [('Er sagt: "Ciao, amico"', 'Lui dice: "ciao, amico"')]
