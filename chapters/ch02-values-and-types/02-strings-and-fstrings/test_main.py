from main import initials, receipt_line
from template_strings import safe_html


def test_receipt_line_is_aligned():
    assert receipt_line("Pen", 10, 12) == "Pen          10 x    12.00 =     120.00"


def test_receipt_line_uses_thousands_separator():
    assert receipt_line("Laptop", 1, 54999).endswith("54,999.00")


def test_initials():
    assert initials("ada lovelace") == "A.L."
    assert initials("  guido  van rossum ") == "G.V.R."


def test_safe_html_escapes_values_only():
    name = "<b>Amit</b>"
    assert safe_html(t"<p>{name}</p>") == "<p>&lt;b&gt;Amit&lt;/b&gt;</p>"
