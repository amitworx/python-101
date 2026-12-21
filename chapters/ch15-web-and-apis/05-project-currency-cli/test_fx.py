import json
from datetime import date
from decimal import Decimal

import httpx
import pytest
from fx import Quote, RateCache, demo_transport, main

TODAY = date(2027, 1, 15)


def counting(transport):
    calls = []

    def handler(request):
        calls.append(request.url.path)
        return transport.handle_request(request)

    return httpx.MockTransport(handler), calls


def test_convert_several(tmp_path, capsys):
    assert (
        main(
            ["2500", "inr", "eur", "usd"], demo_transport(), tmp_path / "c.json", TODAY
        )
        == 0
    )
    out = capsys.readouterr().out.splitlines()
    assert out == [
        "2,500.00 INR = 27.65 EUR   @ 0.01106",
        "2,500.00 INR = 30.08 USD   @ 0.01203",
    ]


def test_cache_avoids_second_call(tmp_path, capsys):
    transport, calls = counting(demo_transport())
    cache = tmp_path / "c.json"
    main(["1", "USD", "INR"], transport, cache, TODAY)
    main(["5", "USD", "INR"], transport, cache, TODAY)
    assert calls == ["/v2/rate/USD/INR"]
    assert json.loads(cache.read_text())["2027-01-15"]["USD/INR"]["rate"] == "83.12"
    assert capsys.readouterr().out.splitlines()[-1] == "5.00 USD = 415.60 INR   @ 83.12"


def test_offline_falls_back_to_old_rate(tmp_path, capsys):
    cache = tmp_path / "c.json"
    main(["1", "USD", "INR"], demo_transport(), cache, date(2027, 1, 10))

    def offline(request):
        raise httpx.ConnectError("no network", request=request)

    assert main(["10", "USD", "INR"], httpx.MockTransport(offline), cache, TODAY) == 0
    assert "831.20 INR" in capsys.readouterr().out
    # (the saved quote's own date is from the API response: 2027-01-15 in the fake)


def test_offline_without_cache(tmp_path, capsys):
    def offline(request):
        raise httpx.ConnectError("no network", request=request)

    assert (
        main(
            ["1", "USD", "INR"],
            httpx.MockTransport(offline),
            tmp_path / "c.json",
            TODAY,
        )
        == 1
    )
    assert "no saved rate" in capsys.readouterr().err


def test_unknown_currency(tmp_path, capsys):
    assert main(["1", "USD", "ABC"], demo_transport(), tmp_path / "c.json", TODAY) == 1
    assert capsys.readouterr().err == "fx: invalid currency: ABC\n"


def test_same_currency_needs_no_call(tmp_path):
    transport, calls = counting(demo_transport())
    assert main(["3", "EUR", "eur"], transport, tmp_path / "c.json", TODAY) == 0
    assert calls == []


def test_quote_and_cache_trimming(tmp_path):
    assert Quote("A", "B", Decimal("0.333"), "d").convert(Decimal(10)) == Decimal(
        "3.33"
    )
    path = tmp_path / "c.json"
    for day in range(1, 11):
        RateCache(path, date(2027, 1, day)).put(Quote("A", "B", Decimal(day), "x"))
    assert len(json.loads(path.read_text())) == 7


def test_bad_amount():
    with pytest.raises(SystemExit):
        main(["lots", "USD", "INR"])


def test_amount_with_commas(tmp_path, capsys):
    assert (
        main(["1,000", "USD", "INR"], demo_transport(), tmp_path / "c.json", TODAY) == 0
    )
    assert "83,120.00 INR" in capsys.readouterr().out


def test_bad_amount_message(capsys):
    with pytest.raises(SystemExit):
        main(["-5", "USD", "INR"])
    assert "amount must be a positive number" in capsys.readouterr().err
