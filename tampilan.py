"""
tampilan.py
Semua urusan visual: tema terang/gelap, CSS responsif, dan potongan HTML.
Gaya: playful & ramah, tetap rapi untuk laporan akademik.
"""

from html import escape
from string import Template


def _h(s):
    """Ratakan HTML jadi satu baris agar tidak disalahartikan sebagai markdown."""
    return "".join(line.strip() for line in s.strip().splitlines())


LIGHT = {
    "bg": "#fff8f0",
    "panel": "#ffffff",
    "line": "#f1e3d5",
    "ink": "#26344f",
    "muted": "#7c8798",
    "orange": "#ff7a45",
    "orange_dk": "#e85d2a",
    "mint": "#2ec4b6",
    "mint_dk": "#178f85",
    "lemon": "#ffd166",
    "navy": "#22304a",
    "soft": "#fff1e6",
    "input": "#fffdfb",
    "shadow": "0 12px 28px rgba(38, 52, 79, .08)",
    "hero_grad": "linear-gradient(135deg, #22304a 0%, #2f5878 58%, #2ec4b6 140%)",
}

DARK = {
    "bg": "#121a2a",
    "panel": "#1b2437",
    "line": "#2c3a55",
    "ink": "#f6f1e9",
    "muted": "#a3b0c6",
    "orange": "#ff8a5b",
    "orange_dk": "#ff7040",
    "mint": "#3dd6c6",
    "mint_dk": "#7ce7db",
    "lemon": "#ffd166",
    "navy": "#0d1422",
    "soft": "#232f47",
    "input": "#202b41",
    "shadow": "0 14px 34px rgba(0, 0, 0, .35)",
    "hero_grad": "linear-gradient(135deg, #0d1422 0%, #1d3a57 58%, #178f85 140%)",
}

