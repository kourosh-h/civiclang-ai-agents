"""Checks for an AI app that names itself by a web address: a teaching version.

Some AI apps do not register with a connector first. Their client id is an https
address, and the document at that address lists the app's name and the addresses
it may send a person back to after sign-in. The connector fetches that document
before it shows the consent page. Fetching an address chosen by a stranger is a
risk, so the address and the document are both checked before anything is used:

    is_client_id_address(text)              -> bool, checked before any fetch
    check_client_document(address, fetch)   -> AppIdentity, or ClientDocumentRefused
    ClientDocumentCache                     -> keeps a checked document for a while

The fetch is passed in, so the tests need no network. A real fetch must follow no
redirects, stop after a few seconds and stop reading at the size limit. All
numbers here are invented demo numbers.
"""

from __future__ import annotations

import ipaddress
import json
import time
from dataclasses import dataclass, field
from typing import Callable
from urllib.parse import urlsplit

MAX_ADDRESS = 400            # characters in the client id address
MAX_DOCUMENT = 16_384        # bytes read from the document
MAX_RETURN_ADDRESSES = 10
KEEP_SECONDS = 24 * 3600     # how long a checked document is kept
LOCAL_ENDINGS = (".local", ".internal", ".lan", ".home", ".test", ".invalid", ".localhost")

# fetch(address) -> (status, body bytes). It must not follow redirects.
Fetch = Callable[[str], tuple[int, bytes]]


class ClientDocumentRefused(Exception):
    """The app could not be trusted. The person sees a plain message and nothing is saved."""


@dataclass(frozen=True)
class AppIdentity:
    client_id: str
    name: str
    return_addresses: tuple[str, ...]

    @property
    def shown_as(self) -> str:
        """What the consent page shows: the host that vouches for the app, not the name it chose."""
        return urlsplit(self.client_id).hostname or ""


def _host_is_public_name(host: str) -> bool:
    if not host or "." not in host or host.endswith(LOCAL_ENDINGS) or host == "localhost":
        return False
    try:
        ipaddress.ip_address(host.strip("[]"))
        return False  # a raw IP address could point inside the network
    except ValueError:
        return True


def is_client_id_address(text: str) -> bool:
    """True only for an https address with a path, a public host name and nothing hidden in it."""
    if not isinstance(text, str) or len(text) > MAX_ADDRESS:
        return False
    try:
        u = urlsplit(text)
        port = u.port
    except ValueError:
        return False
    if u.scheme != "https" or port or u.username or u.password or u.fragment:
        return False
    if len(u.path) < 2:
        return False
    return _host_is_public_name((u.hostname or "").lower())


def _good_return_address(text: object) -> bool:
    if not isinstance(text, str) or len(text) > MAX_ADDRESS:
        return False
    u = urlsplit(text)
    return u.scheme == "https" and not u.fragment and not u.username and _host_is_public_name((u.hostname or "").lower())


def _clean_name(text: object) -> str:
    kept = "".join(ch for ch in str(text or "") if ch.isalnum() or ch in " ._-")[:60].strip()
    return kept or "AI app"


def check_client_document(address: str, fetch: Fetch) -> AppIdentity:
    if not is_client_id_address(address):
        raise ClientDocumentRefused("This app's address is not allowed.")
    try:
        status, body = fetch(address)
    except Exception as e:  # a time-out or a network fault: refuse, never guess
        raise ClientDocumentRefused("The app's details could not be read.") from e
    if status != 200:
        raise ClientDocumentRefused("The app's details could not be read.")  # a redirect counts as a refusal
    if len(body) > MAX_DOCUMENT:
        raise ClientDocumentRefused("The app's details are too large.")
    try:
        doc = json.loads(body)
    except ValueError as e:
        raise ClientDocumentRefused("The app's details are not readable.") from e
    if not isinstance(doc, dict) or doc.get("client_id") != address:
        raise ClientDocumentRefused("The app's details name a different app.")
    raw = doc.get("redirect_uris")
    if not isinstance(raw, list):
        raise ClientDocumentRefused("The app lists no return address.")
    good = tuple(a for a in raw if _good_return_address(a))[:MAX_RETURN_ADDRESSES]
    if not good:
        raise ClientDocumentRefused("The app lists no safe return address.")
    return AppIdentity(address, _clean_name(doc.get("client_name")), good)


@dataclass
class ClientDocumentCache:
    """Keeps a checked document for KEEP_SECONDS, so the app's server is not asked on every sign-in."""
    fetch: Fetch
    clock: Callable[[], float] = time.time
    kept: dict[str, tuple[float, AppIdentity]] = field(default_factory=dict)

    def identity(self, address: str) -> AppIdentity:
        hit = self.kept.get(address)
        if hit and self.clock() - hit[0] < KEEP_SECONDS:
            return hit[1]
        app = check_client_document(address, self.fetch)  # a refusal keeps nothing, so a bad document is not stored
        self.kept[address] = (self.clock(), app)
        return app

    def may_return_to(self, address: str, return_address: str) -> bool:
        """The return address must be one the document lists, exactly."""
        return return_address in self.identity(address).return_addresses
