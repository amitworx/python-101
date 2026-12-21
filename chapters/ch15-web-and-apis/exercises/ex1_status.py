"""Exercise 15.1: explain an HTTP status code."""

from http import HTTPStatus

FAMILIES = {
    1: "informational",
    2: "success",
    3: "redirect",
    4: "client error",
    5: "server error",
}
RETRYABLE = {408, 425, 429, 500, 502, 503, 504}


def explain(code: int) -> str:
    if not 100 <= code <= 599:
        raise ValueError(f"not an HTTP status code: {code}")
    try:
        phrase = HTTPStatus(code).phrase
    except ValueError:
        phrase = "Unknown"
    advice = " (worth retrying)" if code in RETRYABLE else ""
    return f"{code} {phrase}: {FAMILIES[code // 100]}{advice}"


if __name__ == "__main__":
    for code in (200, 201, 301, 404, 422, 429, 503):
        print(explain(code))