_CSS = Template("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;700;800&family=Nunito:wght@400;600;700;800&display=swap');

:root {
  --bg: $bg; --panel: $panel; --line: $line; --ink: $ink; --muted: $muted;
  --orange: $orange; --orange-dk: $orange_dk; --mint: $mint; --mint-dk: $mint_dk;
  --lemon: $lemon; --navy: $navy; --soft: $soft; --input: $input;
  --shadow: $shadow; --hero-grad: $hero_grad;
  --sans: 'Nunito', 'Segoe UI', sans-serif;
  --head: 'Baloo 2', 'Nunito', 'Segoe UI', sans-serif;
}

.stApp { background: var(--bg); color: var(--ink); font-family: var(--sans); }
header[data-testid="stHeader"] { display: none !important; }
[data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] { display: none !important; }
.block-container { max-width: 1280px; padding: .9rem 2rem 3rem; }

h1, h2, h3, h4 {
  font-family: var(--head) !important; font-weight: 700 !important; color: var(--ink) !important;
  line-height: 1.12 !important; letter-spacing: -.01em;
}
h1 { font-size: clamp(2rem, 3.4vw, 3rem) !important; }
h2 { font-size: 1.7rem !important; }
h3 { font-size: 1.3rem !important; }
p, li, label, span { font-family: var(--sans); }

/* ---------- tombol ---------- */
div[data-testid="stButton"] button {
  border-radius: 999px !important; font-family: var(--sans) !important; font-weight: 800 !important;
  font-size: .82rem !important; padding: .5rem 1.05rem !important; min-height: 0 !important;
  line-height: 1.2 !important; transition: transform .15s ease, background .15s ease, box-shadow .15s ease;
}
div[data-testid="stButton"] button:hover { transform: translateY(-1px); }
button[kind="primary"], button[data-testid="stBaseButton-primary"] {
  background: var(--orange) !important; border: 1px solid var(--orange) !important; color: #fff !important;
  box-shadow: 0 6px 16px color-mix(in srgb, var(--orange) 32%, transparent);
}
button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover { background: var(--orange-dk) !important; border-color: var(--orange-dk) !important; }
button[kind="secondary"], button[data-testid="stBaseButton-secondary"] {
  background: var(--panel) !important; border: 1px solid var(--line) !important; color: var(--ink) !important;
}
button[kind="secondary"]:hover, button[data-testid="stBaseButton-secondary"]:hover { background: var(--soft) !important; }
button[kind="tertiary"], button[data-testid="stBaseButton-tertiary"] {
  background: transparent !important; border: 0 !important; color: var(--ink) !important; padding: .42rem .55rem !important;
}
button[kind="tertiary"]:hover, button[data-testid="stBaseButton-tertiary"]:hover { color: var(--orange) !important; background: var(--soft) !important; }
button[kind="primary"] p { color: #fff !important; }
button[kind="secondary"] p, button[kind="tertiary"] p { color: var(--ink) !important; }
:focus-visible { outline: 2px solid var(--orange) !important; outline-offset: 2px; }

/* ---------- pills / segmented control ---------- */
[data-testid="stButtonGroup"] { gap: .3rem; flex-wrap: wrap; }
[data-testid="stButtonGroup"] button[data-variant="pills"],
[data-testid="stButtonGroup"] button[data-variant="segmented_control"] {
  border-radius: 999px !important; border: 1px solid var(--line) !important;
  background: var(--panel) !important; color: var(--ink) !important;
  font-family: var(--sans) !important; font-weight: 700 !important; font-size: .74rem !important;
  padding: .32rem .66rem !important; min-height: 0 !important;
}
[data-testid="stButtonGroup"] button[data-variant="pills"]:hover,
[data-testid="stButtonGroup"] button[data-variant="segmented_control"]:hover { background: var(--soft) !important; }
[data-testid="stButtonGroup"] button[data-variant$$="Active"],
[data-testid="stButtonGroup"] button[aria-checked="true"] {
  background: var(--orange) !important; border-color: var(--orange) !important; color: #fff !important;
}
[data-testid="stButtonGroup"] button[data-variant$$="Active"] p,
[data-testid="stButtonGroup"] button[aria-checked="true"] p { color: #fff !important; }

/* ---------- bar navigasi ---------- */
.st-key-nav {
  position: sticky; top: .55rem; z-index: 999;
  background: var(--panel); border: 1px solid var(--line);
  border-radius: 999px; padding: .35rem .6rem; margin-bottom: 1.3rem;
  box-shadow: var(--shadow); backdrop-filter: blur(10px);
}
.st-key-nav [data-testid="stButton"] button { padding: .42rem .78rem !important; }
.st-key-nav [data-testid="stToggle"] { margin-left: .15rem; }
.st-key-nav [data-testid="stToggle"] label p { font-size: .74rem !important; font-weight: 800 !important; }
.st-key-nav_cta button {
  background: var(--mint) !important; border-color: var(--mint) !important; color: #0d2b28 !important;
  margin-left: .3rem;
}
.st-key-nav_cta button p { color: #0d2b28 !important; }
.st-key-nav [data-testid="stMarkdown"]:has(.brand),
.st-key-nav [data-testid="stMarkdownContainer"]:has(.brand) {
  display: flex; align-items: center; margin: 0 !important;
}
.brand {
  display: flex; align-items: center; gap: .45rem; padding-right: .35rem;
  font: 800 1.02rem/1 var(--head); letter-spacing: .03em; color: var(--ink); white-space: nowrap;
}
.brand b { color: var(--orange); }
.brand .dot { width: 10px; height: 10px; border-radius: 50%; background: var(--orange); box-shadow: 0 0 0 4px color-mix(in srgb, var(--orange) 22%, transparent); }

/* ---------- teks & header halaman ---------- */
.eyebrow, .kicker {
  font: 800 .66rem/1 var(--sans); letter-spacing: .15em; text-transform: uppercase;
  color: var(--orange); margin-bottom: .7rem;
}
.page-head { margin: .2rem 0 1.1rem; }
.page-head h1 { margin: .3rem 0 .35rem !important; }
.page-head p { color: var(--muted); max-width: 720px; line-height: 1.6; margin: 0; font-size: .98rem; }
.section-head { margin: 1.9rem 0 .7rem; }
.section-head h2 { margin: .22rem 0 .2rem !important; }
.section-head p { color: var(--muted); margin: 0; }
.small { font-size: .78rem; line-height: 1.55; }

/* ---------- hero ---------- */
.st-key-hero { margin: .6rem 0 2rem; }
.hero-t {
  font: 800 clamp(2.1rem, 4vw, 3.6rem)/1.02 var(--head); color: var(--ink);
  margin: 0; letter-spacing: -.015em;
}
.hero-t span { color: var(--orange); }
.hero-s { font-size: 1rem; line-height: 1.6; color: var(--muted); max-width: 340px; margin: 1rem 0 1.2rem; }
.trust { display: flex; flex-wrap: wrap; gap: 1rem; margin-top: 1rem; font-size: .72rem; font-weight: 700; color: var(--muted); }
.trust i { display: inline-block; width: 11px; height: 11px; border: 2px solid var(--orange); border-radius: 4px; margin-right: .4rem; vertical-align: -1px; }
.hero-panel { display: flex; border-radius: 24px; overflow: hidden; min-height: 340px; box-shadow: var(--shadow); }
.hp-main {
  flex: 1; background: var(--hero-grad); color: #fff; padding: 2rem 2.1rem;
  display: flex; flex-direction: column; justify-content: space-between;
  position: relative; overflow: hidden;
}
.hp-main::before {
  content: ""; position: absolute; width: 260px; height: 260px; border-radius: 50%;
  background: rgba(255, 255, 255, .08); top: -80px; right: -60px;
}
.hp-main::after {
  content: ""; position: absolute; width: 150px; height: 150px; border-radius: 50%;
  background: rgba(255, 209, 102, .18); bottom: -45px; left: -35px;
}
.hp-main .serif-t {
  position: relative; z-index: 1; font: 800 2.1rem/1.05 var(--head);
  color: #fff; max-width: 360px; margin: 0;
}
.hp-side {
  width: 21%; min-width: 112px; background: var(--orange); color: #fff;
  padding: 1.4rem 1.1rem; display: flex; align-items: flex-end;
  font: 800 .64rem/1.5 var(--sans); letter-spacing: .14em; text-transform: uppercase;
}
.stats { position: relative; z-index: 1; display: flex; gap: 1.7rem; flex-wrap: wrap; }
.stat b { display: block; font: 800 2.7rem/1 var(--head); }
.stat span { display: block; font-size: .78rem; opacity: .8; margin-top: .25rem; }

/* ---------- kartu kategori ---------- */
.st-key-svc { padding: 1.8rem 0 1rem; }
.svc-h { font: 700 1.55rem/1.15 var(--head); color: var(--ink); }
.svc-img {
  background: var(--soft); border: 1px solid var(--line); border-radius: 20px;
  height: 96px; display: flex; align-items: center; justify-content: center;
  font: 800 2.1rem var(--head); color: var(--orange); transition: transform .18s ease;
}
.st-key-svc [data-testid="stColumn"]:hover .svc-img { transform: translateY(-4px) rotate(-1deg); }
.svc-sub { font-size: .7rem; color: var(--muted); font-weight: 700; }
.st-key-svc [data-testid="stButton"] { display: flex; justify-content: flex-start; }
.st-key-svc [data-testid="stButton"] button { padding-left: 0 !important; justify-content: flex-start !important; }
.st-key-svc [data-testid="stButton"] button p { font-size: .8rem; font-weight: 800; }

/* ---------- bagaimana cara kerja ---------- */
.how-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 1rem; margin: .2rem 0 1.7rem; }
.how-card { background: var(--panel); border: 1px solid var(--line); border-radius: 20px; padding: 1.1rem 1.2rem; box-shadow: var(--shadow); }
.how-num {
  width: 36px; height: 36px; border-radius: 12px; background: var(--soft); color: var(--orange);
  display: flex; align-items: center; justify-content: center; font: 800 1.05rem var(--head); margin-bottom: .6rem;
}
.how-card h3 { font-size: 1.02rem !important; margin: 0 0 .3rem !important; }
.how-card p { color: var(--muted); font-size: .84rem; line-height: 1.55; margin: 0; }

/* ---------- panel ringkasan diagnosa ---------- */
.st-key-ringkasan {
  position: sticky; top: 5.2rem;
  background: var(--panel); border: 1px solid var(--line);
  border-radius: 22px; padding: 1.1rem 1.15rem 1.2rem; box-shadow: var(--shadow);
}
.sum-kicker { font: 800 .64rem/1 var(--sans); letter-spacing: .14em; text-transform: uppercase; color: var(--muted); margin: .2rem 0 .45rem; }
.sum-count { font: 800 2.5rem/1 var(--head); color: var(--orange); }
.sum-label { color: var(--muted); font-weight: 700; font-size: .82rem; margin-bottom: .7rem; }
.chip {
  display: inline-block; background: var(--soft); border: 1px solid var(--line); color: var(--ink);
  border-radius: 999px; padding: .3rem .7rem; font-size: .78rem; font-weight: 700; margin: .12rem 0;
}
.st-key-chip_box { border: 1px dashed var(--line); border-radius: 16px; padding: .2rem .4rem; }
.cat-label { font: 800 .68rem/1 var(--sans); letter-spacing: .12em; text-transform: uppercase; color: var(--muted); margin: .8rem 0 .5rem; }

/* ---------- kartu hasil ---------- */
.result-card {
  background: var(--panel); border: 1px solid var(--line); border-radius: 22px;
  padding: 1.15rem 1.3rem; margin: .75rem 0; box-shadow: var(--shadow);
}
.result-card.utama { border: 2px solid var(--orange); }
.result-top { display: flex; justify-content: space-between; gap: 1rem; align-items: flex-start; flex-wrap: wrap; }
.result-kode { font: 800 .66rem/1 var(--sans); letter-spacing: .14em; color: var(--muted); }
.result-nama { font: 700 1.2rem/1.25 var(--head); color: var(--ink); margin-top: .2rem; }
.result-score { text-align: right; }
.result-score span { display: block; font: 800 2rem/1 var(--head); color: var(--orange); }
.result-score small { font: 700 .64rem/1 var(--sans); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }
.bar { height: 9px; background: var(--soft); border-radius: 999px; overflow: hidden; margin: .85rem 0 .55rem; }
.bar i { display: block; height: 100%; border-radius: 999px; background: linear-gradient(90deg, var(--mint), var(--orange)); }
.result-badge { display: inline-block; padding: .26rem .6rem; border-radius: 999px; font: 800 .68rem var(--sans); }
.result-badge.high { background: color-mix(in srgb, var(--mint) 18%, transparent); color: var(--mint-dk); }
.result-badge.mid { background: color-mix(in srgb, var(--lemon) 26%, transparent); color: #8a6400; }
.result-badge.low { background: color-mix(in srgb, var(--orange) 16%, transparent); color: var(--orange-dk); }
.result-steps { margin-top: .9rem; }
.steps-title { font-weight: 800; font-size: .82rem; color: var(--ink); margin-bottom: .3rem; }
.result-card ol { margin: .2rem 0 0 1.15rem; padding: 0; }
.result-card li { margin: .25rem 0; line-height: 1.5; font-size: .9rem; }

/* ---------- input, expander, tab ---------- */
[data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"], [data-testid="stSelectbox"] [role="group"] {
  background: var(--input) !important; border: 1px solid var(--line) !important; border-radius: 14px !important;
}
[data-testid="stTextInputField"], [data-testid="stSelectbox"] input, [data-testid="stSelectbox"] [role="group"] * {
  color: var(--ink) !important; -webkit-text-fill-color: var(--ink) !important;
}
[data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] * { color: var(--ink) !important; }
[data-testid="stWidgetLabel"] p { font-weight: 800 !important; font-size: .86rem !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: var(--muted) !important; opacity: 1 !important; }
[data-testid="stMarkdownContainer"] { color: var(--ink); }
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] { color: inherit; }
[data-testid="stMetric"], [data-testid="stMetric"] * { color: var(--ink) !important; }
hr { border-color: var(--line) !important; background-color: var(--line) !important; }

div[data-testid="stExpander"] { border: 0 !important; background: transparent !important; }
div[data-testid="stExpander"] details { background: var(--panel) !important; border: 1px solid var(--line) !important; border-radius: 16px !important; }
div[data-testid="stExpander"] summary, div[data-testid="stExpander"] summary * { color: var(--ink) !important; font-weight: 700; }
[data-testid="stProgressBarTrack"] { background: var(--soft) !important; }
[data-testid="stProgressBarTrack"] > div { background: var(--orange) !important; }
div[data-testid="stTabs"] button p { color: var(--ink) !important; }
[data-testid="stAlert"] { border-radius: 14px !important; }
[data-testid="stToast"] { background: var(--panel) !important; color: var(--ink) !important; border: 1px solid var(--line) !important; }
div[data-testid="stDialog"] > div { background: var(--panel) !important; border-radius: 22px !important; }
[data-testid="stVerticalBlock"] { border-color: var(--line) !important; }

/* ---------- footer ---------- */
.footer {
  margin-top: 3rem; padding-top: 1.1rem; border-top: 1px solid var(--line);
  color: var(--muted); font-size: .78rem; display: flex; justify-content: space-between;
  gap: 1rem; flex-wrap: wrap;
}
.footer b { color: var(--ink); }

/* ---------- responsif ---------- */
@media (max-width: 900px) {
  .block-container { padding: .7rem 1rem 2.4rem; }
  .st-key-nav { position: static; border-radius: 20px; }
  .st-key-ringkasan { position: static; }
  .hero-panel { min-height: 280px; }
  .hp-side { display: none; }
  .st-key-diagnosa-grid > [data-testid="stLayoutWrapper"] > [data-testid="stHorizontalBlock"] { flex-direction: column-reverse; }
}
@media (max-width: 768px) {
  .how-grid { grid-template-columns: 1fr; }
}
@media (max-width: 600px) {
  .hp-main { padding: 1.4rem; }
  .stats { gap: 1.1rem; }
  .stat b { font-size: 2.1rem; }
  .hero-t { font-size: 2rem; }
  .st-key-nav [data-testid="stButton"] button { padding: .38rem .6rem !important; font-size: .76rem !important; }
}
</style>
""")

_DARK_EXTRA = """
<style>
[data-testid="stAlert"] { background: var(--soft) !important; border: 1px solid var(--line) !important; }
[data-testid="stAlert"] * { color: var(--ink) !important; }
[data-testid="stCodeBlock"], [data-testid="stCodeBlock"] pre { background: var(--soft) !important; color: var(--ink) !important; }
[data-testid="stSelectbox"] [role="group"], [data-testid="stMultiSelect"] [role="group"] { background: var(--input) !important; color: var(--ink) !important; }
[data-baseweb="popover"] > div, [data-baseweb="menu"] { background: var(--panel) !important; color: var(--ink) !important; }
[data-baseweb="menu"] li { color: var(--ink) !important; }
</style>
"""


def css(dark=False):
    return _CSS.substitute(DARK if dark else LIGHT) + (_DARK_EXTRA if dark else "")


# ---------------------------------------------------------------------------
# Potongan HTML
# ---------------------------------------------------------------------------
def brand():
    return '<div class="brand"><span class="dot"></span>PAKAR <b>LAPTOP</b></div>'


def page_header(kicker, judul, sub=""):
    sub_html = f"<p>{escape(sub)}</p>" if sub else ""
    return _h(f"""
        <div class="page-head">
            <div class="kicker">{escape(kicker)}</div>
            <h1>{escape(judul)}</h1>
            {sub_html}
        </div>
    """)


def section_title(kicker, judul, sub=""):
    sub_html = f"<p>{escape(sub)}</p>" if sub else ""
    return _h(f"""
        <div class="section-head">
            <div class="kicker">{escape(kicker)}</div>
            <h2>{escape(judul)}</h2>
            {sub_html}
        </div>
    """)


def hero_teks():
    return _h("""
        <div class="eyebrow">Sistem Pakar Diagnosa</div>
        <div class="hero-t">Kenali masalahnya,<br><span>temukan solusinya.</span></div>
        <div class="hero-s">Diagnosa kerusakan laptop dari gejala, lengkap dengan solusi dan tingkat keyakinan.</div>
    """)


def hero_trust():
    return _h("""
        <div class="trust">
            <div><i></i>Forward Chaining</div>
            <div><i></i>Certainty Factor</div>
            <div><i></i>Riwayat Otomatis</div>
        </div>
    """)


def hero_panel(n_gejala, n_kerusakan, n_aturan):
    return _h(f"""
        <div class="hero-panel">
            <div class="hp-main">
                <div class="serif-t">Diagnosa tepat.<br>Laptop awet.</div>
                <div class="stats">
                    <div class="stat"><b>{n_gejala}</b><span>Gejala</span></div>
                    <div class="stat"><b>{n_kerusakan}</b><span>Kerusakan</span></div>
                    <div class="stat"><b>{n_aturan}</b><span>Aturan</span></div>
                </div>
            </div>
            <div class="hp-side">Diagnosa cerdas<br>Hasil nyata</div>
        </div>
    """)


def how_works():
    langkah = [
        ("1", "Pilih gejala", "Centang gejala yang dialami dan tentukan seberapa yakin kamu."),
        ("2", "Penalaran maju", "Forward chaining mencocokkan gejala dengan aturan pakar."),
        ("3", "Hasil & solusi", "Lihat tingkat keyakinan, langkah perbaikan, dan simpan riwayat."),
    ]
    kartu = "".join(
        f'<div class="how-card"><div class="how-num">{n}</div><h3>{judul}</h3><p>{teks}</p></div>'
        for n, judul, teks in langkah
    )
    return f'<div class="how-grid">{kartu}</div>'


def svc_judul():
    return _h("""
        <div class="eyebrow">Kategori gejala</div>
        <div class="svc-h">Jelajahi<br>semua masalah<br>laptop</div>
    """)


def svc_kartu(angka):
    return f'<div class="svc-img">{angka}</div>'


def svc_sub(teks):
    return f'<div class="svc-sub">{escape(teks)}</div>'


def _level(cf_persen):
    if cf_persen >= 80:
        return "high", "Keyakinan tinggi"
    if cf_persen >= 60:
        return "mid", "Keyakinan sedang"
    return "low", "Perlu pemeriksaan"


def result_card(k, utama=False):
    kelas, label = _level(k["cf_persen"])
    langkah = k.get("langkah") or [k.get("solusi", "")]
    daftar = "".join(f"<li>{escape(str(s))}</li>" for s in langkah)
    utama_kelas = " utama" if utama else ""
    return _h(f"""
        <div class="result-card{utama_kelas}">
            <div class="result-top">
                <div>
                    <div class="result-kode">{escape(k['kode'])}</div>
                    <div class="result-nama">{escape(k['nama'])}</div>
                </div>
                <div class="result-score">
                    <span>{k['cf_persen']}%</span>
                    <small>tingkat keyakinan</small>
                </div>
            </div>
            <div class="bar"><i style="width: {k['cf_persen']}%"></i></div>
            <span class="result-badge {kelas}">{label}</span>
            <div class="result-steps">
                <div class="steps-title">Langkah solusi</div>
                <ol>{daftar}</ol>
            </div>
        </div>
    """)


def footer():
    return _h("""
        <div class="footer">
            <div><b>PAKAR LAPTOP</b> — Sistem Pakar Diagnosa Kerusakan Laptop</div>
            <div>Forward Chaining + Certainty Factor · Python · Streamlit · SQLite</div>
        </div>
    """)
