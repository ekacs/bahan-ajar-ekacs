"""Bank soal: template Excel, validasi unggahan, dan pemuatan soal aktif."""
import io
import json
from pathlib import Path

import streamlit as st
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill

ACTIVE_FILE = Path(__file__).parent / "questions.xlsx"
SHEET = "Soal"
COLUMNS = [
    "dunia", "nama_dunia", "sumber", "pertanyaan",
    "opsi_a", "opsi_b", "opsi_c", "opsi_d", "jawaban_benar", "pembahasan",
]
MAX_QUESTIONS = 100

_EXAMPLES = [
    [1, "Dasar Keamanan Siber", "Bahan Ajar 1: Pengantar Keamanan Siber",
     "Apa kepanjangan dari CIA Triad?", "Confidentiality, Integrity, Availability",
     "Control, Identity, Access", "Cyber, Information, Awareness", "Capacity, Integrity, Authority",
     "A", "CIA Triad adalah tiga prinsip utama keamanan informasi."],
    [1, "Dasar Keamanan Siber", "Bahan Ajar 1: Pengantar Keamanan Siber",
     "Manakah yang merupakan contoh serangan phishing?", "Email palsu yang meminta kata sandi",
     "Pembaruan sistem resmi", "Pencadangan data terjadwal", "Pemindaian antivirus",
     "A", "Phishing menipu korban agar menyerahkan kredensial."],
    [2, "Respons Insiden", "Bahan Ajar 2: Penanganan Insiden",
     "Langkah pertama saat insiden terdeteksi adalah...", "Mengisolasi sistem terdampak",
     "Menghapus semua log", "Menunggu hingga insiden berakhir", "Mematikan seluruh jaringan tanpa koordinasi",
     "A", "Isolasi membatasi penyebaran dampak sambil menjaga bukti."],
]

_INSTRUCTIONS = [
    "PETUNJUK PENGISIAN",
    "1. Isi sheet 'Soal'. Satu baris = satu soal. Hapus baris contoh sebelum mengunggah.",
    "2. dunia: nomor kelompok/bab (1, 2, 3, ...). Soal dengan nomor sama masuk satu dunia.",
    "3. nama_dunia dan sumber: diambil dari baris pertama tiap dunia (sumber = bahan ajar rujukan).",
    "4. opsi_a sampai opsi_d wajib terisi semua. jawaban_benar hanya A, B, C, atau D.",
    f"5. Maksimal {MAX_QUESTIONS} soal. Urutan soal mengikuti urutan baris.",
    "6. Jangan mengubah nama kolom pada baris pertama sheet 'Soal'.",
    "7. Unggah di halaman Monitor instruktur, periksa pratinjau, lalu aktifkan.",
    "8. Agar permanen di Streamlit Cloud: unduh questions.xlsx hasil validasi dan commit ke repo GitHub.",
]


def build_template() -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = SHEET
    ws.append(COLUMNS)
    for row in _EXAMPLES:
        ws.append(row)
    head_fill = PatternFill("solid", fgColor="FFD54F")
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = head_fill
    for col, width in zip("ABCDEFGHIJ", [8, 24, 36, 55, 32, 32, 32, 32, 14, 55]):
        ws.column_dimensions[col].width = width
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"

    guide = wb.create_sheet("Petunjuk")
    for line in _INSTRUCTIONS:
        guide.append([line])
    guide["A1"].font = Font(bold=True, size=13)
    guide.column_dimensions["A"].width = 110

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _cell(value) -> str:
    return "" if value is None else str(value).strip()


def parse_bank(source) -> tuple[list[dict], list[dict], list[str]]:
    """Return (worlds, questions, errors). Questions are empty when errors exist."""
    errors: list[str] = []
    try:
        wb = load_workbook(source, read_only=True, data_only=True)
    except Exception:
        return [], [], ["File bukan Excel (.xlsx) yang valid."]
    if SHEET not in wb.sheetnames:
        return [], [], [f"Sheet '{SHEET}' tidak ditemukan."]

    rows = list(wb[SHEET].iter_rows(values_only=True))
    if not rows:
        return [], [], ["Sheet kosong."]
    header = [_cell(h).lower() for h in rows[0]]
    missing = [c for c in COLUMNS if c not in header]
    if missing:
        return [], [], [f"Kolom tidak ditemukan: {', '.join(missing)}"]
    idx = {c: header.index(c) for c in COLUMNS}

    parsed = []
    for n, row in enumerate(rows[1:], start=2):
        get = lambda c, row=row: _cell(row[idx[c]]) if idx[c] < len(row) else ""
        if not any(get(c) for c in COLUMNS):
            continue
        empty = [c for c in COLUMNS if not get(c)]
        if empty:
            errors.append(f"Baris {n}: kolom kosong -> {', '.join(empty)}")
            continue
        try:
            world = int(float(get("dunia")))
        except ValueError:
            errors.append(f"Baris {n}: 'dunia' harus berupa angka.")
            continue
        answer = get("jawaban_benar").upper()
        if answer not in ("A", "B", "C", "D"):
            errors.append(f"Baris {n}: jawaban_benar harus A, B, C, atau D (ditemukan '{get('jawaban_benar')}').")
            continue
        parsed.append((n, world, row, get, "ABCD".index(answer)))

    if not parsed and not errors:
        errors.append("Tidak ada soal yang terisi.")
    if len(parsed) > MAX_QUESTIONS:
        errors.append(f"Jumlah soal {len(parsed)} melebihi batas {MAX_QUESTIONS}.")
    if errors:
        return [], [], errors

    world_ids = sorted({p[1] for p in parsed})
    worlds, questions, counters = [], [], {}
    for pos, wid in enumerate(world_ids, start=1):
        first = next(p for p in parsed if p[1] == wid)
        worlds.append({
            "id": wid,
            "tag": f"WORLD {pos}",
            "name": first[3]("nama_dunia"),
            "source": first[3]("sumber"),
        })
    pos_of = {w["id"]: i for i, w in enumerate(worlds, start=1)}
    for n, wid, _row, get, correct in sorted(parsed, key=lambda p: (p[1], p[0])):
        counters[wid] = counters.get(wid, 0) + 1
        questions.append({
            "id": len(questions) + 1,
            "world": wid,
            "code": f"{pos_of[wid]}-{counters[wid]}",
            "question": get("pertanyaan"),
            "options": [get("opsi_a"), get("opsi_b"), get("opsi_c"), get("opsi_d")],
            "correct": correct,
            "explanation": get("pembahasan"),
        })
    return worlds, questions, errors


def activate(file_bytes: bytes) -> None:
    ACTIVE_FILE.write_bytes(file_bytes)
    load_active.clear()


def deactivate() -> None:
    ACTIVE_FILE.unlink(missing_ok=True)
    load_active.clear()


@st.cache_data
def _load(mtime: float):
    worlds, questions, errors = parse_bank(ACTIVE_FILE)
    return (worlds, questions) if not errors else None


def load_active():
    """Soal aktif dari questions.xlsx, atau None bila memakai soal bawaan."""
    if not ACTIVE_FILE.exists():
        return None
    return _load(ACTIVE_FILE.stat().st_mtime)


load_active.clear = _load.clear


def inject_script(worlds: list[dict], questions: list[dict]) -> str:
    payload = json.dumps({"worlds": worlds, "questions": questions}, ensure_ascii=False)
    payload = payload.replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return f"<script>window.__QUIZ_DATA__ = {payload};</script>"
