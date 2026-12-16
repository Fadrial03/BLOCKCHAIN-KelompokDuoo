import hashlib
import html
import json
import os
import re
import socket
import uuid
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, urlparse

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="CekIjazah • Validasi Ijazah (MetaMask)",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =========================================================
# TAMPILAN: tema "Buku Tulis & Kartu Mahasiswa"
# kertas kotak-kotak, garis tebal, bayangan keras, warna ceria
# =========================================================
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=DM+Sans:wght@400;500;600;700&display=swap');

:root{
  --ink:#111322; --paper:#fffdf6; --muted:#4b5073;
  --blue:#3b5bff; --sky:#9bd8ff; --yellow:#ffd93d; --pink:#ff8fc2; --coral:#ff5a4e;
  --bw:3px;               /* tebal garis semua komponen */
  --sh:5px 5px 0 var(--ink); /* bayangan standar */
}

/* ---------- Dasar ---------- */
.stApp, .stApp p, .stApp label, .stApp input, .stApp textarea, .stApp button, .stApp li{font-family:'DM Sans',system-ui,sans-serif;}
.stApp h1,.stApp h2,.stApp h3,.stApp h4,.disp{font-family:'Space Grotesk','DM Sans',sans-serif;}
.stApp{
  background-color:var(--paper);
  background-image:linear-gradient(#e3e7f7 1px,transparent 1px),linear-gradient(90deg,#e3e7f7 1px,transparent 1px);
  background-size:28px 28px; color:var(--ink);
}
.stApp [data-testid="stMarkdownContainer"] p, .stApp [data-testid="stWidgetLabel"] *{color:var(--ink);}
.stApp [data-testid="stWidgetLabel"] p{font-weight:600; font-size:.92rem;}
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] *{color:var(--muted) !important;}
#MainMenu, footer, [data-testid="stAppDeployButton"], .stDeployButton{display:none !important;}
header[data-testid="stHeader"]{background:transparent;}
[data-testid="stToolbar"] *, [data-testid="stSidebarCollapsedControl"] *, [data-testid="stExpandSidebarButton"] *,
[data-testid="stSidebarCollapseButton"] *{color:var(--ink) !important; fill:var(--ink) !important;}
[data-testid="stSidebarCollapsedControl"] button, [data-testid="stExpandSidebarButton"]{
  background:var(--yellow) !important; border:var(--bw) solid var(--ink) !important; border-radius:12px !important; box-shadow:3px 3px 0 var(--ink); opacity:1 !important;}
