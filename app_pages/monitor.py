from datetime import datetime, timedelta, timezone
import io
import time

import pandas as pd
import streamlit as st

import store

_WIB = timezone(timedelta(hours=7))


def _fmt_clock(ts: float | None) -> str:
    if not ts:
        return "-"
    return datetime.fromtimestamp(ts, tz=_WIB).strftime("%H:%M:%S")


def _fmt_duration(seconds: float) -> str:
    total = max(0, int(seconds))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}j {m:02d}m {s:02d}d"
    if m:
        return f"{m}m {s:02d}d"
    return f"{s} dtk"

st.title("Monitor kuis keamanan siber penerbangan")

try:
    password = st.secrets.get("MONITOR_PASSWORD", "")
except Exception:
    password = ""
if password:
    entered = st.text_input("Kata sandi instruktur", type="password")
    if entered != password:
        st.stop()

import bank

with st.expander("Bank soal (unggah soal baru)", icon=":material/upload_file:"):
    active = bank.load_active()
    if active:
        st.success(f"Bank soal kustom aktif: {len(active[1])} soal, {len(active[0])} dunia.")
    else:
        st.info("Memakai soal bawaan (20 soal).")

    st.download_button(
        "Unduh template soal (.xlsx)",
        bank.build_template(),
        "template-soal-kuis.xlsx",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        icon=":material/download:",
    )
    uploaded = st.file_uploader("Unggah file soal yang sudah diisi", type=["xlsx"])
    if uploaded is not None:
        data = uploaded.getvalue()
        worlds, questions, errors = bank.parse_bank(io.BytesIO(data))
        if errors:
            st.error("File belum valid:")
            for e in errors[:30]:
                st.write(f"- {e}")
        else:
            st.success(f"File valid: {len(questions)} soal dalam {len(worlds)} dunia.")
            st.dataframe(
                pd.DataFrame([
                    {"Level": q["code"], "Pertanyaan": q["question"], "Kunci": "ABCD"[q["correct"]]}
                    for q in questions
                ]),
                hide_index=True,
            )
            if st.button("Aktifkan bank soal ini", type="primary"):
                bank.activate(data)
                st.rerun()
    if active:
        st.caption(
            "Di Streamlit Cloud, bank soal yang diaktifkan hilang saat app restart. "
            "Agar permanen, commit file ini sebagai `questions.xlsx` ke repo GitHub."
        )
        st.download_button(
            "Unduh bank soal aktif (questions.xlsx)",
            bank.ACTIVE_FILE.read_bytes(),
            "questions.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        if st.button("Kembali ke soal bawaan"):
            bank.deactivate()
            st.rerun()

refresh = st.sidebar.slider("Refresh otomatis (detik)", 2, 30, 5)
active_window = st.sidebar.slider("Aktif jika update kurang dari (detik)", 15, 120, 45)
if st.sidebar.button("Hapus semua data", icon=":material/delete:"):
    store.clear_all()


@st.fragment(run_every=refresh)
def dashboard():
    data = store.load_all()
    if not data:
        st.info("Belum ada peserta yang login.")
        return
    now = time.time()
    rows = []
    done_durations = []
    for rec in data.values():
        total = rec.get("total", 20)
        started = rec.get("started", rec["updated"])
        finished_at = rec.get("finished_at") if rec.get("finished") else None
        if rec.get("finished"):
            status = "Selesai"
            end_ts = finished_at or rec["updated"]
            dur_sec = max(0.0, end_ts - started)
            done_durations.append(dur_sec)
        elif now - rec["updated"] < active_window:
            status = "Bermain"
            dur_sec = max(0.0, now - started)
        else:
            status = "Tidak aktif"
            dur_sec = max(0.0, rec["updated"] - started)
        rows.append({
            "Peserta": rec["name"],
            "Status": status,
            "Progres": rec.get("answered", 0) / total if total else 0,
            "Soal ke": rec.get("currentIdx", 0) + 1,
            "Benar": rec.get("correct", 0),
            "Salah": rec.get("wrong", 0),
            "Nilai (%)": round(100 * rec.get("correct", 0) / total) if total else 0,
            "Skor": rec.get("score", 0),
            "Koin": rec.get("coins", 0),
            "Nyawa": rec.get("lives", 0),
            "Streak maks": rec.get("maxStreak", 0),
            "Mulai": _fmt_clock(started),
            "Selesai": _fmt_clock(finished_at or rec["updated"]) if rec.get("finished") else "-",
            "Lama waktu": _fmt_duration(dur_sec),
            "Update terakhir": _fmt_clock(rec["updated"]),
        })
    df = pd.DataFrame(rows).sort_values(["Skor", "Benar"], ascending=False)

    with st.container(horizontal=True):
        done = df[df["Status"] == "Selesai"]
        st.metric("Total peserta", len(df), border=True)
        st.metric("Sedang bermain", int((df["Status"] == "Bermain").sum()), border=True)
        st.metric("Selesai", len(done), border=True)
        st.metric("Rata-rata nilai selesai", f"{done['Nilai (%)'].mean():.0f}%" if len(done) else "-", border=True)
        avg_dur = _fmt_duration(sum(done_durations) / len(done_durations)) if done_durations else "-"
        st.metric("Rata-rata durasi", avg_dur, border=True)

    st.subheader("Papan peringkat dan progres live")
    st.dataframe(
        df,
        hide_index=True,
        column_config={"Progres": st.column_config.ProgressColumn("Progres", min_value=0, max_value=1, format="percent")},
    )

    st.subheader("Skor per peserta")
    st.bar_chart(df, x="Peserta", y="Skor")

    st.subheader("Rincian jawaban per peserta")
    pick = st.selectbox("Peserta", df["Peserta"].tolist())
    rec = next(r for r in data.values() if r["name"] == pick)
    detail = pd.DataFrame(rec.get("answers", [])).rename(columns={"code": "Level", "status": "Hasil", "choice": "Pilihan"})
    st.dataframe(detail, hide_index=True)

    acc = {}
    for r in data.values():
        for a in r.get("answers", []):
            if a["status"] != "Belum":
                s = acc.setdefault(a["code"], [0, 0])
                s[1] += 1
                s[0] += a["status"] == "Benar"
    if acc:
        st.subheader("Tingkat benar per soal (semua peserta)")
        st.bar_chart(pd.DataFrame({"Level": list(acc), "Tingkat benar": [v[0] / v[1] for v in acc.values()]}), x="Level", y="Tingkat benar")

    st.download_button("Unduh hasil (CSV)", df.to_csv(index=False).encode("utf-8"), "hasil-peserta.csv", "text/csv")


dashboard()
