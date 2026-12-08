"""Komponen CCv2 yang menanam game HTML dan meneruskan progresnya ke Python."""
from collections.abc import Callable

import streamlit as st

_HTML = """<iframe id="game" title="Kuis game" style="width:100%;height:900px;border:0;display:block"
  sandbox="allow-scripts allow-forms allow-downloads"></iframe>"""

_JS = """\
export default function (component) {
  const { data, parentElement, setStateValue } = component
  const frame = parentElement.querySelector("#game")
  if (!frame) return

  if (frame.dataset.loaded !== "1") {
    frame.dataset.loaded = "1"
    frame.srcdoc = data.html
  }

  const onMessage = (event) => {
    if (event.source !== frame.contentWindow || !event.data) return
    if (event.data.type === "quiz-height") {
      frame.style.height = Math.max(600, event.data.height) + "px"
    } else if (event.data.type === "quiz-progress") {
      setStateValue("report", { ...event.data.report, ts: Date.now() })
    }
  }
  window.addEventListener("message", onMessage)
  return () => window.removeEventListener("message", onMessage)
}
"""

_GAME = st.components.v2.component("quiz_game_embed", html=_HTML, js=_JS)


def quiz_game(html: str, *, key: str, on_report_change: Callable[[], None]):
    return _GAME(data={"html": html}, key=key, on_report_change=on_report_change, height="content")
