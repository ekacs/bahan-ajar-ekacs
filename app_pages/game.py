from pathlib import Path

import streamlit as st

import bank
import store
from game_component import quiz_game

GAME_FILE = Path(__file__).parent.parent / "Kuis_Game_Keamanan_Siber_Penerbangan.html"


@st.cache_data
def load_game_html() -> str:
    return GAME_FILE.read_text(encoding="utf-8")


def build_html() -> str:
    html = load_game_html()
    active = bank.load_active()
    if active:
        html = html.replace("<api-shim></api-shim>", bank.inject_script(*active) + "<api-shim></api-shim>", 1)
    return html


def on_report_change():
    report = st.session_state["quiz_game"].get("report")
    if report:
        store.save_report(report)


quiz_game(build_html(), key="quiz_game", on_report_change=on_report_change)
