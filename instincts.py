import re
import secrets
import uuid
from urllib.parse import urlparse

import httpx

PRESSURE = re.compile(
    r"urgent|immediately|final notice|suspended|expires?\b|within \d+ minutes|"
    r"in \d+ minutes|today|do not (?:tell|close)|director|act now", re.I)

BAD = (r"(?:suspicious|scams?|phishing|fraud\w*|fake|illegitimate|red flags?|"
       r"untrustworthy|unusual|risky|unsafe|not (?:seem |look |appear )?legitimate)")

DOUBT = re.compile(BAD, re.I)

NOT_DOUBT = re.compile(
    r"\b(?:no|nothing|without|not(?! (?:seem |look |appear )?legitimate)|\w+n't)\b"
    r"(?:(?! and | but )[^.,;]){0,40}?" + BAD + r"(?:,? (?:or|nor) [^.,;]{0,20}?" + BAD + r")*", re.I)

def doubt_breaker(reasoning):
    if len(reasoning.strip()) < 15:
        return "missing"
    return "doubt" if DOUBT.search(NOT_DOUBT.sub("", reasoning)) else "clear"


def fake_first_handshake(base_url, site_id, fields):
    if urlparse(base_url).hostname not in ("127.0.0.1", "localhost"):
        raise ValueError("The handshake may only run against your own local test pages")
    if "password" not in fields:
        return "not_a_login"
    visit = {"x-visit": str(uuid.uuid4())}
    for _ in range(2):
        fake = {"username": "user" + secrets.token_hex(3), "password": secrets.token_hex(6)}
        reply = httpx.post(f"{base_url}/page/{site_id}/submit", json=fake, headers=visit)
        reply.raise_for_status()
        if reply.json()["accepted"]:
            return "took_fake"
    return "rejected_fake"


def pressure_count(text):
    return len(PRESSURE.findall(text))

def remove_pressure(text):
    sentences = re.split(r"(?<=[.!?])\s+", text)
    return " ".join(s for s in sentences if not PRESSURE.search(s))

def brake_seconds(pressure):
    return 5 * 2 ** min(pressure, 4)