[data-testid="stSidebarCollapseButton"] button{border:2.5px solid var(--ink); border-radius:10px; background:#fff;}
[data-testid="stMain"], section.main{overflow-x:hidden;}
.block-container{max-width:1100px; padding-top:1.4rem; padding-bottom:4rem;}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"]{background:var(--yellow); border-right:var(--bw) solid var(--ink);}
[data-testid="stSidebar"] *{color:var(--ink);}
[data-testid="stSidebar"] code, .cap code{background:#fff !important; color:var(--ink) !important; border:2px solid var(--ink); border-radius:6px; padding:.05rem .35rem; font-size:.74rem;}
.crest{display:flex; align-items:center; gap:.7rem; margin-bottom:.8rem;}
.crest .emb{width:46px; height:46px; border-radius:12px; background:#fff; border:var(--bw) solid var(--ink); box-shadow:3px 3px 0 var(--ink);
  display:flex; align-items:center; justify-content:center; font-size:1.4rem;}
.crest .t{font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:1.3rem; line-height:1;}
.crest .s{font-size:.78rem; font-weight:600;}
.side-h{font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:.98rem; margin:1.3rem 0 .5rem;}
.cap{font-size:.8rem; font-weight:500; margin:.4rem 0; word-break:break-word; line-height:1.5;}
.status{display:inline-flex; align-items:center; gap:.45rem; padding:.28rem .85rem; border:2.5px solid var(--ink); border-radius:999px;
  font-size:.82rem; font-weight:700; background:#fff;}
.status i{width:9px; height:9px; border-radius:50%; background:var(--blue); display:inline-block; border:2px solid var(--ink);}
.status.bad i{background:var(--coral);}
.addr{font-family:ui-monospace,Menlo,Consolas,monospace; font-size:.72rem; word-break:break-all; background:#fff;
  border:2.5px solid var(--ink); border-radius:12px; padding:.55rem .7rem; margin:.5rem 0;}
.peran{display:inline-block; font-size:.8rem; font-weight:700; padding:.25rem .8rem; border:2.5px solid var(--ink); border-radius:999px; margin-top:.2rem;}
.peran.a{background:var(--pink);} .peran.m{background:var(--sky);}

/* ---------- Hero ---------- */
.hero{display:grid; grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr); gap:2rem; align-items:center; padding:.5rem 0 1rem;}
.sticker{display:inline-block; background:var(--pink); border:var(--bw) solid var(--ink); border-radius:999px; padding:.3rem .95rem;
  font-weight:700; font-size:.85rem; box-shadow:3px 3px 0 var(--ink); transform:rotate(-2deg); margin-bottom:1rem;}
.hero h1{font-size:3.1rem; line-height:1.05; font-weight:700; margin:0 0 .9rem; padding:0; letter-spacing:-.02em; color:var(--ink);}
.hero h1 mark{background:linear-gradient(transparent 55%,var(--yellow) 55%); color:inherit; padding:0 .15em;}
.hero h1 .blue{color:var(--blue);}
.hero p{font-size:1.05rem; line-height:1.6; color:#2d3150; max-width:520px; margin:0;}
.mini-id{position:relative; background:#fff; border:var(--bw) solid var(--ink); border-radius:18px; box-shadow:8px 8px 0 var(--ink); transform:rotate(3deg); overflow:hidden;}
.mini-id .bar{background:var(--blue); color:#fff; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:.75rem; letter-spacing:.12em;
  padding:.55rem 1rem; border-bottom:var(--bw) solid var(--ink);}
.mini-id .body{display:flex; gap:.9rem; padding:1rem; align-items:center;}
.ph{flex:0 0 72px; width:72px; height:84px; border:var(--bw) solid var(--ink); border-radius:12px; background:var(--yellow);
  display:flex; align-items:center; justify-content:center; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:2rem;}
.mini-id b{display:block; font-family:'Space Grotesk',sans-serif; font-size:1.05rem;}
.mini-id small{color:var(--muted); font-weight:600;}
.code, .barcode{height:26px; margin-top:.5rem; background:repeating-linear-gradient(90deg,var(--ink) 0 2px,transparent 2px 5px,var(--ink) 5px 6px,transparent 6px 10px);}
.mini-id .stamp{position:absolute; right:12px; bottom:14px; border:var(--bw) solid var(--blue); color:var(--blue); border-radius:8px;
  font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:.85rem; padding:.1rem .5rem; transform:rotate(-12deg); background:rgba(255,255,255,.9);}

/* ---------- Langkah ---------- */
.steps{display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:1.1rem; margin:1.3rem 0 .8rem;}
.note{border:var(--bw) solid var(--ink); border-radius:14px; padding:.9rem 1rem; box-shadow:var(--sh);}
.note:nth-child(1){background:var(--yellow); transform:rotate(-.8deg);}
.note:nth-child(2){background:var(--pink); transform:rotate(.6deg);}
.note:nth-child(3){background:var(--sky); transform:rotate(-.5deg);}
.note:nth-child(4){background:#fff; transform:rotate(.8deg);}
.note .no{font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:.8rem; background:var(--ink); color:#fff; display:inline-block; padding:.05rem .55rem; border-radius:999px; margin-bottom:.4rem;}
.note b{display:block; font-family:'Space Grotesk',sans-serif; font-size:1.1rem; color:var(--ink);}
.note small{font-weight:500; color:#2d3150;}
.live{display:flex; gap:.6rem; flex-wrap:wrap; margin:1rem 0 1.4rem;}
.chip{font-size:.8rem; font-weight:700; background:#fff; border:2.5px solid var(--ink); padding:.25rem .85rem; border-radius:999px; color:var(--ink);}

/* ---------- Tab ---------- */
.stTabs div:has(> [data-baseweb="tab-list"]){overflow:visible !important;}
.stTabs [data-baseweb="tab-list"], .stTabs [role="tablist"]{gap:.7rem !important; flex-wrap:wrap; overflow:visible !important;
  padding:.4rem .4rem 1rem !important; border-bottom:none !important; background:transparent !important;}
.stTabs button[role="tab"], .stTabs [data-baseweb="tab"]{height:48px !important; padding:0 1.25rem !important; margin:0 !important;
  border:var(--bw) solid var(--ink) !important; border-radius:999px !important; background:#fff !important; box-shadow:3px 3px 0 var(--ink);
  transition:transform .1s ease, box-shadow .1s ease;}
.stTabs button[role="tab"] p{font-family:'Space Grotesk',sans-serif !important; font-weight:700 !important; font-size:1rem !important; color:var(--ink) !important; margin:0 !important;}
.stTabs button[role="tab"]:hover{transform:translate(-1px,-1px); box-shadow:4px 4px 0 var(--ink);}
.stTabs button[role="tab"][aria-selected="true"]{background:var(--yellow) !important; box-shadow:5px 5px 0 var(--ink); transform:translate(-1px,-1px);}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"]{display:none !important; height:0 !important; background:transparent !important;}
.stTabs [data-baseweb="tab-panel"]{padding-top:.6rem !important;}

/* ---------- Kartu form ---------- */
[class*="st-key-card"]{background:#fff; border:var(--bw) solid var(--ink); border-radius:18px; padding:1.5rem 1.7rem 1.7rem; box-shadow:7px 7px 0 var(--ink);}
.ct{font-family:'Space Grotesk',sans-serif; font-size:1.45rem; font-weight:700; color:var(--ink);}
.cd{color:#3d4263; font-size:.95rem; margin:.25rem 0 1.1rem; line-height:1.55;}
.role{display:inline-block; font-size:.72rem; font-weight:700; padding:.15rem .7rem; border:2.5px solid var(--ink); border-radius:999px; margin-left:.6rem; vertical-align:middle; color:var(--ink);}
.role.pub{background:var(--sky);} .role.auth{background:var(--pink);} .role.mhs{background:var(--yellow);}

/* ---------- Input (satu garis tebal, tidak dobel) ---------- */
.stApp [data-baseweb="input"], .stApp [data-baseweb="base-input"], .stApp [data-baseweb="textarea"]{background:#fff !important; border-radius:12px !important;}
.stApp [data-baseweb="input"]{border:var(--bw) solid var(--ink) !important; box-shadow:3px 3px 0 var(--ink);}
.stApp [data-baseweb="base-input"]{border:none !important;}
.stApp [data-baseweb="input"]:focus-within{border-color:var(--blue) !important; box-shadow:3px 3px 0 var(--blue);}
.stApp input, .stApp textarea{color:var(--ink) !important; -webkit-text-fill-color:var(--ink) !important; background:#fff !important; font-weight:500;}
.stApp input::placeholder, .stApp textarea::placeholder{color:#8a8fa8 !important; -webkit-text-fill-color:#8a8fa8 !important; opacity:1;}
[data-testid="stNumberInput"] button{background:#fff !important; color:var(--ink) !important; border-left:2px solid var(--ink) !important;}
[data-testid="stNumberInput"] button svg{fill:var(--ink) !important;}

/* ---------- Dropdown ---------- */
[data-baseweb="select"] > div{background:#fff !important; border:var(--bw) solid var(--ink) !important; border-radius:12px !important; min-height:46px; box-shadow:3px 3px 0 var(--ink);}
[data-baseweb="select"] > div *{background-color:transparent !important; color:var(--ink) !important;}
[data-baseweb="select"] svg{fill:var(--ink) !important;}
[data-baseweb="popover"] [data-baseweb="menu"], [data-baseweb="popover"] ul{background:#fff !important; border:var(--bw) solid var(--ink); border-radius:12px;}
[data-baseweb="popover"] li, [data-baseweb="popover"] li *{color:var(--ink) !important; background:transparent;}
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"]{background:var(--yellow) !important;}

/* ---------- Upload file ---------- */
[data-testid="stFileUploaderDropzone"]{border:var(--bw) dashed var(--ink); background:#f4f6ff; border-radius:14px;}
[data-testid="stFileUploaderDropzone"] *{color:var(--ink);}
[data-testid="stFileUploaderDropzoneInstructions"] *{color:var(--muted) !important;}
[data-testid="stFileUploaderDropzone"] button{background:#fff !important; border:2.5px solid var(--ink) !important; border-radius:10px !important; box-shadow:2px 2px 0 var(--ink);}
[data-testid="stFileUploaderFile"], [data-testid="stFileUploaderFile"] *{color:var(--ink) !important;}

/* ---------- Tombol ---------- */
.stButton button{border-radius:12px; padding:.7rem 1.6rem; border:var(--bw) solid var(--ink); background:#fff;
  box-shadow:var(--sh); transition:transform .1s ease, box-shadow .1s ease;}
.stButton button p{font-family:'Space Grotesk',sans-serif !important; font-weight:700 !important; font-size:1.05rem !important; margin:0 !important; color:var(--ink) !important;}
.stButton button[kind="primary"], .stButton button[data-testid="stBaseButton-primary"]{background:var(--blue) !important;}
.stButton button[kind="primary"] p, .stButton button[data-testid="stBaseButton-primary"] p{color:#fff !important;}
.stButton button:hover{transform:translate(3px,3px); box-shadow:2px 2px 0 var(--ink) !important; border-color:var(--ink) !important;}
.stButton button:focus-visible{outline:3px solid var(--pink); outline-offset:3px;}

/* ---------- Notifikasi ---------- */
[data-testid="stAlert"]{background:#fff4c2 !important; border:var(--bw) solid var(--ink); border-radius:14px; box-shadow:3px 3px 0 var(--ink);}
[data-testid="stAlert"] *{color:var(--ink) !important;}

.hashrow{background:#f4f6ff; border:2.5px dashed var(--ink); border-radius:12px; padding:.65rem .85rem; margin-top:.8rem; display:flex; gap:.7rem; align-items:flex-start;}
.hashrow b{font-size:.78rem; white-space:nowrap; color:var(--ink);}
.hashrow code{font-size:.72rem; word-break:break-all; background:transparent !important; color:var(--ink) !important; border:none !important; padding:0 !important;}

/* ---------- Kartu hasil verifikasi ---------- */
.idcard{position:relative; background:#fff; border:var(--bw) solid var(--ink); border-radius:20px; margin:1.4rem 0; overflow:hidden; box-shadow:8px 8px 0 var(--ink);}
.idcard .bar{display:flex; justify-content:space-between; gap:1rem; background:var(--blue); color:#fff; padding:.7rem 1.3rem;
  border-bottom:var(--bw) solid var(--ink); font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:.82rem; letter-spacing:.1em;}
.idcard.revoked .bar{background:var(--coral);} .idcard.unknown .bar{background:var(--yellow); color:var(--ink);}
.idcard .main{display:flex; gap:1.3rem; padding:1.4rem 1.5rem .8rem; align-items:center; flex-wrap:wrap;}
.idcard .ph{flex:0 0 96px; width:96px; height:112px; font-size:2.6rem;}
.idcard .info{flex:1 1 260px;}
.idcard .st{font-weight:700; font-size:.85rem; color:var(--muted); margin-bottom:.15rem;}
.idcard .nm{font-family:'Space Grotesk',sans-serif; font-size:2rem; font-weight:700; line-height:1.1; margin-bottom:.2rem; color:var(--ink);}
.idcard .nimx{font-weight:700; color:var(--blue);} .idcard.revoked .nimx{color:var(--coral);}
.idcard .ket{color:#3d4263; line-height:1.5;}
.idcard .stamp{flex:0 0 auto; border:5px double var(--blue); color:var(--blue); border-radius:14px; padding:.35rem 1rem;
  font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:1.7rem; transform:rotate(-9deg); text-align:center; line-height:1.1;}
.idcard .stamp small{display:block; font-size:.62rem; letter-spacing:.14em;}
.idcard.revoked .stamp{border-color:var(--coral); color:var(--coral);}
.idcard.unknown .stamp{border-color:#b58a00; color:#8a6800;}
.idcard .grid{display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:.9rem 1.4rem; padding:1rem 1.5rem; border-top:var(--bw) dashed var(--ink); margin-top:.6rem;}
.idcard .grid span{display:block; font-size:.72rem; font-weight:700; color:var(--muted); text-transform:uppercase; letter-spacing:.06em;}
.idcard .grid div{font-weight:700; word-break:break-word; color:var(--ink);}
.idcard .mono{font-family:ui-monospace,Menlo,Consolas,monospace; font-size:.74rem; font-weight:500;}
.idcard .barcode{margin:0 1.5rem;}
.idcard .foot{padding:.5rem 1.5rem 1.1rem; font-size:.7rem; color:var(--muted); word-break:break-all;}

.slip{background:var(--yellow); border:var(--bw) solid var(--ink); border-radius:14px; padding:1rem 1.2rem; margin-top:1rem; box-shadow:var(--sh);}
.slip b{display:block; font-family:'Space Grotesk',sans-serif; font-size:1.05rem; margin-bottom:.3rem; color:var(--ink);}
.slip code{font-size:.76rem; word-break:break-all; background:#fff !important; color:var(--ink) !important; border:2px solid var(--ink); border-radius:6px; padding:.1rem .35rem;}

.chk{display:flex; gap:.9rem; padding:.85rem 0; border-bottom:var(--bw) dashed #d4d8ee;}
.chk:last-child{border-bottom:none;}
.chk b{color:var(--ink);}
.chk code{background:var(--ink) !important; color:#fff !important; border-radius:6px; padding:.1rem .4rem;}
.chk .n{flex:0 0 36px; height:36px; border-radius:10px; border:var(--bw) solid var(--ink); background:var(--yellow);
  display:flex; align-items:center; justify-content:center; font-family:'Space Grotesk',sans-serif; font-weight:700; color:var(--ink);}
.chk.done .n{background:var(--blue); color:#fff;}

@media (max-width:1280px){ .hero{grid-template-columns:1fr;} .mini-id{max-width:360px; margin:.4rem 0 .8rem 1rem;} }
@media (max-width:760px){ .hero h1{font-size:2.3rem;} .mini-id{display:none;} .idcard .nm{font-size:1.6rem;} .idcard .stamp{font-size:1.3rem;} }
@media (prefers-reduced-motion:reduce){ .stButton button, .stTabs button[role="tab"]{transition:none;} }

/* ---------- Pilihan peran (radio) ---------- */
[data-testid="stSidebar"] [role="radiogroup"]{gap:.55rem !important;}
[data-testid="stSidebar"] [role="radiogroup"] label{background:#fff; border:2.5px solid var(--ink); border-radius:12px; padding:.55rem .85rem; margin:0; width:100%;
  box-shadow:3px 3px 0 var(--ink); cursor:pointer;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked){background:var(--pink);}
[data-testid="stSidebar"] [role="radiogroup"] label p{font-weight:700; font-size:.92rem; margin:0;}

/* ---------- Perbaikan tab & input (tahan beda versi Streamlit) ---------- */
div:has(> [role="tablist"]){overflow:visible !important;}
[role="tablist"]{gap:.7rem !important; flex-wrap:wrap; overflow:visible !important; padding:.4rem .4rem 1rem !important;
  border-bottom:none !important; background:transparent !important;}
[role="tablist"] > div:empty, [data-baseweb="tab-highlight"], [data-baseweb="tab-border"]{display:none !important; height:0 !important;}
button[role="tab"]{height:48px !important; padding:0 1.25rem !important; margin:0 !important; border:var(--bw) solid var(--ink) !important;
  border-radius:999px !important; background:#fff !important; box-shadow:3px 3px 0 var(--ink); transition:transform .1s ease, box-shadow .1s ease;}
button[role="tab"] p{font-family:'Space Grotesk',sans-serif !important; font-weight:700 !important; font-size:1rem !important; color:var(--ink) !important; margin:0 !important;}
button[role="tab"]:hover{transform:translate(-1px,-1px); box-shadow:4px 4px 0 var(--ink);}
button[role="tab"][aria-selected="true"]{background:var(--yellow) !important; box-shadow:5px 5px 0 var(--ink); transform:translate(-1px,-1px);}
[data-testid="stTextInputRootElement"], [data-testid="stNumberInputContainer"]{border:var(--bw) solid var(--ink) !important; border-radius:12px !important;
  background:#fff !important; box-shadow:3px 3px 0 var(--ink); overflow:hidden;}
[data-testid="stTextInputRootElement"]:focus-within, [data-testid="stNumberInputContainer"]:focus-within{border-color:var(--blue) !important; box-shadow:3px 3px 0 var(--blue);}
[data-testid="stTextInputRootElement"] > div, [data-testid="stTextInputRootElement"] > div > div,
[data-testid="stNumberInputContainer"] > div, [data-testid="stNumberInputContainer"] > div > div{border:none !important; box-shadow:none !important; background:transparent !important;}

/* ---------- Dashboard ---------- */
.stats{display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:1.1rem; margin:1rem 0 1.6rem;}
.stat{border:var(--bw) solid var(--ink); border-radius:16px; padding:1rem 1.2rem; box-shadow:var(--sh);}
.stat:nth-child(1){background:var(--yellow);} .stat:nth-child(2){background:var(--pink);}
.stat:nth-child(3){background:var(--sky);} .stat:nth-child(4){background:#fff;} .stat:nth-child(5){background:var(--yellow);}
.stat .v{font-family:'Space Grotesk',sans-serif; font-size:2.6rem; font-weight:700; line-height:1.1; color:var(--ink);}
.stat .l{font-weight:700; color:var(--ink);} .stat small{color:#2d3150; font-weight:500;}
[data-testid="stDataFrame"]{border:var(--bw) solid var(--ink); border-radius:12px; overflow:hidden;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# Buat .streamlit/config.toml otomatis (tema terang) kalau belum ada
_CFG = Path(".streamlit/config.toml")
if not _CFG.exists():
    try:
        _CFG.parent.mkdir(exist_ok=True)
        _CFG.write_text(
            '[theme]\nbase = "light"\nprimaryColor = "#3b5bff"\nbackgroundColor = "#fffdf6"\n'
            'secondaryBackgroundColor = "#ffffff"\ntextColor = "#111322"\nfont = "sans serif"\n\n'
            '[server]\nheadless = true\n',
            encoding="utf-8",
        )
        st.warning("File tema dibuat otomatis di .streamlit/config.toml. Hentikan Streamlit (Ctrl+C), lalu jalankan lagi `streamlit run app.py` supaya warnanya rapi.")
    except Exception:
        pass


# =========================================================
# HELPER
# =========================================================
def esc(x) -> str:
    return html.escape(str(x))


def hash_file(file) -> bytes:
    return hashlib.sha256(file.getvalue()).digest()


def _bersihkan(teks: str) -> str:
    """Hapus URL RPC (bisa memuat API key) dari pesan error sebelum ditampilkan."""
    rpc = globals().get("RPC_URL", "")
    if rpc:
        teks = teks.replace(rpc, "[RPC]")
        u = urlparse(rpc)
        for bagian in (u.path.strip("/"), u.path.rstrip("/").split("/")[-1], u.query):
            if len(bagian) >= 8:
                teks = teks.replace(bagian, "***")
    return teks


def rapikan_error(e: Exception) -> str:
    pesan = _bersihkan(str(e))
    for kunci in ("reverted with reason string", "revert"):
        if kunci in pesan:
            pesan = pesan.split(kunci, 1)[1]
            break
    return pesan.strip(" :'\"")[:300] or "Transaksi ditolak oleh kontrak."


def judul_kartu(judul: str, deskripsi: str, peran_label: str, kelas: str):
    st.markdown(
        f'<div class="ct">{judul}<span class="role {kelas}">{peran_label}</span></div>'
        f'<div class="cd">{deskripsi}</div>',
        unsafe_allow_html=True,
    )


def baris_hash(h: bytes):
    st.markdown(
        f'<div class="hashrow"><b>🔐 Sidik jari SHA-256</b><code>{h.hex()}</code></div>',
        unsafe_allow_html=True,
    )


def _cfg(nama: str, bawaan: str = "") -> str:
    """Pengaturan: Streamlit Secrets (di cloud) -> variabel lingkungan -> nilai bawaan (jaringan lokal)."""
    try:
        if nama in st.secrets:
            return str(st.secrets[nama]).strip()
    except Exception:
        pass
    return (os.environ.get(nama) or bawaan).strip()


def _baca_file_deployment() -> dict:
    try:
        return json.loads(Path("deployment.json").read_text(encoding="utf-8"))
    except Exception:
        return {}


def baca_deployment() -> str:
    """Alamat kontrak: CONTRACT_ADDRESS di Secrets (cloud), atau deployment.json (ditulis scripts/deploy.js, lokal)."""
    dari_secret = _cfg("CONTRACT_ADDRESS")
    if dari_secret:
        return dari_secret
    return str(_baca_file_deployment().get("address", "")).strip()


PERAN_PERUSAHAAN = "🏢 Perusahaan / Umum"
PERAN_MAHASISWA = "🎒 Mahasiswa"
PERAN_KAMPUS = "🏛️ Kampus (Authority)"
PERAN_DASHBOARD = "📊 Dashboard"

INFO_PERAN = {
    PERAN_DASHBOARD: dict(
        sticker="📊 Statistik platform",
        h1='Sudah berapa ijazah <mark>tercatat</mark> <span class="blue">di sini</span>?',
        p="Angka di halaman ini dibaca langsung dari smart contract, jadi bisa dipakai sebagai bukti "
          "berapa banyak ijazah yang pernah didaftarkan lewat aplikasi ini.",
        langkah=[],
    ),
    PERAN_PERUSAHAAN: dict(
        sticker="🏢 Untuk HR &amp; perusahaan",
        h1='Ijazah pelamar <mark>asli</mark>? Pastikan dalam <span class="blue">10 detik</span>.',
        p="Tanpa daftar, tanpa wallet. Unggah PDF ijazah dan masukkan nomor ijazahnya, "
          "hasilnya langsung muncul lengkap dengan bukti verifikasi yang bisa diunduh.",
        langkah=[("Minta berkas", "PDF + nomor ijazah dari pelamar"),
                 ("Unggah", "Di tab Verifikasi"),
                 ("Lihat hasil", "Asli, dicabut, atau tidak cocok"),
                 ("Simpan bukti", "Unduh bukti verifikasi")],
    ),
    PERAN_MAHASISWA: dict(
        sticker="🎒 Untuk mahasiswa &amp; alumni",
        h1='Ijazahmu, <mark>kamu</mark> yang pegang. Buktikan <span class="blue">kapan saja</span>.',
        p="Klaim ijazahmu dengan wallet yang didaftarkan kampus, lalu bagikan tautan atau QR code "
          "ke perusahaan supaya mereka bisa mengecek sendiri.",
        langkah=[("Klaim", "Pakai wallet yang terdaftar"),
                 ("Bagikan", "Tautan atau QR code"),
                 ("Dicek HR", "Perusahaan verifikasi sendiri")],
    ),
    PERAN_KAMPUS: dict(
        sticker="🏛️ Untuk admin kampus",
        h1='Terbitkan ijazah yang <mark>tak bisa</mark> <span class="blue">dipalsukan</span>.',
        p="Daftarkan mahasiswa, terbitkan ijazah dengan sidik jari PDF-nya, "
          "dan cabut kalau ada masalah. Semua tercatat permanen di blockchain.",
        langkah=[("Registrasi", "Daftarkan mahasiswa"),
                 ("Terbitkan", "Hash PDF dicatat on-chain"),
                 ("Cabut", "Kalau ijazah bermasalah")],
    ),
}


def pakai_alamat_deploy():
    st.session_state["alamat_kontrak"] = baca_deployment()


# =========================================================
# METAMASK: jembatan Python <-> browser
# =========================================================
def _int(x, bawaan=0):
    try:
        return int(str(x).strip())
    except (ValueError, TypeError):
        return bawaan


# Nama Secrets mengikuti modul praktikum: SEPOLIA_RPC_URL + CONTRACT_ADDRESS (RPC_URL juga diterima)
CHAIN_ID = _int(_cfg("CHAIN_ID", "11155111" if _cfg("SEPOLIA_RPC_URL") else "31337"), 31337)
CHAIN_HEX = hex(CHAIN_ID)
CHAIN_NAMA = _cfg("CHAIN_NAMA", "Sepolia" if CHAIN_ID == 11155111 else "Hardhat Local")
_DIR_KOMPONEN = Path(__file__).parent / "komponen_metamask"
if not (_DIR_KOMPONEN / "index.html").exists():
    st.error("Folder komponen_metamask/ (berisi index.html) tidak ditemukan. Letakkan di folder yang sama dengan app_metamask.py.")
    st.stop()
_komponen = components.declare_component("metamask_bridge", path=str(_DIR_KOMPONEN))

PESAN_ERROR = {
    "HanyaOwner": "Hanya owner kontrak yang boleh melakukan ini.",
    "HanyaAuthority": "Akun MetaMask ini bukan authority (kampus).",
    "BukanPemilikIjazah": "Akun MetaMask ini bukan pemilik ijazah (bukan wallet yang didaftarkan kampus).",
    "AlamatTidakValid": "Alamat wallet tidak valid.",
    "InputKosong": "Ada isian yang masih kosong.",
    "FormatIpkTidakValid": "Format IPK tidak valid (contoh 3.85).",
    "HashTidakValid": "Hash dokumen tidak valid.",
    "MahasiswaSudahTerdaftar": "NIM ini sudah terdaftar.",
    "MahasiswaTidakAda": "NIM belum diregistrasi.",
    "MahasiswaSudahLulus": "Mahasiswa ini sudah punya ijazah.",
    "IjazahSudahAda": "Nomor ijazah sudah dipakai.",
    "IjazahTidakAda": "Nomor ijazah tidak ditemukan.",
    "IjazahSudahDiklaim": "Ijazah ini sudah diklaim.",
    "IjazahSudahDicabut": "Ijazah ini sudah dicabut.",
    "DokumenSudahTerdaftar": "File PDF ini sudah pernah didaftarkan.",
}


# =========================================================
# KONEKSI
# =========================================================
try:
    from web3 import Web3
except Exception as e:
    st.error(f"Library web3 belum terpasang: {e}")
    st.code('python -m pip install "streamlit>=1.50" "web3>=7.0"')
    st.stop()

# RPC_URL dipakai SERVER saja dan boleh memuat API key (simpan di Secrets, jangan di kode).
RPC_URL = _cfg("RPC_URL") or _cfg("SEPOLIA_RPC_URL") or "http://127.0.0.1:8545"
LOKAL = urlparse(RPC_URL).hostname in ("127.0.0.1", "localhost")
# RPC untuk BROWSER (MetaMask) harus publik tanpa API key, karena dikirim ke setiap pengunjung.
_RPC_PUBLIK = {11155111: "https://ethereum-sepolia-rpc.publicnode.com"}
RPC_BROWSER = _cfg("RPC_BROWSER") or _RPC_PUBLIK.get(CHAIN_ID) or (RPC_URL if LOKAL else "")
_u = urlparse(RPC_URL)
RPC_TAMPIL = f"{_u.scheme}://{_u.netloc}"          # hanya host, tanpa path/query yang bisa berisi API key
_EXPLORER_BAWAAN = {11155111: "https://sepolia.etherscan.io/tx/"}
EXPLORER_TX = _cfg("EXPLORER_TX") or _EXPLORER_BAWAAN.get(CHAIN_ID, "")
DEPLOY_BLOCK = _int(_cfg("DEPLOY_BLOCK") or _baca_file_deployment().get("deployBlock", 0))
LOG_CHUNK = _int(_cfg("LOG_CHUNK", "0" if LOKAL else "2000"))   # 0 = satu permintaan
TIMEOUT_TX = 60 if LOKAL else 240
_ABI_KANDIDAT = [
    Path(__file__).parent / "abi" / "ValiditasIjazah.json",
    Path("artifacts/contracts/ValiditasIjazah.sol/ValiditasIjazah.json"),
]
ABI_PATH = next((p for p in _ABI_KANDIDAT if p.exists()), _ABI_KANDIDAT[0])

w3 = Web3(Web3.HTTPProvider(RPC_URL, request_kwargs={"timeout": 5 if LOKAL else 20}))
try:
    terhubung = w3.is_connected()
except Exception:
    terhubung = False

# nilai awal: peran Perusahaan (pintu masuk publik), alamat kontrak dari deployment.json
alamat_deploy = baca_deployment()
if "peran" not in st.session_state:
    st.session_state["peran"] = PERAN_PERUSAHAAN
if "alamat_kontrak" not in st.session_state:
    st.session_state["alamat_kontrak"] = alamat_deploy

akun, chain_ok = None, False

# =========================================================
# SIDEBAR
# =========================================================
with st.sidebar:
    st.markdown(
        '<div class="crest"><div class="emb">🎓</div>'
        '<div><div class="t">CekIjazah</div><div class="s">Anti ijazah palsu</div></div></div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="side-h">Masuk sebagai</div>', unsafe_allow_html=True)
    peran = st.radio(
        "Masuk sebagai",
        [PERAN_PERUSAHAAN, PERAN_MAHASISWA, PERAN_KAMPUS, PERAN_DASHBOARD],
        key="peran",
        label_visibility="collapsed",
    )

    st.markdown('<div class="side-h">Jaringan</div>', unsafe_allow_html=True)
    if terhubung:
        st.markdown('<span class="status"><i></i>Terhubung</span>', unsafe_allow_html=True)
        st.markdown(f'<div class="cap">{esc(RPC_TAMPIL)}</div>', unsafe_allow_html=True)

        st.markdown('<div class="side-h">Dompet MetaMask</div>', unsafe_allow_html=True)
        wallet = _komponen(mode="connect", chain_hex=CHAIN_HEX, chain_nama=CHAIN_NAMA,
                           rpc=RPC_BROWSER, key="mm_connect", default=None)
        if wallet and wallet.get("address"):
            akun = Web3.to_checksum_address(wallet["address"])
            chain_ok = wallet.get("chainId") == CHAIN_ID
            try:
                st.session_state["mm_akun_list"] = [Web3.to_checksum_address(x) for x in (wallet.get("accounts") or [wallet["address"]])]
            except Exception:
                st.session_state["mm_akun_list"] = [akun]
            saldo = w3.from_wei(w3.eth.get_balance(akun), "ether")
            st.markdown(f'<div class="addr">{akun}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="cap">Saldo: <b>{float(saldo):,.4f} ETH</b></div>', unsafe_allow_html=True)
            if not chain_ok:
                st.warning(f"MetaMask belum di jaringan {CHAIN_NAMA} (Chain ID {CHAIN_ID}).")
        else:
            st.markdown('<div class="cap">Hubungkan MetaMask, lalu pilih akun sesuai peran: '
                        'authority (kampus), mahasiswa, atau perusahaan.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="status bad"><i></i>Belum terhubung</span>', unsafe_allow_html=True)

    st.markdown('<div class="side-h">Smart contract</div>', unsafe_allow_html=True)
    alamat_kontrak = st.text_input(
        "Alamat kontrak hasil deploy",
        key="alamat_kontrak",
        placeholder="0x...",
        label_visibility="collapsed",
    ).strip()
    if alamat_deploy and alamat_kontrak.lower() != alamat_deploy.lower():
        st.button("🔄 Pakai alamat dari deployment.json", on_click=pakai_alamat_deploy)
    elif alamat_deploy:
        st.markdown('<div class="cap">✓ Sama dengan <code>deployment.json</code></div>', unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="cap">Alamat didapat dari <code>npx hardhat run scripts/deploy.js --network localhost</code></div>',
            unsafe_allow_html=True,
        )

# =========================================================
# HERO + LANGKAH (menyesuaikan peran)
# =========================================================
info = INFO_PERAN[peran]
langkah_html = "".join(
    f'<div class="note"><span class="no">{i}</span><b>{esc(j)}</b><small>{esc(k)}</small></div>'
    for i, (j, k) in enumerate(info["langkah"], 1)
)
steps_html = f'<div class="steps">{langkah_html}</div>' if langkah_html else ""
st.markdown(
    f"""
<div class="hero">
  <div>
    <div class="sticker">{info["sticker"]}</div>
    <h1>{info["h1"]}</h1>
    <p>{info["p"]}</p>
  </div>
  <div class="mini-id">
    <div class="bar">KARTU MAHASISWA</div>
    <div class="body"><div class="ph">🎓</div>
      <div><b>NAMA MAHASISWA</b><small>NIM 2021•••••••</small><div class="code"></div></div></div>
    <div class="stamp">VERIFIED</div>
    <div style="height:2.6rem"></div>
  </div>
</div>
{steps_html}
""",
    unsafe_allow_html=True,
)
if terhubung:
    st.markdown(
        f'<div class="live"><span class="chip">Chain ID {w3.eth.chain_id}</span>'
        f'<span class="chip">Block terbaru #{w3.eth.block_number}</span>'
        f'<span class="chip">{esc(RPC_TAMPIL)}</span></div>',
        unsafe_allow_html=True,
    )
else:
    st.write("")


# =========================================================
# CEK KESIAPAN
# =========================================================
def panduan(langkah):
    baris = ""
    for i, (selesai, judul, ket) in enumerate(langkah, 1):
        baris += (
            f'<div class="chk {"done" if selesai else ""}"><div class="n">{"✓" if selesai else i}</div>'
            f"<div><b>{judul}</b><br><span style='color:#3d4263'>{ket}</span></div></div>"
        )
    with st.container(key="card_setup"):
        st.markdown(
            '<div class="ct">Siap-siap dulu, bentar aja 🚀</div>'
            '<div class="cd">Selesaikan langkah ini supaya fitur ijazah bisa dipakai.</div>',
            unsafe_allow_html=True,
        )
        st.markdown(baris, unsafe_allow_html=True)
    st.stop()


abi_ada = ABI_PATH.exists()
alamat_valid = bool(alamat_kontrak) and Web3.is_address(alamat_kontrak)
kontrak_ada = False
if terhubung and alamat_valid:
    try:
        kontrak_ada = len(w3.eth.get_code(Web3.to_checksum_address(alamat_kontrak))) > 0
    except Exception:
        kontrak_ada = False

if not (terhubung and abi_ada and alamat_valid and kontrak_ada):
    panduan(
        [
            (terhubung, "Nyalakan blockchain lokal" if LOKAL else "Hubungkan ke jaringan blockchain",
             "Jalankan <code>npx hardhat node</code> di terminal lain, lalu refresh halaman ini." if LOKAL else
             "Periksa <code>RPC_URL</code> dan <code>CHAIN_ID</code> di Streamlit Secrets (Manage app, Settings, Secrets), lalu reboot app."),
            (abi_ada, "Compile smart contract" if LOKAL else "Berkas ABI kontrak",
             "Jalankan <code>npx hardhat compile</code> di folder proyek ini." if LOKAL else
             "Pastikan <code>abi/ValiditasIjazah.json</code> ada di repo GitHub."),
            (alamat_valid and kontrak_ada, "Masukkan alamat kontrak",
             "Setelah <code>hardhat node</code> di-restart, deploy ulang lalu klik tombol "
             "<b>Pakai alamat dari deployment.json</b> di sidebar." if LOKAL else
             "Isi <code>CONTRACT_ADDRESS</code> di Streamlit Secrets dengan alamat hasil deploy ke jaringan ini."),
        ]
    )

abi = json.loads(ABI_PATH.read_text(encoding="utf-8"))["abi"]
alamat_cs = Web3.to_checksum_address(alamat_kontrak)
kontrak = w3.eth.contract(address=alamat_cs, abi=abi)

FUNGSI_ADA = {i.get("name") for i in abi if i.get("type") == "function"}


def jelaskan_error(e: Exception) -> str:
    """Terjemahkan error kontrak (custom error) menjadi kalimat yang mudah dipahami."""
    pesan = _bersihkan(str(e))
    for item in abi:
        if item.get("type") != "error":
            continue
        tanda = f"{item['name']}({','.join(i['type'] for i in item.get('inputs', []))})"
        sel = Web3.keccak(text=tanda).hex()
        sel = sel[2:] if sel.startswith("0x") else sel
        if sel[:8] in pesan.lower() or item["name"] in pesan:
            return PESAN_ERROR.get(item["name"], item["name"])
    return rapikan_error(e)


def minta_tanda_tangan(fungsi, aksi: str):
    """Siapkan transaksi, lalu minta MetaMask menandatangani (muncul pop-up konfirmasi)."""
    if not akun:
        st.warning("Hubungkan MetaMask dulu lewat tombol di sidebar.")
        return
    if not chain_ok:
        st.warning(f"MetaMask harus berada di jaringan {CHAIN_NAMA} (Chain ID {CHAIN_ID}).")
        return
    try:  # kalau kontrak akan menolak, ketahuan di sini (sebelum pop-up muncul)
        gas = fungsi.estimate_gas({"from": akun})
        tx = fungsi.build_transaction({"from": akun, "gas": int(gas * 1.3) + 25000})
    except Exception as e:
        st.error(f"Ditolak sebelum dikirim ke MetaMask: {jelaskan_error(e)}")
        return
    try:   # akun tanpa ETH untuk gas = penyebab umum "Network fee" merah di MetaMask
        harga = int(tx.get("maxFeePerGas") or tx.get("gasPrice") or 0)
        if harga and w3.eth.get_balance(akun) < tx["gas"] * harga:
            st.warning(
                f"Saldo akun {akun[:8]}…{akun[-6:]} tidak cukup untuk biaya gas di {CHAIN_NAMA}. "
                + ("Minta ETH testnet dari faucet Sepolia ke alamat ini (atau kirim sedikit dari akun lain), lalu coba lagi."
                   if not LOKAL else "Pilih akun lain yang punya saldo.")
            )
            return
    except Exception:
        pass
    st.session_state["tx_hasil"] = None
    data_tx = {"from": akun, "to": tx["to"], "data": tx["data"], "gas": hex(tx["gas"]), "value": "0x0"}
    # kirim biaya gas secara eksplisit supaya MetaMask tidak bergantung pada estimasinya sendiri
    if tx.get("maxFeePerGas"):
        data_tx["maxFeePerGas"] = hex(int(tx["maxFeePerGas"]))
        data_tx["maxPriorityFeePerGas"] = hex(int(tx.get("maxPriorityFeePerGas", 0)))
    elif tx.get("gasPrice"):
        data_tx["gasPrice"] = hex(int(tx["gasPrice"]))
    st.session_state["tx_pending"] = {"id": uuid.uuid4().hex, "aksi": aksi, "tx": data_tx}
    st.rerun()


@st.dialog("Hasil transaksi")
def tampilkan_hasil_tx(h: dict):
    """Jendela pop-up sekali tampil: tutup dengan tombol X / Esc / klik di luar, tidak muncul lagi setelahnya."""
    if h["status"] == "berhasil":
        st.markdown(
            f'<div class="slip"><b>🎉 {esc(h["aksi"])}: berhasil dicatat di blockchain</b>'
            f'Block #{h["block"]} • gas {h["gas"]} • ditandatangani {esc(h["dari"][:8])}…{esc(h["dari"][-6:])}</div>',
            unsafe_allow_html=True,
        )
        st.caption("Transaction hash (klik ikon salin di kanan atas kotak):")
        st.code(h["hash"], language="text")
        if EXPLORER_TX:
            st.link_button("Lihat di block explorer", EXPLORER_TX + h["hash"])
        st.caption("Transaksi ini tercatat di menu Dashboard, bagian Jejak transaksi.")
    elif h["status"] == "dibatalkan":
        st.warning(f"{h['aksi']}: {h['pesan']}")
    else:
        st.error(f"{h['aksi']}: transaksi gagal. {h.get('pesan', '')}")
    st.caption("Tutup jendela ini dengan tombol X di pojok kanan atas atau tekan Esc.")


def tampilkan_antrian_tx():
    p = st.session_state.get("tx_pending")
    if not p:
        h = st.session_state.pop("tx_hasil", None)   # tampil sekali saja, tidak menempel di halaman
        if h:
            tampilkan_hasil_tx(h)
        return
    with st.container(key="card_antrian"):
        judul_kartu("Menunggu tanda tangan MetaMask",
                    f"{esc(p['aksi'])}. Cek pop-up MetaMask lalu tekan <b>Konfirmasi</b>.", "MetaMask", "mhs")
        hasil = _komponen(mode="tx", tx=p["tx"], trigger_id=p["id"], chain_hex=CHAIN_HEX, kontrak=alamat_cs,
                          chain_nama=CHAIN_NAMA, rpc=RPC_BROWSER, key="mm_tx_" + p["id"], default=None)
        if st.button("Batalkan permintaan", key="batal_" + p["id"]):
            st.session_state.pop("tx_pending", None)
            st.rerun()
    if hasil and hasil.get("id") == p["id"]:
        st.session_state.pop("tx_pending", None)
        if hasil.get("error"):
            batal = hasil.get("code") == 4001
            st.session_state["tx_hasil"] = dict(
                status="dibatalkan" if batal else "gagal", aksi=p["aksi"],
                pesan="Transaksi dibatalkan di MetaMask." if batal else _bersihkan(str(hasil["error"])))
        else:
            try:
                with st.spinner("⏳ Menunggu konfirmasi block..."):
                    rc = w3.eth.wait_for_transaction_receipt(hasil["hash"], timeout=TIMEOUT_TX)
                st.session_state["tx_hasil"] = dict(
                    status="berhasil" if rc["status"] == 1 else "gagal", aksi=p["aksi"], hash=hasil["hash"],
                    block=rc["blockNumber"], gas=rc["gasUsed"], dari=p["tx"]["from"], pesan="")
            except Exception as e:
                st.session_state["tx_hasil"] = dict(status="gagal", aksi=p["aksi"], pesan=_bersihkan(str(e))[:200])
        st.rerun()


tampilkan_antrian_tx()


# =========================================================
# DATA DARI SMART CONTRACT + TAUTAN
# =========================================================
def ip_lokal() -> str:
    """Alamat IP laptop di jaringan Wi-Fi (supaya QR bisa discan dari HP)."""
    try:
        sk = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sk.connect(("8.8.8.8", 80))
        ip = sk.getsockname()[0]
        sk.close()
        return ip
    except Exception:
        return "localhost"


_TOPIK_EVENT = {}
for _it in abi:
    if _it.get("type") == "event":
        _TOPIK_EVENT[bytes(w3.keccak(text=f'{_it["name"]}({",".join(x["type"] for x in _it["inputs"])})'))] = _it["name"]

# RPC publik (tanpa API key) sebagai cadangan membaca log: RPC gratis sering membatasi rentang block untuk eth_getLogs
w3_cadangan = None
if not LOKAL and RPC_BROWSER and RPC_BROWSER != RPC_URL:
    try:
        w3_cadangan = Web3(Web3.HTTPProvider(RPC_BROWSER, request_kwargs={"timeout": 20}))
    except Exception:
        w3_cadangan = None


def _log_rentang(prov, ukuran: int, dari: int, akhir: int):
    """Ambil semua log milik kontrak (satu permintaan per potongan, semua jenis event sekaligus)."""
    if akhir < dari:
        return []
    if not ukuran:
        return list(prov.eth.get_logs({"address": alamat_cs, "fromBlock": dari, "toBlock": akhir}))
    hasil = []
    for a in range(dari, akhir + 1, ukuran):
        hasil += prov.eth.get_logs({"address": alamat_cs, "fromBlock": a, "toBlock": min(a + ukuran - 1, akhir)})
    return hasil


@st.cache_data(ttl=15, show_spinner=False)
def _log_semua(alamat: str, dari: int, akhir: int):
    """Coba beberapa cara sampai ada yang berhasil: RPC utama (rentang penuh / potongan kecil), lalu RPC publik."""
    cara = [(w3, LOG_CHUNK)]
    if not LOKAL:
        cara += [(w3, 0), (w3, 2000), (w3, 10)]
        if w3_cadangan is not None:
            cara += [(w3_cadangan, 0), (w3_cadangan, 2000)]
    galat, dicoba = None, set()
    for prov, ukuran in cara:
        kunci = (id(prov), ukuran)
        if kunci in dicoba:
            continue
        dicoba.add(kunci)
        if ukuran and (akhir - dari) // ukuran > 600:   # terlalu banyak permintaan kecil
            continue
        try:
            mentah = _log_rentang(prov, ukuran, dari, akhir)
            break
        except Exception as e:
            galat = e
    else:
        raise RuntimeError(_bersihkan(str(galat))[:200] if galat else "tidak ada cara membaca log")
    hasil = []
    for lg in mentah:
        nama = _TOPIK_EVENT.get(bytes(lg["topics"][0])) if lg["topics"] else None
        if not nama:
            continue
        try:
            d = getattr(kontrak.events, nama)().process_log(lg)
        except Exception:
            continue
        hasil.append({"event": nama, "args": dict(d["args"]), "blockNumber": lg["blockNumber"],
                      "logIndex": lg["logIndex"], "transactionHash": "0x" + bytes(lg["transactionHash"]).hex()})
    return hasil


def ambil_log(nama_event: str):
    akhir = w3.eth.block_number
    return [x for x in _log_semua(alamat_cs, DEPLOY_BLOCK, akhir) if x["event"] == nama_event]


def ambil_ringkas(cert: str) -> dict:
    nim_d, nama_d, ipk_d, tgl_d = kontrak.functions.lihatDetailIjazah(cert).call()
    _, penerbit, waktu, diklaim, dicabut = kontrak.functions.lihatStatusIjazah(cert).call()
    return dict(cert=cert, nim=nim_d, nama=nama_d, ipk=ipk_d, tgl=tgl_d, penerbit=penerbit,
                waktu=datetime.fromtimestamp(waktu), diklaim=diklaim, dicabut=dicabut)


def ambil_riwayat_ijazah():
    """Semua ijazah yang pernah diterbitkan (ID dari event, detail dari fungsi view kontrak)."""
    hasil = []
    for lg in ambil_log("IjazahDiterbitkan"):
        try:
            x = ambil_ringkas(lg["args"]["certificateId"])
        except Exception:
            continue
        status = "Dicabut" if x["dicabut"] else ("Sudah diklaim" if x["diklaim"] else "Diterbitkan")
        hasil.append({
            "No. Ijazah": x["cert"], "Nama": x["nama"], "NIM": x["nim"], "IPK": x["ipk"],
            "Tanggal Lulus": x["tgl"], "Dicatat": x["waktu"].strftime("%d %b %Y %H:%M"), "Status": status,
        })
    return hasil


def tampilkan_ringkasan(cert: str):
    """Hasil cepat dari catatan blockchain (tanpa PDF). Muncul otomatis saat tautan/QR dibuka."""
    try:
        ada = kontrak.functions.daftarIjazah(cert).call()[9]
        x = ambil_ringkas(cert) if ada else None
    except Exception as e:
        st.error(f"Gagal membaca kontrak: {rapikan_error(e)}")
        return
    if not x:
        st.markdown(
            f"""
<div class="idcard unknown">
  <div class="bar"><span>HASIL PENCARIAN</span><span>⛓ ON-CHAIN</span></div>
  <div class="main">
    <div class="ph">?</div>
    <div class="info"><div class="st">Nomor ijazah {esc(cert)}</div>
      <div class="nm">Tidak ditemukan</div>
      <div class="ket">Cek lagi penulisan nomornya, atau ijazah ini belum pernah diterbitkan.</div></div>
    <div class="stamp">NIHIL<small>NOT FOUND</small></div>
  </div>
  <div class="barcode"></div><div class="foot">&nbsp;</div>
</div>""",
            unsafe_allow_html=True,
        )
        return
    kelas, cap, sub = ("revoked", "DICABUT", "REVOKED") if x["dicabut"] else ("valid", "TERCATAT", "ON-CHAIN")
    ket = ("Ijazah ini sudah dicabut oleh penerbit dan tidak berlaku lagi." if x["dicabut"]
           else "Ijazah ini tercatat resmi di blockchain dan masih berlaku.")
    st.markdown(
        f"""
<div class="idcard {kelas}">
  <div class="bar"><span>HASIL PENCARIAN</span><span>⛓ ON-CHAIN</span></div>
  <div class="main">
    <div class="ph">{esc(str(x["nama"]).strip()[:1].upper() or "?")}</div>
    <div class="info"><div class="st">Nomor ijazah {esc(x["cert"])}</div>
      <div class="nm">{esc(x["nama"])}</div><div class="nimx">NIM {esc(x["nim"])}</div>
      <div class="ket">{ket}</div></div>
    <div class="stamp">{cap}<small>{sub}</small></div>
  </div>
  <div class="grid">
    <div><span>IPK</span>{esc(x["ipk"])}</div>
    <div><span>Tanggal lulus</span>{esc(x["tgl"])}</div>
    <div><span>Dicatat pada</span>{x["waktu"].strftime("%d %b %Y, %H:%M")}</div>
    <div><span>Status klaim</span>{"Sudah diklaim" if x["diklaim"] else "Belum diklaim"}</div>
    <div><span>Alamat penerbit</span><div class="mono">{esc(x["penerbit"])}</div></div>
  </div>
  <div class="barcode"></div><div class="foot">&nbsp;</div>
</div>""",
        unsafe_allow_html=True,
    )
    if not x["dicabut"]:
        st.info("Ini hasil dari catatan blockchain. Untuk memastikan file PDF-nya juga asli, "
                "unggah PDF di atas lalu tekan Cek sekarang.")


def valid_ipk(teks: str) -> bool:
    t = teks.strip().replace(",", ".")
    return bool(re.fullmatch(r"\d(\.\d{1,2})?", t)) and 0 < float(t) <= 4


def valid_tanggal(teks: str) -> bool:
    try:
        datetime.strptime(teks.strip(), "%Y-%m-%d")
        return True
    except ValueError:
        return False


# =========================================================
# VERIFIKASI: proses, tampilan hasil, dan bukti unduhan
# =========================================================
def tampilan_status(hasil: str):
    """-> (kelas css, cap stempel, sub-cap, judul, keterangan, teks polos untuk bukti)"""
    if hasil == "VALID":
        return ("valid", "ASLI", "VERIFIED", "Ijazah terverifikasi asli ✅",
                "Dokumen cocok dengan data yang tercatat di blockchain.", "ASLI (VALID)")
    if hasil == "DICABUT":
        return ("revoked", "DICABUT", "REVOKED", "Ijazah ini sudah dicabut ⛔",
                "Ijazah dicabut oleh penerbit dan tidak berlaku lagi.", "DICABUT")
    if hasil == "TIDAK DITEMUKAN":
        return ("unknown", "NIHIL", "NOT FOUND", "Nomor ijazah tidak ditemukan ❓",
                "Cek lagi penulisan nomornya, atau ijazah ini belum pernah diterbitkan.", "TIDAK DITEMUKAN")
    return ("revoked", "BEDA", "MISMATCH", "Dokumen tidak sesuai ⚠️",
            "Isi file PDF berbeda dengan yang diterbitkan kampus (kemungkinan dipalsukan atau diedit).",
            "TIDAK COCOK (dokumen berbeda dari yang diterbitkan)")


def proses_verifikasi(cert: str, pdf) -> dict:
    h = hash_file(pdf)
    hasil = kontrak.functions.cekStatusIjazah(cert, h).call()
    d = {
        "cert": cert, "hash": h.hex(), "hasil": hasil, "waktu": datetime.now(),
        "block": w3.eth.block_number, "chain": w3.eth.chain_id, "kontrak": alamat_cs,
        "detail": None, "error_detail": None,
    }
    if hasil != "TIDAK DITEMUKAN":
        try:
            nim_d, nama_d, ipk_d, tgl_d = kontrak.functions.lihatDetailIjazah(cert).call()
            _, penerbit, waktu, diklaim, _dicabut = kontrak.functions.lihatStatusIjazah(cert).call()
            d["detail"] = dict(nim=nim_d, nama=nama_d, ipk=ipk_d, tgl=tgl_d, penerbit=penerbit,
                               waktu=datetime.fromtimestamp(waktu), diklaim=diklaim)
        except Exception as e:
            d["error_detail"] = rapikan_error(e)
    return d


def buat_bukti(d: dict):
    """Bukti verifikasi: PDF kalau fpdf2 terpasang, kalau tidak teks biasa. -> (bytes, nama file, mime)"""
    teks_status = tampilan_status(d["hasil"])[5]
    dt = d["detail"]
    baris = [
        ("Waktu pengecekan", d["waktu"].strftime("%d %b %Y, %H:%M:%S")),
        ("Hasil pemeriksaan", teks_status),
        ("Nomor ijazah", d["cert"]),
    ]
    if dt:
        baris += [
            ("Nama", dt["nama"]), ("NIM", dt["nim"]), ("IPK", dt["ipk"]),
            ("Tanggal lulus", dt["tgl"]),
            ("Dicatat di blockchain", dt["waktu"].strftime("%d %b %Y, %H:%M")),
            ("Alamat penerbit", dt["penerbit"]),
        ]
    baris += [
        ("SHA-256 dokumen yang dicek", d["hash"]),
        ("Alamat smart contract", d["kontrak"]),
        ("Chain ID / block saat dicek", f'{d["chain"]} / #{d["block"]}'),
    ]
    nama_dasar = "bukti-verifikasi-" + "".join(c if c.isalnum() else "_" for c in d["cert"])

    try:
        from fpdf import FPDF

        def aman(x):  # font bawaan PDF hanya mengenal karakter latin
            return str(x).encode("latin-1", "replace").decode("latin-1")

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 18)
        pdf.cell(0, 10, "Bukti Verifikasi Ijazah", new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, "Diperiksa lewat blockchain (smart contract ValiditasIjazah)", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)
        for label, nilai in baris:
            pdf.set_font("Helvetica", "B", 9)
            pdf.cell(0, 5, aman(label), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 11)
            pdf.multi_cell(0, 6, aman(nilai), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)
        return bytes(pdf.output()), nama_dasar + ".pdf", "application/pdf"
    except Exception:
        isi = "BUKTI VERIFIKASI IJAZAH\n" + "=" * 40 + "\n"
        isi += "\n".join(f"{label}: {nilai}" for label, nilai in baris)
        return isi.encode("utf-8"), nama_dasar + ".txt", "text/plain"


def tampilkan_hasil(d: dict):
    kelas, cap, sub, judul, ket, _ = tampilan_status(d["hasil"])
    inisial, nama_html, grid_html = "?", f'<div class="ket">{ket}</div>', ""
    dt = d["detail"]
    if dt:
        inisial = esc(str(dt["nama"]).strip()[:1].upper() or "?")
        nama_html = (
            f'<div class="nm">{esc(dt["nama"])}</div>'
            f'<div class="nimx">NIM {esc(dt["nim"])}</div>'
            f'<div class="ket">{ket}</div>'
        )
        grid_html = f"""
<div class="grid">
  <div><span>IPK</span>{esc(dt["ipk"])}</div>
  <div><span>Tanggal lulus</span>{esc(dt["tgl"])}</div>
  <div><span>Dicatat pada</span>{dt["waktu"].strftime("%d %b %Y, %H:%M")}</div>
  <div><span>Status klaim</span>{"Sudah diklaim" if dt["diklaim"] else "Belum diklaim"}</div>
  <div><span>Alamat penerbit</span><div class="mono">{esc(dt["penerbit"])}</div></div>
</div>"""
    elif d["error_detail"]:
        st.warning(f"Detail tidak bisa dibaca: {d['error_detail']}")

    st.markdown(
        f"""
<div class="idcard {kelas}">
  <div class="bar"><span>KARTU HASIL VERIFIKASI</span><span>⛓ ON-CHAIN</span></div>
  <div class="main">
    <div class="ph">{inisial}</div>
    <div class="info"><div class="st">{judul}</div>{nama_html}</div>
    <div class="stamp">{cap}<small>{sub}</small></div>
  </div>
  {grid_html}
  <div class="barcode"></div>
  <div class="foot">SHA-256 dokumen yang dicek: {d["hash"]}</div>
</div>""",
        unsafe_allow_html=True,
    )
    data, nama_file, mime = buat_bukti(d)
    st.download_button("⬇️ Unduh bukti verifikasi", data=data, file_name=nama_file, mime=mime)


def ambil_jejak():
    """Jejak transaksi: siapa melakukan apa, dibaca dari event kontrak."""
    spesifikasi = [
        ("AuthorityDitambahkan", "Tambah authority", "Owner", lambda a: a["authority"], lambda a: a["nama"]),
        ("MahasiswaDiregistrasi", "Registrasi mahasiswa", "Authority", lambda a: a["oleh"], lambda a: f"NIM {a['nim']} ({a['nama']})"),
        ("IjazahDiterbitkan", "Terbitkan ijazah", "Authority", lambda a: a["penerbit"], lambda a: a["certificateId"]),
        ("IjazahDiklaim", "Klaim ijazah", "Mahasiswa", lambda a: a["pemilik"], lambda a: a["certificateId"]),
        ("IjazahDicabut", "Cabut ijazah", "Authority", lambda a: a["oleh"], lambda a: f"{a['certificateId']} ({a['alasan']})"),
        ("IjazahDiverifikasi", "Verifikasi ijazah", "Perusahaan / Umum", lambda a: a["verifikator"],
         lambda a: f"{a['certificateId']}: {'ASLI' if a['valid'] else 'TIDAK VALID'}"),
    ]
    mentah, waktu_blok = [], {}
    for nama_ev, aksi, peran_ev, pelaku, ket in spesifikasi:
        logs = ambil_log(nama_ev)   # kegagalan membaca log ditampilkan, tidak disembunyikan
        for lg in logs:
            mentah.append((lg["blockNumber"], lg["logIndex"], nama_ev, aksi, peran_ev, pelaku(lg["args"]), ket(lg["args"]),
                           lg["transactionHash"]))
    hasil = []
    for blok, idx, _, aksi, peran_ev, pel, ket, h in sorted(mentah, key=lambda x: (x[0], x[1]), reverse=True):
        if blok not in waktu_blok:
            waktu_blok[blok] = datetime.fromtimestamp(w3.eth.get_block(blok)["timestamp"]).strftime("%d %b %Y %H:%M:%S")
        hasil.append({"Waktu": waktu_blok[blok], "Aksi": aksi, "Pelaku (wallet)": pel, "Peran": peran_ev,
                      "Keterangan": ket, "Block": blok, "Tx Hash": h})
    return hasil


def kartu_catat_verifikasi(hv: dict):
    with st.container(key="card_catat"):
        judul_kartu(
            "Catat verifikasi di blockchain",
            "Pengecekan di atas gratis dan tidak meninggalkan jejak. Kalau perusahaan butuh bukti resmi bahwa wallet ini "
            "yang memverifikasi, catat ke blockchain. MetaMask akan meminta konfirmasi.",
            "MetaMask", "mhs",
        )
        if "catatVerifikasi" not in FUNGSI_ADA:
            st.info("Kontrak yang ter-deploy belum punya fitur catatVerifikasi. Compile dan deploy ulang "
                    "ValiditasIjazah.sol versi terbaru.")
            return
        if st.button("Catat verifikasi ini", type="primary", key="b_catat"):
            minta_tanda_tangan(
                kontrak.functions.catatVerifikasi(hv["cert"], bytes.fromhex(hv["hash"])),
                f"Catat verifikasi {hv['cert']}",
            )


# =========================================================
# HALAMAN PER PERAN
# =========================================================
if peran == PERAN_PERUSAHAAN:
    tab_verif, tab_info = st.tabs(["🔎 Verifikasi", "ℹ️ Cara kerja"])

    with tab_verif:
        with st.container(key="card_verif"):
            judul_kartu(
                "Cek keaslian ijazah",
                "Masukkan nomor ijazah dan unggah PDF yang diberikan pelamar. Sidik jari file dibandingkan dengan yang tercatat di blockchain.",
                "Tanpa wallet", "pub",
            )
            a, b = st.columns(2, gap="large")
            with a:
                cert_v = st.text_input(
                    "Nomor ijazah", key="v_cert", value=st.query_params.get("cert", ""),
                    placeholder="Contoh: IJZ-2025-001",
                )
            with b:
                pdf_v = st.file_uploader("PDF ijazah yang mau dicek", type=["pdf"], key="v_pdf")
            if pdf_v:
                baris_hash(hash_file(pdf_v))
            st.write("")
            cek = st.button("Cek sekarang", type="primary", use_container_width=True)

        if cek:
            if not cert_v or not pdf_v:
                st.warning("Isi nomor ijazah dan unggah file PDF dulu.")
            else:
                try:
                    st.session_state["hasil_verif"] = proses_verifikasi(cert_v.strip(), pdf_v)
                except Exception as e:
                    st.session_state.pop("hasil_verif", None)
                    st.error(f"Gagal memeriksa: {rapikan_error(e)}")

        cert_now = cert_v.strip()
        hv = st.session_state.get("hasil_verif")
        if hv and hv["cert"] == cert_now:
            tampilkan_hasil(hv)
            st.write("")
            kartu_catat_verifikasi(hv)
        elif cert_now:
            tampilkan_ringkasan(cert_now)

    with tab_info:
        with st.container(key="card_info"):
            judul_kartu("Bagaimana cara kerjanya?", "Singkat saja, tanpa istilah rumit.", "Info", "mhs")
            st.markdown(
                """
1. Saat ijazah diterbitkan, kampus menghitung **sidik jari digital (SHA-256)** dari file PDF-nya, lalu mencatatnya di blockchain.
2. Saat kamu mengecek, aplikasi menghitung sidik jari PDF yang kamu unggah dan **mencocokkannya** dengan catatan itu.
3. Edit satu huruf saja di PDF, sidik jarinya berubah total, jadi hasilnya **tidak cocok**.

**Yang perlu diingat:** file PDF tidak dikirim ke blockchain, hanya sidik jarinya yang dicocokkan.
Hasil "ASLI" berarti file itu sama dengan yang diterbitkan kampus. Tetap cocokkan **nama dan NIM di hasil**
dengan identitas pelamar, karena sistem ini tidak membuktikan siapa yang membawa berkas.
"""
            )

elif peran == PERAN_MAHASISWA:
    tab_klaim, tab_bagi = st.tabs(["🎒 Klaim ijazah", "🔗 Bagikan ke perusahaan"])

    with tab_klaim:
        with st.container(key="card_klaim"):
            judul_kartu(
                "Klaim ijazahmu",
                "Hubungkan MetaMask dengan akun yang didaftarkan kampus, lalu masukkan nomor ijazahmu. MetaMask akan meminta konfirmasi.",
                "Mahasiswa", "mhs",
            )
            cert_k = st.text_input("Nomor ijazah", key="k_cert", placeholder="Contoh: IJZ-2025-001")
            st.caption(
                "Akun MetaMask yang aktif harus akun yang didaftarkan kampus, dan butuh sedikit ETH "
                f"{CHAIN_NAMA} untuk biaya gas. Di pop-up MetaMask, pastikan alamat kontrak di 'Interacting with' sama dengan "
                f"alamat di sidebar ({alamat_cs[:8]}…{alamat_cs[-6:]})." if alamat_cs else ""
            )
            st.write("")
            if st.button("Klaim ijazah", type="primary"):
                if not cert_k:
                    st.warning("Isi nomor ijazah dulu.")
                else:
                    minta_tanda_tangan(kontrak.functions.klaimIjazah(cert_k.strip()), f"Klaim ijazah {cert_k.strip()}")

    with tab_bagi:
        with st.container(key="card_bagi"):
            judul_kartu(
                "Bagikan ke perusahaan",
                "Perusahaan cukup membuka tautan ini, lalu mengunggah PDF ijazahmu. Nomor ijazah sudah terisi otomatis.",
                "Mahasiswa", "mhs",
            )
            cert_s = st.text_input("Nomor ijazah", key="s_cert", placeholder="Contoh: IJZ-2025-001")
            basis = st.text_input(
                "Alamat aplikasi ini", key="s_basis", value=_cfg("APP_URL") or f"http://{ip_lokal()}:8501",
                help="Pakai alamat IP laptop (bukan localhost) supaya bisa dibuka dari HP di Wi-Fi yang sama.",
            )
            if cert_s.strip():
                tautan = f"{basis.rstrip('/')}/?cert={quote(cert_s.strip())}"
                st.markdown("**Tautan verifikasi**")
                st.code(tautan, language="text")
                st.link_button("Buka halaman verifikasi ini", tautan)
                st.caption(
                    "Agar QR bisa discan dari HP: HP dan laptop harus satu Wi-Fi, dan izinkan Python di firewall Windows. "
                    "Kalau mencoba di laptop yang sama, ganti alamat di atas menjadi http://localhost:8501."
                    if LOKAL else
                    "Tautan ini bisa dibuka dari perangkat mana pun. Isi APP_URL di Secrets dengan alamat aplikasi ini agar otomatis terisi.")
                try:
                    import io

                    import qrcode

                    buf = io.BytesIO()
                    qrcode.make(tautan).save(buf, format="PNG")
                    st.image(buf.getvalue(), caption="Scan untuk verifikasi", width=200)
                except Exception:
                    st.caption('QR code belum aktif. Pasang dengan: python -m pip install "qrcode[pil]"')

elif peran == PERAN_DASHBOARD:
    try:
        riwayat = ambil_riwayat_ijazah()
        n_mhs = len(ambil_log("MahasiswaDiregistrasi"))
        galat_dash = None
    except Exception as e:
        riwayat, n_mhs, galat_dash = [], 0, rapikan_error(e)
    if galat_dash:
        st.warning(f"Data belum bisa dibaca dari kontrak: {galat_dash}")
    if not LOKAL and not DEPLOY_BLOCK:
        st.info("Isi **DEPLOY_BLOCK** di Secrets (nomor block saat kontrak di-deploy) supaya Dashboard cepat dan tidak kena batas RPC.")
    try:
        n_verif = kontrak.functions.totalVerifikasi().call()
    except Exception:
        n_verif = "-"
    total = len(riwayat)
    n_klaim = sum(1 for r in riwayat if r["Status"] == "Sudah diklaim")
    n_cabut = sum(1 for r in riwayat if r["Status"] == "Dicabut")
    st.markdown(
        f"""
<div class="stats">
  <div class="stat"><div class="v">{total}</div><div class="l">Ijazah pernah terdaftar</div><small>{total - n_cabut} masih berlaku</small></div>
  <div class="stat"><div class="v">{n_mhs}</div><div class="l">Mahasiswa teregistrasi</div><small>dibaca dari smart contract</small></div>
  <div class="stat"><div class="v">{n_klaim}</div><div class="l">Sudah diklaim</div><small>oleh pemilik wallet</small></div>
  <div class="stat"><div class="v">{n_cabut}</div><div class="l">Dicabut</div><small>tidak berlaku lagi</small></div>
  <div class="stat"><div class="v">{n_verif}</div><div class="l">Verifikasi tercatat</div><small>ditandatangani wallet</small></div>
</div>""",
        unsafe_allow_html=True,
    )
    with st.container(key="card_riwayat"):
        judul_kartu(
            "Riwayat penerbitan",
            "Semua ijazah yang pernah didaftarkan lewat aplikasi ini, dari yang terbaru.",
            "Dari smart contract", "pub",
        )
        if riwayat:
            st.dataframe(riwayat[::-1], use_container_width=True, hide_index=True)
        else:
            st.info("Belum ada ijazah terdaftar. Terbitkan lewat peran Kampus (Authority).")
        st.markdown(f'<div class="cap">Alamat smart contract: <code>{esc(alamat_cs)}</code></div>', unsafe_allow_html=True)

    st.write("")
    with st.container(key="card_jejak"):
        judul_kartu(
            "Jejak transaksi",
            "Siapa melakukan apa. Setiap transaksi ditandatangani wallet MetaMask dan tercatat permanen di blockchain.",
            "Dari event kontrak", "pub",
        )
        try:
            jejak = ambil_jejak()
        except Exception as e:
            jejak = []
            st.warning(f"Jejak belum bisa dibaca: {rapikan_error(e)}")
        if jejak:
            st.dataframe(jejak, use_container_width=True, hide_index=True)
        else:
            st.info("Belum ada transaksi tercatat.")

else:  # PERAN_KAMPUS
    if not akun:
        st.info("Hubungkan MetaMask dulu di sidebar. Gunakan akun authority (akun yang dipakai saat deploy kontrak).")
        st.stop()
    adalah_authority = False
    try:
        adalah_authority = kontrak.functions.isAuthority(akun).call()
    except Exception:
        pass
    if not adalah_authority:
        st.error(f"Akun MetaMask {akun[:8]}…{akun[-6:]} bukan authority, jadi tidak bisa mendaftarkan, menerbitkan, "
                 "atau mencabut ijazah. Ganti ke akun authority (akun yang dipakai deploy, Account #0 Hardhat) di MetaMask.")
        st.stop()

    try:
        nama_auth = kontrak.functions.namaAuthority(akun).call()
    except Exception:
        nama_auth = "Authority"
    st.markdown(
        f'<div class="live"><span class="chip">🏛️ Masuk sebagai {esc(nama_auth)}</span></div>',
        unsafe_allow_html=True,
    )

    tab_reg, tab_terbit, tab_cabut = st.tabs(["🧾 Registrasi", "📜 Terbitkan", "🚫 Cabut"])

    with tab_reg:
        with st.container(key="card_reg"):
            judul_kartu(
                "Daftarkan mahasiswa",
                "Simpan data mahasiswa dan hubungkan dengan wallet miliknya.",
                "Authority", "auth",
            )
            a, b = st.columns(2, gap="large")
            nim = a.text_input("NIM", key="reg_nim")
            nama = b.text_input("Nama lengkap", key="reg_nama")
            prodi = a.text_input("Program studi", key="reg_prodi")
            tahun = b.number_input("Tahun masuk", min_value=1900, max_value=2100, value=2021, step=1)
            univ = st.text_input("Universitas", value="UIN Siber Syekh Nurjati Cirebon", key="reg_univ")
            # Pilihan wallet: akun MetaMask yang diizinkan ke aplikasi (+ akun node Hardhat bila lokal).
            try:
                akun_node = list(w3.eth.accounts)
            except Exception:
                akun_node = []
            ALAMAT_LAIN = "✏️ Ketik alamat lain…"
            pilihan_wallet = {}
            for i_, a_ in enumerate(st.session_state.get("mm_akun_list", [])):
                tanda = "  (akun aktif / kampus)" if a_ == akun else ""
                pilihan_wallet[f"MetaMask  ·  {a_[:8]}…{a_[-6:]}{tanda}"] = a_
            for i_, a_ in enumerate(akun_node):
                if a_ not in pilihan_wallet.values():
                    pilihan_wallet[f"Akun node #{i_}  ·  {a_[:8]}…{a_[-6:]}" + ("  (kampus / authority)" if i_ == 0 else "")] = a_
            if pilihan_wallet:
                label_semua = list(pilihan_wallet) + [ALAMAT_LAIN]
                bukan_kampus = [n for n, v_ in enumerate(pilihan_wallet.values()) if v_ != akun]
                label_pilih = st.selectbox(
                    "Wallet mahasiswa", label_semua, key="reg_wallet_pilih",
                    index=bukan_kampus[0] if bukan_kampus else 0,
                    help="Pilih akun milik mahasiswa. Akun lain belum muncul? Klik 'Ganti / izinkan akun lain' di sidebar "
                         "lalu centang akun yang mau dipakai, atau pilih 'Ketik alamat lain'.",
                )
                if label_pilih == ALAMAT_LAIN:
                    wallet_mhs = st.text_input("Alamat wallet MetaMask mahasiswa", key="reg_wallet", placeholder="0x...",
                                               help="Salin alamat dari MetaMask milik mahasiswa yang bersangkutan.")
                else:
                    wallet_mhs = pilihan_wallet[label_pilih]
                    st.caption(f"Alamat lengkap: `{wallet_mhs}`")
            else:
                wallet_mhs = st.text_input("Alamat wallet MetaMask mahasiswa", key="reg_wallet", placeholder="0x...",
                                           help="Salin alamat dari MetaMask milik mahasiswa yang bersangkutan.")
            st.write("")
            if st.button("Daftarkan mahasiswa", type="primary"):
                if not (nim.strip() and nama.strip() and prodi.strip() and univ.strip()):
                    st.warning("Lengkapi NIM, nama, program studi, dan universitas.")
                elif not Web3.is_address(wallet_mhs.strip()):
                    st.warning("Alamat wallet mahasiswa tidak valid. Salin dari MetaMask (diawali 0x, 42 karakter).")
                elif kontrak.functions.daftarMahasiswa(nim.strip()).call()[7]:
                    st.warning(f"NIM {nim.strip()} sudah terdaftar.")
                else:
                    minta_tanda_tangan(
                        kontrak.functions.registrasiMahasiswa(
                            nim.strip(), nama.strip(), prodi.strip(), univ.strip(), int(tahun),
                            Web3.to_checksum_address(wallet_mhs.strip()),
                        ),
                        f"Registrasi mahasiswa {nim.strip()}",
                    )

    with tab_terbit:
        with st.container(key="card_terbit"):
            judul_kartu(
                "Terbitkan ijazah",
                "Unggah PDF ijazah. Hanya sidik jarinya yang dikirim ke blockchain, filenya tetap di komputermu.",
                "Authority", "auth",
            )
            a, b = st.columns(2, gap="large")
            cert_id = a.text_input("Nomor ijazah", key="t_cert", placeholder="Contoh: IJZ-2025-001")
            nim_t = b.text_input("NIM mahasiswa", key="t_nim")
            ipk = a.text_input("IPK", key="t_ipk", placeholder="Contoh: 3.85")
            tgl = b.text_input("Tanggal lulus", key="t_tgl", placeholder="Contoh: 2025-08-20")
            pdf_t = st.file_uploader("File PDF ijazah", type=["pdf"], key="t_pdf")
            if pdf_t:
                baris_hash(hash_file(pdf_t))
            st.write("")
            if st.button("Terbitkan ijazah", type="primary"):
                galat = []
                if not pdf_t:
                    galat.append("Unggah file PDF ijazah dulu.")
                if not (cert_id.strip() and nim_t.strip() and ipk.strip() and tgl.strip()):
                    galat.append("Lengkapi nomor ijazah, NIM, IPK, dan tanggal lulus.")
                else:
                    if not valid_ipk(ipk):
                        galat.append("IPK tidak valid. Gunakan angka 0.01 sampai 4.00, contoh 3.85.")
                    if not valid_tanggal(tgl):
                        galat.append("Tanggal lulus harus berformat YYYY-MM-DD, contoh 2025-08-20.")
                if not galat:
                    try:
                        m = kontrak.functions.daftarMahasiswa(nim_t.strip()).call()
                        if not m[7]:
                            galat.append(f"NIM {nim_t.strip()} belum diregistrasi. Daftarkan dulu di tab Registrasi.")
                        elif m[6] == 1:
                            galat.append(f"Mahasiswa dengan NIM {nim_t.strip()} sudah punya ijazah.")
                        if kontrak.functions.daftarIjazah(cert_id.strip()).call()[9]:
                            galat.append(f"Nomor ijazah {cert_id.strip()} sudah dipakai.")
                        if kontrak.functions.hashSudahTerdaftar(hash_file(pdf_t)).call():
                            galat.append("File PDF ini sudah pernah didaftarkan.")
                    except Exception as e:
                        galat.append(f"Gagal memeriksa data di kontrak: {rapikan_error(e)}")
                if galat:
                    for g in galat:
                        st.warning(g)
                else:
                    minta_tanda_tangan(
                        kontrak.functions.terbitkanIjazah(
                            cert_id.strip(), nim_t.strip(), ipk.strip().replace(",", "."), tgl.strip(), hash_file(pdf_t)
                        ),
                        f"Terbitkan ijazah {cert_id.strip()}",
                    )

    with tab_cabut:
        with st.container(key="card_cabut"):
            judul_kartu(
                "Cabut ijazah",
                "Ijazah yang dicabut akan tampil sebagai “dicabut” saat diverifikasi. Tindakan ini tercatat permanen.",
                "Authority", "auth",
            )
            cert_c = st.text_input("Nomor ijazah", key="c_cert", placeholder="Contoh: IJZ-2025-001")
            alasan = st.text_input("Alasan pencabutan", key="c_alasan")
            st.write("")
            if st.button("Cabut ijazah", type="primary"):
                if not (cert_c and alasan):
                    st.warning("Isi nomor ijazah dan alasan pencabutan.")
                else:
                    minta_tanda_tangan(kontrak.functions.cabutIjazah(cert_c.strip(), alasan.strip()), f"Cabut ijazah {cert_c.strip()}")

st.write("")
st.caption(f"CekIjazah • {CHAIN_NAMA} • Smart Contract ValiditasIjazah • Streamlit")
