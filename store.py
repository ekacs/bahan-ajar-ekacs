"""Penyimpanan progres peserta di memori server, dibagi ke semua sesi."""
import threading
import time

import streamlit as st


@st.cache_resource
def _store():
    return {"lock": threading.Lock(), "data": {}}


def save_report(report: dict) -> None:
    try:
        sid = str(report["sessionId"])[:40]
        rec = dict(report)
        rec["name"] = str(report["name"])[:40]
    except (KeyError, TypeError):
        return
    rec.pop("ts", None)
    rec["updated"] = time.time()
    s = _store()
    with s["lock"]:
        old = s["data"].get(sid, {})
        rec["started"] = old.get("started", rec["updated"])
        if rec.get("finished"):
            rec["finished_at"] = old.get("finished_at") or rec["updated"]
        else:
            rec.pop("finished_at", None)
        s["data"][sid] = rec


def load_all() -> dict:
    s = _store()
    with s["lock"]:
        return {k: dict(v) for k, v in s["data"].items()}


def clear_all() -> None:
    s = _store()
    with s["lock"]:
        s["data"].clear()
