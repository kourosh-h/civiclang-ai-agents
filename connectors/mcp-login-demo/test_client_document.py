import json

import pytest

from client_document import (MAX_DOCUMENT, ClientDocumentCache, ClientDocumentRefused, check_client_document,
                             is_client_id_address)

APP = "https://apps.example.org/ai-app/client.json"
BACK = "https://apps.example.org/ai-app/callback"


def serve(doc=None, status=200, raw=None):
    calls = []

    def fetch(address):
        calls.append(address)
        return status, raw if raw is not None else json.dumps(doc).encode()
    fetch.calls = calls
    return fetch


def good_doc(**extra):
    return {"client_id": APP, "client_name": "Example AI", "redirect_uris": [BACK], **extra}


@pytest.mark.parametrize("address", [
    "http://apps.example.org/c.json",            # not https
    "https://apps.example.org",                  # no path
    "https://apps.example.org:8443/c.json",      # a port
    "https://" + "someone" + "@apps.example.org/c.json",  # a user name
    "https://apps.example.org/c.json#x",         # a fragment
    "https://10.0.0.5/c.json",                   # an IP address
    "https://[::1]/c.json",                      # an IPv6 address
    "https://localhost/c.json",
    "https://printer.local/c.json",              # a local name
    "https://intranet/c.json",                   # no dot
    "https://apps.example.org/" + "a" * 400,     # too long
])
def test_unsafe_addresses_are_refused_before_any_fetch(address):
    fetch = serve(good_doc())
    assert not is_client_id_address(address)
    with pytest.raises(ClientDocumentRefused):
        check_client_document(address, fetch)
    assert fetch.calls == []


def test_a_good_document_gives_the_app_and_shows_its_host():
    app = check_client_document(APP, serve(good_doc()))
    assert app.name == "Example AI"
    assert app.return_addresses == (BACK,)
    assert app.shown_as == "apps.example.org"


@pytest.mark.parametrize("doc,status,raw", [
    (good_doc(client_id="https://other.example.org/c.json"), 200, None),  # names a different app
    ({"client_name": "x", "redirect_uris": [BACK]}, 200, None),             # no client id
    (good_doc(redirect_uris=["http://apps.example.org/cb"]), 200, None),    # only an unsafe return address
    (good_doc(redirect_uris="not a list"), 200, None),
    (None, 302, b""),                                                       # a redirect is not followed
    (None, 200, b"<html>not json</html>"),
    (None, 200, b"{" + b" " * MAX_DOCUMENT + b"}"),                         # too large
])
def test_bad_documents_are_refused(doc, status, raw):
    with pytest.raises(ClientDocumentRefused):
        check_client_document(APP, serve(doc, status, raw))


def test_a_network_fault_is_a_refusal_not_a_guess():
    def broken(address):
        raise TimeoutError("slow")
    with pytest.raises(ClientDocumentRefused):
        check_client_document(APP, broken)


def test_the_chosen_name_is_cleaned():
    app = check_client_document(APP, serve(good_doc(client_name="<b>Trust me</b>\n" + "x" * 100)))
    assert "<" not in app.name and "\n" not in app.name and len(app.name) <= 60


def test_return_address_must_be_listed_exactly():
    cache = ClientDocumentCache(serve(good_doc()))
    assert cache.may_return_to(APP, BACK)
    assert not cache.may_return_to(APP, BACK + "/../evil")
    assert not cache.may_return_to(APP, "https://evil.example.net/cb")


def test_a_checked_document_is_kept_for_a_day_then_read_again():
    now = [1000.0]
    fetch = serve(good_doc())
    cache = ClientDocumentCache(fetch, clock=lambda: now[0])
    cache.identity(APP)
    cache.identity(APP)
    assert len(fetch.calls) == 1
    now[0] += 24 * 3600
    cache.identity(APP)
    assert len(fetch.calls) == 2


def test_a_refused_document_is_not_kept():
    fetch = serve(good_doc(client_id="https://other.example.org/c.json"))
    cache = ClientDocumentCache(fetch)
    for _ in range(2):
        with pytest.raises(ClientDocumentRefused):
            cache.identity(APP)
    assert cache.kept == {} and len(fetch.calls) == 2
