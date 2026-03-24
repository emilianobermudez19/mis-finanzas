import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import smtplib
from email.message import EmailMessage
from pymongo import MongoClient
from bson import ObjectId

# ── Credenciales desde st.secrets ────────────────────────────────────────────
EMAIL_SENDER       = st.secrets.get("EMAIL_SENDER", "")
EMAIL_RECEIVER     = st.secrets.get("EMAIL_RECEIVER", "")
EMAIL_APP_PASSWORD = st.secrets.get("EMAIL_APP_PASSWORD", "")

st.set_page_config(page_title="Mis Finanzas", page_icon="💚", layout="wide")

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,300;9..40,400;9..40,500;9..40,600;9..40,700&family=DM+Mono:wght@400;500&display=swap');

*, html, body, [class*="css"] { font-family: 'DM Sans', sans-serif !important; box-sizing: border-box; }
.main .block-container { padding: 1.8rem 2.2rem 4rem !important; max-width: 1140px; }
.stApp { background: #F0EDE6; }

/* ─ GLOBAL text color fix — everything in main area must be dark ─ */
.main p, .main span, .main div, .main li,
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] span,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] strong,
[data-testid="stMarkdownContainer"] em,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4 { color: #0F0F24 !important; }

/* Caption / small text */
.main [data-testid="stCaptionContainer"] p { color: #666 !important; }

/* Expander header text and content text */
.streamlit-expanderHeader p,
.streamlit-expanderHeader span,
details summary p,
details summary span { color: #0F0F24 !important; font-weight: 600 !important; }
.streamlit-expanderContent p,
.streamlit-expanderContent span,
.streamlit-expanderContent label,
.streamlit-expanderContent div { color: #0F0F24 !important; }

/* Selectbox dropdown text */
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
[data-baseweb="menu"] li,
[data-baseweb="menu"] span { color: #0F0F24 !important; }

/* Number input and text input values */
.stNumberInput input, .stTextInput input { color: #0F0F24 !important; }

/* Date input */
.stDateInput input { color: #0F0F24 !important; }

/* st.info / st.warning / st.success / st.error text */
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span { color: inherit !important; }

/* Markdown headers in main area */
.main h1, .main h2, .main h3, .main h4 { color: #0F0F24 !important; }

/* st.metric delta text colors */
[data-testid="stMetricDelta"] { font-weight: 600 !important; }

/* ─ Sidebar ─ */
section[data-testid="stSidebar"] {
    background: #0F0F24 !important;
    border-right: 1px solid #1e1e3a !important;
}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] div { color: #B0ADA4 !important; }
section[data-testid="stSidebar"] label { color: #B0ADA4 !important; font-weight: 600 !important; }
section[data-testid="stSidebar"] input { color: #E8E5DC !important; background: #1a1a38 !important; border-color: #2d2d50 !important; }
section[data-testid="stSidebar"] .stButton > button {
    background: transparent !important; border: none !important;
    color: #B0ADA4 !important; text-align: left !important;
    font-size: 0.88rem !important; padding: 0.5rem 0.9rem !important;
    border-radius: 10px !important; font-weight: 500 !important;
    width: 100% !important; transition: all 0.15s !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: #1a1a38 !important; color: #F0EDE6 !important;
    transform: none !important; box-shadow: none !important;
}

/* ─ Metrics ─ */
div[data-testid="metric-container"] {
    background: #ffffff !important;
    border-radius: 16px !important;
    padding: 1rem 1.3rem !important;
    border: 1.5px solid #DDD9D0 !important;
    box-shadow: 0 1px 6px rgba(0,0,0,0.06) !important;
}
div[data-testid="metric-container"] label {
    color: #555 !important; font-size: 0.72rem !important;
    text-transform: uppercase !important; letter-spacing: 0.08em !important;
    font-weight: 700 !important;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 1.55rem !important; font-weight: 700 !important;
    color: #0F0F24 !important; font-family: 'DM Mono', monospace !important;
}
div[data-testid="metric-container"] [data-testid="stMetricDelta"] svg { display: none !important; }
div[data-testid="metric-container"] [data-testid="stMetricDelta"] {
    font-size: 0.75rem !important; font-weight: 600 !important;
}

/* ─ Buttons (main) ─ */
.stButton > button {
    border-radius: 12px !important; font-weight: 600 !important;
    font-size: 0.85rem !important;
    border: 1.5px solid #0F0F24 !important;
    background: #0F0F24 !important; color: #F0EDE6 !important;
    padding: 0.5rem 1rem !important; transition: all 0.15s ease !important;
}
.stButton > button:hover {
    background: #1a1a38 !important; transform: translateY(-1px) !important;
    box-shadow: 0 4px 14px rgba(15,15,36,0.2) !important;
}
/* Fix: forzar texto claro en botones — anula el color oscuro global */
.stButton > button, .stButton > button *,
[data-testid="stFormSubmitButton"] > button,
[data-testid="stFormSubmitButton"] > button *,
[data-testid="stBaseButton-secondary"],
[data-testid="stBaseButton-secondary"] * {
    color: #F0EDE6 !important;
}

/* Alertas con texto bien oscuro y legible */
div[data-testid="stAlert"] p,
div[data-testid="stAlert"] span,
div[data-testid="stAlert"] strong { color: #1a1a1a !important; }

/* ─ Nav cards ─ */
.nav-card {
    background: #ffffff; border: 1.5px solid #DDD9D0;
    border-radius: 18px; padding: 1.2rem 0.6rem 0.8rem;
    text-align: center; margin-bottom: 0.4rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.04);
    transition: all 0.18s ease;
}
.nav-card:hover { border-color: #0F0F24; box-shadow: 0 6px 20px rgba(0,0,0,0.1); transform: translateY(-2px); }
.nav-card .icon { font-size: 1.7rem; line-height: 1; }
.nav-card .lbl  { font-size: 0.78rem; font-weight: 700; color: #0F0F24; margin-top: 0.35rem; line-height: 1.25; }

/* ─ Section headers ─ */
.sh { font-size: 1.6rem; font-weight: 700; color: #0F0F24; margin-bottom: 0.05rem; }
.ss { font-size: 0.84rem; color: #666; margin-bottom: 1.2rem; }

/* ─ Inputs ─ */
.stTextInput input, .stNumberInput input {
    border-radius: 10px !important; border: 1.5px solid #CCC8BE !important;
    background: #FAF8F4 !important; color: #0F0F24 !important;
    font-size: 0.9rem !important;
}
.stTextInput input:focus, .stNumberInput input:focus {
    border-color: #0F0F24 !important;
    box-shadow: 0 0 0 3px rgba(15,15,36,0.07) !important;
}
div[data-baseweb="select"] > div {
    border-radius: 10px !important; border: 1.5px solid #CCC8BE !important;
    background: #FAF8F4 !important; color: #0F0F24 !important;
}
label { color: #333 !important; font-weight: 600 !important; font-size: 0.8rem !important; }

/* ─ Expander ─ */
.streamlit-expanderHeader {
    background: #ffffff !important; border-radius: 12px !important;
    border: 1.5px solid #DDD9D0 !important;
    color: #0F0F24 !important; font-weight: 600 !important;
}
details[open] .streamlit-expanderHeader { border-radius: 12px 12px 0 0 !important; }
.streamlit-expanderContent {
    background: #ffffff !important;
    border: 1.5px solid #DDD9D0 !important;
    border-top: none !important; border-radius: 0 0 12px 12px !important;
    padding: 0.8rem !important;
}

/* ─ Progress ─ */
.stProgress > div > div { background: #0F0F24 !important; border-radius: 99px !important; }
.stProgress > div       { background: #DDD9D0 !important; border-radius: 99px !important; }

/* ─ Dataframe ─ */
div[data-testid="stDataFrame"] { border-radius: 14px; overflow: hidden; border: 1.5px solid #DDD9D0; }

/* ─ Alerts ─ */
div[data-testid="stAlert"] { border-radius: 12px !important; }
hr { border-color: #DDD9D0 !important; margin: 1rem 0 !important; }

/* ─ Tags ─ */
.tag { display:inline-block; padding:.2rem .7rem; border-radius:99px; font-size:.73rem; font-weight:700; margin:.1rem; }
.tg  { background:#C6F0D2; color:#0A4A22; }
.tr  { background:#FAD2D2; color:#6A1010; }
.ty  { background:#FFF0B8; color:#604400; }
.tb  { background:#C6DEFA; color:#0A2E6A; }
.tgr { background:#E2DED6; color:#3A3832; }

/* ─ Mono numbers ─ */
.mn { font-family:'DM Mono',monospace !important; font-weight:500 !important; color:#0F0F24 !important; }

/* ─ Currency badge ─ */
.cur-badge {
    display:inline-flex; align-items:center; gap:.4rem;
    background:#ffffff; border:1.5px solid #DDD9D0;
    border-radius:99px; padding:.25rem .8rem;
    font-size:.78rem; font-weight:700; color:#0F0F24;
    box-shadow:0 1px 4px rgba(0,0,0,0.06);
}

/* ─ Pie chart container ─ */
.pie-wrap {
    background:#ffffff; border:1.5px solid #DDD9D0;
    border-radius:20px; padding:1.4rem 1.2rem;
    box-shadow:0 1px 6px rgba(0,0,0,0.05);
}

/* ─ Stat row ─ */
.stat-row {
    display:flex; justify-content:space-between; align-items:center;
    padding:.5rem 0; border-bottom:1px solid #EEE;
}
.stat-row:last-child { border-bottom:none; }
.stat-label { font-size:.82rem; font-weight:600; color:#333; }
.stat-val   { font-family:'DM Mono',monospace; font-size:.88rem; font-weight:600; color:#0F0F24; }
</style>
""", unsafe_allow_html=True)

# ── Session defaults ──────────────────────────────────────────────────────────
def ss(k, v):
    if k not in st.session_state: st.session_state[k] = v

ss("email_configured",   bool(EMAIL_APP_PASSWORD))
ss("email_sender",       EMAIL_SENDER)
ss("email_receiver",     EMAIL_RECEIVER)
ss("email_app_password", EMAIL_APP_PASSWORD)
ss("page",               "dashboard")
ss("moneda_vista",       "MXN")
ss("tc",                 17.5)   # tipo de cambio USD → MXN

# ── MongoDB ───────────────────────────────────────────────────────────────────
@st.cache_resource
def get_db():
    client = MongoClient(st.secrets["MONGO_URI"])
    return client["finanzas_db"]

def mdb(): return get_db()

def _oid(v): return ObjectId(v) if not isinstance(v, ObjectId) else v

def _doc_to_row(doc, extra=None):
    """Convierte un documento MongoDB a dict con id string."""
    row = {k: v for k, v in doc.items() if k != "_id"}
    row["id"] = str(doc["_id"])
    if extra: row.update(extra)
    return row

def cuentas_df():
    docs = list(mdb().cuentas.find())
    if not docs:
        return pd.DataFrame(columns=["id","nombre","tipo","moneda","saldo"])
    return pd.DataFrame([_doc_to_row(d) for d in docs])

def gastos_df():
    c_map = {str(c["_id"]): c for c in mdb().cuentas.find()}
    docs  = list(mdb().gastos.find().sort("fecha", -1))
    if not docs:
        return pd.DataFrame(columns=["id","fecha","descripcion","monto","categoria",
                                     "cuenta_id","cuenta_nombre","cuenta_tipo","cuenta_moneda"])
    rows = []
    for g in docs:
        cid = str(g.get("cuenta_id",""))
        c   = c_map.get(cid, {})
        rows.append(_doc_to_row(g, {
            "cuenta_id":     cid,
            "cuenta_nombre": c.get("nombre",""),
            "cuenta_tipo":   c.get("tipo",""),
            "cuenta_moneda": c.get("moneda","MXN"),
        }))
    return pd.DataFrame(rows)

def pagos_df():
    c_map = {str(c["_id"]): c for c in mdb().cuentas.find()}
    docs  = list(mdb().pagos_fijos.find().sort("fecha_vence", 1))
    if not docs:
        return pd.DataFrame(columns=["id","nombre","monto","fecha_vence","frecuencia",
                                     "cuenta_id","pagado","cuenta_nombre","cuenta_moneda"])
    rows = []
    for p in docs:
        cid = str(p.get("cuenta_id",""))
        c   = c_map.get(cid, {})
        rows.append(_doc_to_row(p, {
            "cuenta_id":     cid,
            "cuenta_nombre": c.get("nombre",""),
            "cuenta_moneda": c.get("moneda","MXN"),
        }))
    return pd.DataFrame(rows)

def metas_df():
    docs = list(mdb().meta_ahorro.find().sort("_id", -1))
    if not docs:
        return pd.DataFrame(columns=["id","nombre","objetivo","acumulado",
                                     "fecha_objetivo","frecuencia_abono","monto_abono_planeado"])
    return pd.DataFrame([_doc_to_row(d) for d in docs])

def abonos_df(meta_id):
    docs = list(mdb().abonos_meta.find({"meta_id": meta_id}).sort("fecha", 1))
    if not docs:
        return pd.DataFrame(columns=["id","meta_id","fecha","monto"])
    return pd.DataFrame([_doc_to_row(d) for d in docs])

def ingresos_df():
    c_map = {str(c["_id"]): c for c in mdb().cuentas.find()}
    docs  = list(mdb().ingresos.find().sort("fecha", -1))
    if not docs:
        return pd.DataFrame(columns=["id","fecha","descripcion","monto","moneda",
                                     "cuenta_id","cuenta_nombre","cuenta_moneda"])
    rows = []
    for i in docs:
        cid = str(i.get("cuenta_id",""))
        c   = c_map.get(cid, {})
        rows.append(_doc_to_row(i, {
            "cuenta_id":     cid,
            "cuenta_nombre": c.get("nombre",""),
            "cuenta_moneda": c.get("moneda","MXN"),
        }))
    return pd.DataFrame(rows)

def comprometido_pc():
    result = {}
    for p in mdb().pagos_fijos.find({"pagado": 0}):
        cid = str(p.get("cuenta_id",""))
        result[cid] = result.get(cid, 0) + p.get("monto", 0)
    return result

CATEGORIAS  = ["🛒 Supermercado","🍽️ Restaurante","🚌 Transporte","💊 Salud/Farmacia",
               "🎓 Educación","🏠 Hogar/Servicios","👗 Ropa/Personal",
               "☕ Gasto hormiga","🎭 Entretenimiento","📦 Otro"]
FRECUENCIAS = ["diario","semanal","quincenal","mensual","bimestral","trimestral","semestral","anual"]
TIPO_ICONO  = {"efectivo":"💵","debito":"🏦","credito":"💳"}
STATUS_ICON = {"vencido":"🔴","proximo":"🟠","ok":"🟢","pagado":"✅"}
FREQ_LBL    = {"diario":"cada día","semanal":"semanal","quincenal":"cada 15d",
               "mensual":"mensual","bimestral":"bimestral","trimestral":"trimestral",
               "semestral":"semestral","anual":"anual"}

# ── Currency helpers ──────────────────────────────────────────────────────────
def to_display(monto_mxn: float) -> str:
    """Convierte un monto en MXN a la moneda de vista actual."""
    tc = st.session_state.tc
    if st.session_state.moneda_vista == "USD":
        return f"USD {monto_mxn / tc:,.2f}"
    return f"${monto_mxn:,.2f}"

def to_mxn(monto, moneda_origen):
    """Normaliza cualquier monto a MXN para comparaciones."""
    tc = st.session_state.tc
    return monto * tc if moneda_origen == "USD" else monto

def fmt(v): return f"${v:,.2f}" if st.session_state.moneda_vista=="MXN" else f"USD {v/st.session_state.tc:,.2f}"

# ── Email ─────────────────────────────────────────────────────────────────────
def enviar_email(asunto, cuerpo):
    if not st.session_state.email_configured: return False
    try:
        msg = EmailMessage()
        msg["Subject"]=asunto; msg["From"]=st.session_state.email_sender
        msg["To"]=st.session_state.email_receiver; msg.set_content(cuerpo)
        with smtplib.SMTP_SSL("smtp.gmail.com",465) as s:
            s.login(st.session_state.email_sender,st.session_state.email_app_password)
            s.send_message(msg)
        return True
    except Exception as e: st.error(f"Error correo: {e}"); return False

# ── Sidebar ───────────────────────────────────────────────────────────────────
PAGES = [("dashboard","🏠","Dashboard"),("gastos","➕","Registrar gasto"),
         ("ingresos","💸","Ingresos"),("cuentas","💳","Mis cuentas"),
         ("pagos","📆","Pagos fijos"),("meta","🎯","Meta de ahorro"),
         ("config","⚙️","Configuración")]

with st.sidebar:
    st.markdown("""<div style='padding:1.4rem .6rem .5rem;'>
      <div style='font-size:1.3rem;font-weight:700;color:#E8E5DC;'>💚 Mis Finanzas</div>
      <div style='font-size:.73rem;color:#555;margin-top:.15rem;'>Hola, Leslie 👋</div>
    </div>""", unsafe_allow_html=True)
    st.markdown("---")

    for key, icon, label in PAGES:
        active = st.session_state.page == key
        btn_style = "background:#1a1a38 !important;color:#fff !important;" if active else ""
        if active:
            st.markdown(f"<div style='background:#1a1a38;border-radius:10px;margin:1px 0;'>",
                        unsafe_allow_html=True)
        if st.button(f"{icon}  {label}", key=f"nav_{key}", use_container_width=True):
            st.session_state.page = key; st.rerun()
        if active:
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    # ── Currency toggle + tipo de cambio ──
    st.markdown("<div style='font-size:.68rem;color:#555;font-weight:700;letter-spacing:.08em;margin-bottom:.4rem;'>MONEDA</div>",
                unsafe_allow_html=True)
    mc1, mc2 = st.columns(2)
    if mc1.button("🇲🇽 MXN", use_container_width=True):
        st.session_state.moneda_vista = "MXN"; st.rerun()
    if mc2.button("🇺🇸 USD", use_container_width=True):
        st.session_state.moneda_vista = "USD"; st.rerun()

    # Tipo de cambio editable
    tc_val = st.number_input("Tipo de cambio (1 USD = ? MXN)",
                             min_value=1.0, max_value=50.0,
                             value=float(st.session_state.tc),
                             step=0.1, format="%.2f",
                             key="tc_input")
    if tc_val != st.session_state.tc:
        st.session_state.tc = tc_val; st.rerun()

    st.markdown(
        f"<div style='font-size:.7rem;color:#555;text-align:center;margin-top:.2rem;'>"
        f"Vista: <b style='color:#aaa;'>{st.session_state.moneda_vista}</b> · "
        f"TC: <b style='color:#aaa;'>{st.session_state.tc:.2f}</b></div>",
        unsafe_allow_html=True)

page         = st.session_state.page
moneda_vista = st.session_state.moneda_vista
TC           = st.session_state.tc

# ═══════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ═══════════════════════════════════════════════════════════════════════════
if page == "dashboard":
    mv_label = moneda_vista
    st.markdown(f'<div class="sh">Buenos días, Leslie 👋</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="ss">Panorama general · Vista en <b>{mv_label}</b> · TC: {TC:.2f}</div>',
                unsafe_allow_html=True)

    # ── Nav cards ──────────────────────────────────────────────────────────
    nav_items = [("gastos","➕","Registrar\ngasto"),("ingresos","💸","Ingresos"),
                 ("pagos","📆","Pagos\nfijos"),("meta","🎯","Meta de\nahorro"),
                 ("cuentas","💳","Mis\ncuentas")]
    nc = st.columns(5)
    for col, (key, icon, lbl) in zip(nc, nav_items):
        with col:
            st.markdown(f"""<div class="nav-card">
              <div class="icon">{icon}</div>
              <div class="lbl">{lbl}</div>
            </div>""", unsafe_allow_html=True)
            if st.button("Ir →", key=f"dash_{key}", use_container_width=True):
                st.session_state.page = key; st.rerun()

    st.markdown("---")

    # ── Cargar datos ───────────────────────────────────────────────────────
    cuentas  = cuentas_df()
    gastos   = gastos_df()
    ingresos = ingresos_df()
    pagos    = pagos_df()
    metas    = metas_df()
    comp_d   = comprometido_pc()

    # Convertir todo a MXN para unificar, luego mostrar en vista
    def c2d(monto_mxn):
        return monto_mxn / TC if moneda_vista == "USD" else monto_mxn

    # Saldo total en MXN normalizado
    total_saldo_mxn = 0
    if not cuentas.empty:
        for _, c in cuentas.iterrows():
            total_saldo_mxn += to_mxn(c["saldo"], c["moneda"])

    total_comp_mxn = 0
    if not cuentas.empty:
        for _, c in cuentas.iterrows():
            comp_mxn = to_mxn(comp_d.get(int(c["id"]),0), c["moneda"])
            total_comp_mxn += comp_mxn
    total_disp_mxn = total_saldo_mxn - total_comp_mxn

    # Gastos totales en MXN (todos los tiempos)
    total_gastos_mxn = 0
    if not gastos.empty:
        for _, g in gastos.iterrows():
            total_gastos_mxn += to_mxn(g["monto"], g["cuenta_moneda"])

    # Ingresos totales en MXN
    total_ing_mxn = 0
    if not ingresos.empty:
        for _, i in ingresos.iterrows():
            total_ing_mxn += to_mxn(i["monto"], i["moneda"])

    # Metas acumuladas en MXN
    total_meta_obj_mxn  = metas["objetivo"].sum()  if not metas.empty else 0
    total_meta_acu_mxn  = metas["acumulado"].sum() if not metas.empty else 0

    balance_mxn = total_ing_mxn - total_gastos_mxn

    # ── KPI metrics ────────────────────────────────────────────────────────
    k1, k2, k3, k4 = st.columns(4)
    k1.metric(f"💰 Saldo total",     fmt(total_saldo_mxn))
    k2.metric("✅ Disponible real",   fmt(total_disp_mxn),
              delta=f"−{fmt(total_comp_mxn)} comprometido", delta_color="inverse")
    k3.metric("📤 Gastos (total)",    fmt(total_gastos_mxn))
    k4.metric("📥 Ingresos (total)",  fmt(total_ing_mxn),
              delta=f"Balance {fmt(balance_mxn)}" if total_ing_mxn else None,
              delta_color="normal" if balance_mxn >= 0 else "inverse")

    st.markdown("")

    # ── Pie chart + stats ───────────────────────────────────────────────────
    pie_left, pie_right = st.columns([5, 4])

    with pie_left:
        st.markdown("#### 🥧 Distribución financiera")

        # Segmentos del pie
        segments = {}
        if total_disp_mxn   > 0: segments["💰 Disponible"]     = total_disp_mxn
        if total_comp_mxn   > 0: segments["🔒 Comprometido"]   = total_comp_mxn
        if total_gastos_mxn > 0: segments["📤 Gastos"]         = total_gastos_mxn
        if total_meta_acu_mxn>0: segments["🎯 Ahorro (meta)"]  = total_meta_acu_mxn

        if segments:
            total_pie = sum(segments.values())
            COLORS = ["#0F0F24","#4A6FA5","#C8A96E","#5C8B5C","#A55C5C","#5C7A8B"]

            # SVG pie chart manual
            import math
            cx_svg, cy_svg, r = 160, 160, 130
            slices_svg = ""
            legend_html = ""
            angle = -90  # start top
            for i, (label, val) in enumerate(segments.items()):
                pct   = val / total_pie
                deg   = pct * 360
                rad1  = math.radians(angle)
                rad2  = math.radians(angle + deg)
                x1    = cx_svg + r * math.cos(rad1)
                y1    = cy_svg + r * math.sin(rad1)
                x2    = cx_svg + r * math.cos(rad2)
                y2    = cy_svg + r * math.sin(rad2)
                large = 1 if deg > 180 else 0
                color = COLORS[i % len(COLORS)]
                slices_svg += (
                    f'<path d="M {cx_svg},{cy_svg} L {x1:.2f},{y1:.2f} '
                    f'A {r},{r} 0 {large},1 {x2:.2f},{y2:.2f} Z" '
                    f'fill="{color}" stroke="#F0EDE6" stroke-width="2"/>'
                )
                val_disp = c2d(val)
                pct_lbl = f"{pct*100:.1f}%"
                sym = "USD " if moneda_vista=="USD" else "$"
                legend_html += (
                    f'<div style="display:flex;justify-content:space-between;align-items:center;'
                    f'padding:.5rem 0;border-bottom:1px solid #EEEAE3;margin-bottom:2px;">'
                    f'<span style="display:flex;align-items:center;gap:.6rem;">'
                    f'<span style="width:14px;height:14px;border-radius:4px;background:{color};'
                    f'display:inline-block;flex-shrink:0;"></span>'
                    f'<span style="font-size:.85rem;font-weight:700;color:#0F0F24;">{label}</span></span>'
                    f'<span style="display:flex;align-items:center;gap:.5rem;">'
                    f'<span style="font-family:DM Mono,monospace;font-size:.85rem;font-weight:700;color:#0F0F24;">'
                    f'{sym}{val_disp:,.0f}</span>'
                    f'<span style="background:#E8E4DC;color:#444;font-size:.7rem;font-weight:700;'
                    f'padding:.1rem .45rem;border-radius:99px;">{pct_lbl}</span>'
                    f'</span></div>'
                )
                angle += deg

            # Círculo interior (donut)
            slices_svg += f'<circle cx="{cx_svg}" cy="{cy_svg}" r="68" fill="#F0EDE6"/>'
            # Línea divisoria interna sutil
            slices_svg += f'<circle cx="{cx_svg}" cy="{cy_svg}" r="69" fill="none" stroke="#F0EDE6" stroke-width="3"/>'
            # Texto centro
            total_disp_fmt = f'{"USD " if moneda_vista=="USD" else "$"}{c2d(total_saldo_mxn):,.0f}'
            slices_svg += (
                f'<text x="{cx_svg}" y="{cy_svg-14}" text-anchor="middle" '
                f'font-family="DM Mono,monospace" font-size="15" font-weight="700" fill="#0F0F24">'
                f'{total_disp_fmt}</text>'
                f'<text x="{cx_svg}" y="{cy_svg+8}" text-anchor="middle" '
                f'font-family="DM Sans,sans-serif" font-size="11" font-weight="500" fill="#777">saldo total</text>'
                f'<text x="{cx_svg}" y="{cy_svg+24}" text-anchor="middle" '
                f'font-family="DM Sans,sans-serif" font-size="10" fill="#aaa">{moneda_vista}</text>'
            )

            st.markdown(
                f'<div class="pie-wrap" style="display:flex;justify-content:center;">'
                f'<svg width="320" height="320" viewBox="0 0 320 320">{slices_svg}</svg>'
                f'</div>', unsafe_allow_html=True)
        else:
            st.info("Agrega datos para ver tu distribución financiera.")

    with pie_right:
        st.markdown("#### 📊 Resumen")
        if segments:
            st.markdown(
                f'<div style="background:#fff;border:1.5px solid #DDD9D0;border-radius:18px;'
                f'padding:1.1rem 1.3rem;box-shadow:0 1px 6px rgba(0,0,0,0.05);">'
                f'<div style="font-size:.7rem;font-weight:700;color:#888;text-transform:uppercase;'
                f'letter-spacing:.08em;margin-bottom:.6rem;">Distribución del dinero</div>'
                f'{legend_html}</div>',
                unsafe_allow_html=True)

        # Alertas pagos próximos
        if not pagos.empty:
            prox = pagos[(pagos["pagado"]==0) &
                         (pd.to_datetime(pagos["fecha_vence"]).dt.date <= date.today()+timedelta(days=5))]
            if not prox.empty:
                st.markdown("")
                for _, p in prox.iterrows():
                    dias = (date.fromisoformat(p["fecha_vence"]) - date.today()).days
                    tag  = "¡HOY!" if dias==0 else f"en {dias}d"
                    st.warning(f"⚠️ **{p['nombre']}** — {fmt(to_mxn(p['monto'],p['cuenta_moneda']))} — vence **{tag}**")

        # Meta mini
        if not metas.empty:
            st.markdown("")
            meta = metas.iloc[0]
            pct  = min(meta["acumulado"]/meta["objetivo"],1.0) if meta["objetivo"]>0 else 0
            st.markdown(f"**🎯 {meta['nombre']}**")
            st.progress(pct, text=f"{pct*100:.0f}% · faltan {fmt(meta['objetivo']-meta['acumulado'])}")

    st.markdown("")

    # ── Período filtro + gráfica compacta de gastos ───────────────────────
    st.markdown("---")
    fc1, fc2 = st.columns([2,3])
    with fc1:
        periodo_sel = st.selectbox("📅 Período de gastos",
                                   ["Este mes","Últimos 3 meses","Últimos 6 meses","Este año"],
                                   key="dash_periodo")
    dias_m = {"Este mes":30,"Últimos 3 meses":90,"Últimos 6 meses":180,"Este año":365}[periodo_sel]
    desde  = date.today() - timedelta(days=dias_m)

    col_g, col_i = st.columns(2)
    with col_g:
        st.markdown("#### 📊 Gastos por categoría")
        if not gastos.empty:
            gastos["fecha"] = pd.to_datetime(gastos["fecha"])
            gp = gastos[gastos["fecha"].dt.date >= desde].copy()
            if not gp.empty:
                gp["monto_norm"] = gp.apply(lambda r: to_mxn(r["monto"],r["cuenta_moneda"]), axis=1)
                if moneda_vista == "USD": gp["monto_norm"] = gp["monto_norm"] / TC
                resumen = gp.groupby("categoria")["monto_norm"].sum().sort_values(ascending=True)
                st.bar_chart(resumen, use_container_width=True, height=200, color="#4A6FA5",
                             horizontal=True)
            else:
                st.info("Sin gastos en el período.")
        else:
            st.info("Sin gastos registrados.")

    with col_i:
        st.markdown("#### 📈 Ingresos vs Gastos")
        if not gastos.empty or not ingresos.empty:
            ev = {}
            if not gastos.empty:
                gev = gastos[gastos["fecha"].dt.date >= desde].copy()
                if not gev.empty:
                    gev["monto_norm"] = gev.apply(lambda r: to_mxn(r["monto"],r["cuenta_moneda"]),axis=1)
                    if moneda_vista=="USD": gev["monto_norm"] = gev["monto_norm"]/TC
                    ev["📤 Gastos"] = gev.groupby(gev["fecha"].dt.strftime("%Y-%m-%d"))["monto_norm"].sum()
            if not ingresos.empty:
                ingresos["fecha"] = pd.to_datetime(ingresos["fecha"])
                iev = ingresos[ingresos["fecha"].dt.date >= desde].copy()
                if not iev.empty:
                    iev["monto_norm"] = iev.apply(lambda r: to_mxn(r["monto"],r["moneda"]),axis=1)
                    if moneda_vista=="USD": iev["monto_norm"] = iev["monto_norm"]/TC
                    ev["📥 Ingresos"] = iev.groupby(iev["fecha"].dt.strftime("%Y-%m-%d"))["monto_norm"].sum()
            if ev:
                st.line_chart(pd.DataFrame(ev).fillna(0), use_container_width=True, height=200)
            else:
                st.info("Sin datos en el período.")
        else:
            st.info("Sin datos aún.")

# ═══════════════════════════════════════════════════════════════════════════
# REGISTRAR GASTO
# ═══════════════════════════════════════════════════════════════════════════
elif page == "gastos":
    st.markdown('<div class="sh">➕ Registrar gasto</div>', unsafe_allow_html=True)
    st.markdown('<div class="ss">Anota rápido lo que gastaste.</div>', unsafe_allow_html=True)

    cuentas = cuentas_df()
    if cuentas.empty: st.warning("Primero agrega una cuenta en 💳 Mis cuentas."); st.stop()
    opt_c = {f"{r['nombre']} ({r['tipo']}) {r['moneda']}": r["id"] for _, r in cuentas.iterrows()}

    with st.form("fg", clear_on_submit=True):
        c1, c2 = st.columns(2)
        monto     = c1.number_input("Monto", min_value=0.01, step=10.0, format="%.2f")
        categoria = c2.selectbox("Categoría", CATEGORIAS)
        cuenta_k  = st.selectbox("Cuenta usada", list(opt_c.keys()))
        fecha     = st.date_input("Fecha", value=date.today())
        ok = st.form_submit_button("💾 Guardar gasto", use_container_width=True)

    if ok and monto > 0:
        cid = opt_c[cuenta_k]
        mdb().gastos.insert_one({"fecha": str(fecha), "descripcion": categoria,
                                  "monto": monto, "categoria": categoria, "cuenta_id": cid})
        mdb().cuentas.update_one({"_id": _oid(cid)}, {"$inc": {"saldo": -monto}})
        st.success(f"✅ Gasto de **${monto:,.2f}** en {categoria} registrado.")
        st.balloons()

    gastos = gastos_df()
    st.markdown("---")
    st.markdown("#### 🧾 Últimos 5 gastos")
    if gastos.empty:
        st.info("Sin gastos aún.")
    else:
        for _, g in gastos.head(5).iterrows():
            fs = str(g["fecha"])[:10]
            with st.expander(f"📌 {g['categoria']} — ${g['monto']:,.2f} — {fs} — {g['cuenta_nombre']}"):
                ec1, ec2, ec3 = st.columns(3)
                nm = ec1.number_input("Monto",     value=float(g["monto"]), key=f"gm_{g['id']}", min_value=0.01)
                nc = ec2.selectbox("Categoría", CATEGORIAS,
                       index=CATEGORIAS.index(g["categoria"]) if g["categoria"] in CATEGORIAS else 0,
                       key=f"gc_{g['id']}")
                nf = ec3.date_input("Fecha", value=date.fromisoformat(fs), key=f"gf_{g['id']}")
                b1, b2 = st.columns(2)
                if b1.button("💾 Guardar",  key=f"ge_{g['id']}"):
                    mdb().gastos.update_one({"_id": _oid(g["id"])},
                        {"$set": {"monto": nm, "categoria": nc, "descripcion": nc, "fecha": str(nf)}})
                    mdb().cuentas.update_one({"_id": _oid(g["cuenta_id"])}, {"$inc": {"saldo": -(nm-g["monto"])}})
                    st.success("Actualizado."); st.rerun()
                if b2.button("🗑️ Eliminar", key=f"gd_{g['id']}"):
                    mdb().cuentas.update_one({"_id": _oid(g["cuenta_id"])}, {"$inc": {"saldo": g["monto"]}})
                    mdb().gastos.delete_one({"_id": _oid(g["id"])}); st.rerun()

    if not gastos.empty:
        st.markdown("---")
        st.markdown("#### 📊 Gastos del mes")
        gastos["fecha"] = pd.to_datetime(gastos["fecha"])
        gm = gastos[gastos["fecha"].dt.strftime("%Y-%m") == datetime.now().strftime("%Y-%m")].copy()
        if not gm.empty:
            gm["monto_d"] = gm.apply(lambda r: to_mxn(r["monto"],r["cuenta_moneda"]),axis=1)
            if moneda_vista=="USD": gm["monto_d"]=gm["monto_d"]/TC
            st.bar_chart(gm.groupby("categoria")["monto_d"].sum().sort_values(ascending=True),
                         use_container_width=True, height=200, color="#4A6FA5", horizontal=True)

# ═══════════════════════════════════════════════════════════════════════════
# INGRESOS
# ═══════════════════════════════════════════════════════════════════════════
elif page == "ingresos":
    st.markdown('<div class="sh">💸 Ingresos</div>', unsafe_allow_html=True)
    st.markdown('<div class="ss">Registra lo que entra — en pesos o dólares.</div>', unsafe_allow_html=True)

    cuentas = cuentas_df()
    if cuentas.empty: st.warning("Primero agrega una cuenta."); st.stop()
    opt_c = {f"{r['nombre']} ({r['tipo']}) {r['moneda']}": r["id"] for _, r in cuentas.iterrows()}

    with st.form("fi", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        desc    = c1.text_input("Concepto", placeholder="Quincena, freelance…")
        monto_i = c2.number_input("Monto", min_value=0.01, step=100.0, format="%.2f")
        mon_i   = c3.selectbox("Moneda", ["MXN","USD"])
        ck      = st.selectbox("Depositar en", list(opt_c.keys()))
        fi      = st.date_input("Fecha", value=date.today())
        ok_i    = st.form_submit_button("💾 Registrar ingreso", use_container_width=True)

    if ok_i and desc and monto_i > 0:
        cid = opt_c[ck]
        mdb().ingresos.insert_one({"fecha": str(fi), "descripcion": desc,
                                    "monto": monto_i, "moneda": mon_i, "cuenta_id": cid})
        mdb().cuentas.update_one({"_id": _oid(cid)}, {"$inc": {"saldo": monto_i}})
        st.success(f"✅ Ingreso de **${monto_i:,.2f} {mon_i}** registrado.")

    ingresos = ingresos_df()
    gastos   = gastos_df()

    # ── Resumen por moneda con conversión ──
    st.markdown("---")
    r1, r2 = st.columns(2)

    def ing_mon(m): return ingresos[ingresos["moneda"]==m]["monto"].sum() if not ingresos.empty else 0
    def gst_mon(m):
        if gastos.empty: return 0
        return gastos[gastos["cuenta_moneda"]==m]["monto"].sum()

    ing_mxn, ing_usd = ing_mon("MXN"), ing_mon("USD")
    gst_mxn, gst_usd = gst_mon("MXN"), gst_mon("USD")

    # Equivalentes en moneda de vista
    if moneda_vista == "USD":
        disp_ing_mxn = f"USD {ing_mxn/TC:,.2f}"
        disp_gst_mxn = f"USD {gst_mxn/TC:,.2f}"
        disp_ing_usd = f"USD {ing_usd:,.2f}"
        disp_gst_usd = f"USD {gst_usd:,.2f}"
    else:
        disp_ing_mxn = f"${ing_mxn:,.2f}"
        disp_gst_mxn = f"${gst_mxn:,.2f}"
        disp_ing_usd = f"${ing_usd*TC:,.2f} MXN equiv."
        disp_gst_usd = f"${gst_usd*TC:,.2f} MXN equiv."

    with r1:
        st.markdown("#### 🇲🇽 Pesos (MXN)")
        st.metric("📥 Ingresos", disp_ing_mxn)
        st.metric("📤 Gastos",   disp_gst_mxn,
                  delta=f"${ing_mxn-gst_mxn:+,.2f}", delta_color="normal" if ing_mxn>=gst_mxn else "inverse")
    with r2:
        st.markdown("#### 🇺🇸 Dólares (USD)")
        st.metric("📥 Ingresos", disp_ing_usd)
        st.metric("📤 Gastos",   disp_gst_usd,
                  delta=f"USD {ing_usd-gst_usd:+,.2f}", delta_color="normal" if ing_usd>=gst_usd else "inverse")
    st.caption("ℹ️ Equivalencias calculadas con el tipo de cambio configurado en el sidebar.")

    # ── Últimos 5 ingresos editables ──
    st.markdown("---")
    st.markdown("#### 📋 Últimos 5 ingresos")
    if ingresos.empty:
        st.info("Sin ingresos aún.")
    else:
        for _, ing in ingresos.head(5).iterrows():
            with st.expander(f"💸 {ing['descripcion']} — ${ing['monto']:,.2f} {ing['moneda']} — {str(ing['fecha'])[:10]}"):
                ni1, ni2 = st.columns(2)
                nim = ni1.number_input("Monto",   value=float(ing["monto"]), key=f"im_{ing['id']}", min_value=0.01)
                nid = ni2.text_input("Concepto",  value=ing["descripcion"],  key=f"id_{ing['id']}")
                bi1, bi2 = st.columns(2)
                if bi1.button("💾 Guardar",  key=f"ie_{ing['id']}"):
                    mdb().ingresos.update_one({"_id": _oid(ing["id"])},
                        {"$set": {"monto": nim, "descripcion": nid}})
                    mdb().cuentas.update_one({"_id": _oid(ing["cuenta_id"])}, {"$inc": {"saldo": nim-ing["monto"]}})
                    st.success("Actualizado."); st.rerun()
                if bi2.button("🗑️ Eliminar", key=f"id2_{ing['id']}"):
                    mdb().cuentas.update_one({"_id": _oid(ing["cuenta_id"])}, {"$inc": {"saldo": -ing["monto"]}})
                    mdb().ingresos.delete_one({"_id": _oid(ing["id"])}); st.rerun()

# ═══════════════════════════════════════════════════════════════════════════
# MIS CUENTAS
# ═══════════════════════════════════════════════════════════════════════════
elif page == "cuentas":
    st.markdown('<div class="sh">💳 Mis cuentas</div>', unsafe_allow_html=True)
    st.markdown('<div class="ss">Efectivo, débito y crédito en un solo lugar.</div>', unsafe_allow_html=True)

    with st.form("fc", clear_on_submit=True):
        cc1, cc2, cc3, cc4 = st.columns(4)
        nc = cc1.text_input("Nombre", placeholder="BBVA Débito")
        tc_c = cc2.selectbox("Tipo", ["efectivo","debito","credito"])
        mc_c = cc3.selectbox("Moneda", ["MXN","USD"])
        sc   = cc4.number_input("Saldo inicial", min_value=0.0, step=100.0, format="%.2f")
        ok_c = st.form_submit_button("➕ Agregar cuenta", use_container_width=True)

    if ok_c and nc:
        mdb().cuentas.insert_one({"nombre": nc, "tipo": tc_c, "moneda": mc_c, "saldo": sc})
        st.success(f"✅ Cuenta '{nc}' creada."); st.rerun()

    st.markdown("---")
    cuentas = cuentas_df()
    comp    = comprometido_pc()
    if cuentas.empty:
        st.info("Sin cuentas aún.")
    else:
        for _, c in cuentas.iterrows():
            committed  = comp.get(str(c["id"]),0)
            disponible = c["saldo"] - committed
            icon = TIPO_ICONO.get(c["tipo"],"💰")
            # Mostrar en moneda de vista
            saldo_d = c["saldo"]/TC if (moneda_vista=="USD" and c["moneda"]=="MXN") else (c["saldo"]*TC if (moneda_vista=="MXN" and c["moneda"]=="USD") else c["saldo"])
            with st.expander(f"{icon} **{c['nombre']}** — ${c['saldo']:,.2f} {c['moneda']}"):
                mc1, mc2, mc3 = st.columns(3)
                mc1.metric("Saldo actual",    f"${c['saldo']:,.2f} {c['moneda']}")
                mc2.metric("Comprometido",    f"${committed:,.2f}")
                mc3.metric("Disponible real", f"${disponible:,.2f}")
                nnom = st.text_input("Nombre", value=c["nombre"], key=f"cn_{c['id']}")
                nsal = st.number_input("Actualizar saldo", value=float(c["saldo"]),
                                        key=f"cs_{c['id']}", step=100.0, format="%.2f")
                bc1, bc2 = st.columns(2)
                if bc1.button("💾 Guardar",  key=f"ce_{c['id']}"):
                    mdb().cuentas.update_one({"_id": _oid(c["id"])}, {"$set": {"nombre": nnom, "saldo": nsal}})
                    st.success("Actualizado."); st.rerun()
                if bc2.button("🗑️ Eliminar", key=f"cd_{c['id']}"):
                    mdb().cuentas.delete_one({"_id": _oid(c["id"])}); st.rerun()

# ═══════════════════════════════════════════════════════════════════════════
# PAGOS FIJOS
# ═══════════════════════════════════════════════════════════════════════════
elif page == "pagos":
    st.markdown('<div class="sh">📆 Pagos fijos</div>', unsafe_allow_html=True)
    st.markdown('<div class="ss">Compromisos recurrentes — se descuentan de tu saldo disponible.</div>', unsafe_allow_html=True)

    cuentas = cuentas_df()
    if cuentas.empty: st.warning("Primero agrega una cuenta."); st.stop()
    opt_c = {f"{r['nombre']} ({r['tipo']}) {r['moneda']}": r["id"] for _, r in cuentas.iterrows()}

    with st.form("fp", clear_on_submit=True):
        pp1, pp2 = st.columns(2)
        np   = pp1.text_input("Nombre", placeholder="Netflix, CFE, Colegiatura…")
        mp   = pp2.number_input("Monto", min_value=0.01, step=50.0, format="%.2f")
        pp3, pp4, pp5 = st.columns(3)
        frp  = pp3.selectbox("Frecuencia", FRECUENCIAS, index=FRECUENCIAS.index("mensual"))
        vp   = pp4.date_input("Próx. vencimiento", value=date.today()+timedelta(days=15))
        cp   = pp5.selectbox("Cuenta", list(opt_c.keys()))
        ok_p = st.form_submit_button("💾 Guardar pago fijo", use_container_width=True)

    if ok_p and np and mp > 0:
        mdb().pagos_fijos.insert_one({"nombre": np, "monto": mp, "fecha_vence": str(vp),
                                       "frecuencia": frp, "cuenta_id": opt_c[cp], "pagado": 0})
        st.success(f"✅ '{np}' guardado."); st.rerun()

    st.markdown("---")
    pagos = pagos_df(); hoy = date.today()
    if pagos.empty:
        st.info("Sin pagos fijos aún.")
    else:
        def clsf(row):
            d = date.fromisoformat(row["fecha_vence"])
            if row["pagado"]:               return "pagado"
            elif d < hoy:                   return "vencido"
            elif d <= hoy+timedelta(days=5):return "proximo"
            else:                           return "ok"
        pagos["status"] = pagos.apply(clsf,axis=1)
        pagos["_o"]     = pagos["status"].map({"vencido":0,"proximo":1,"ok":2,"pagado":3})
        pagos = pagos.sort_values("_o")

        for _, p in pagos.iterrows():
            vence     = date.fromisoformat(p["fecha_vence"])
            dias      = (vence-hoy).days
            si        = STATUS_ICON[p["status"]]
            dlbl      = f"¡Venció hace {abs(dias)}d!" if dias<0 else ("¡HOY!" if dias==0 else f"en {dias}d")
            monto_d   = fmt(to_mxn(p["monto"],p["cuenta_moneda"]))

            with st.expander(f"{si} **{p['nombre']}** — {monto_d} — {FREQ_LBL.get(p['frecuencia'],'?')} — {dlbl}"):
                ep1,ep2,ep3 = st.columns(3)
                npn  = ep1.text_input("Nombre",      value=p["nombre"],       key=f"pn_{p['id']}")
                npm  = ep2.number_input("Monto",     value=float(p["monto"]), key=f"pm_{p['id']}", min_value=0.01)
                npf  = ep3.date_input("Vencimiento", value=vence,             key=f"pf_{p['id']}")
                npfr = st.selectbox("Frecuencia", FRECUENCIAS,
                          index=FRECUENCIAS.index(p["frecuencia"]) if p["frecuencia"] in FRECUENCIAS else 3,
                          key=f"pfr_{p['id']}")
                st.caption(f"Cuenta: {p['cuenta_nombre']} · {p.get('cuenta_moneda','MXN')}")
                pb1,pb2,pb3,pb4 = st.columns(4)
                if pb1.button("💾 Guardar", key=f"pe_{p['id']}"):
                    mdb().pagos_fijos.update_one({"_id": _oid(p["id"])},
                        {"$set": {"nombre": npn, "monto": npm, "fecha_vence": str(npf), "frecuencia": npfr}})
                    st.success("Actualizado."); st.rerun()
                lp = "↩️ Reabrir" if p["pagado"] else "✅ Pagado"
                if pb2.button(lp, key=f"pp_{p['id']}"):
                    mdb().pagos_fijos.update_one({"_id": _oid(p["id"])},
                        {"$set": {"pagado": 0 if p["pagado"] else 1}}); st.rerun()
                if pb3.button("📧 Aviso", key=f"pem_{p['id']}"):
                    ok_e = enviar_email(f"⚠️ Recordatorio: {p['nombre']}",
                        f"Hola Leslie 💚\n\nPago: {p['nombre']}\nMonto: ${p['monto']:,.2f}\n"
                        f"Vence: {p['fecha_vence']}\nFrecuencia: {p['frecuencia']}\n\nTu app 💚")
                    st.success("✅ Enviado.") if ok_e else st.error("Configura el correo primero.")
                if pb4.button("🗑️ Eliminar", key=f"pd_{p['id']}"):
                    mdb().pagos_fijos.delete_one({"_id": _oid(p["id"])}); st.rerun()

# ═══════════════════════════════════════════════════════════════════════════
# META DE AHORRO
# ═══════════════════════════════════════════════════════════════════════════
elif page == "meta":
    st.markdown('<div class="sh">🎯 Meta de ahorro</div>', unsafe_allow_html=True)
    st.markdown('<div class="ss">Define tu meta, fija un plazo y sigue tu progreso paso a paso.</div>', unsafe_allow_html=True)

    metas = metas_df()

    with st.expander("➕ Nueva meta", expanded=metas.empty):
        with st.form("fm", clear_on_submit=True):
            nm1,nm2 = st.columns(2)
            nmb  = nm1.text_input("¿Para qué ahorras?", placeholder="Fondo emergencia, viaje…")
            objm = nm2.number_input("Objetivo ($)", min_value=1.0, step=500.0, format="%.2f")
            nm3,nm4,nm5 = st.columns(3)
            fom   = nm3.date_input("Fecha objetivo", value=date.today()+timedelta(days=180))
            frm   = nm4.selectbox("¿Cada cuánto abonarás?", ["semanal","quincenal","mensual"])
            mpm   = nm5.number_input("Abono planeado ($)", min_value=0.0, step=100.0, format="%.2f")
            ok_m  = st.form_submit_button("Crear meta 🎯", use_container_width=True)
        if ok_m and nmb and objm > 0:
            mdb().meta_ahorro.insert_one({"nombre": nmb, "objetivo": objm, "acumulado": 0.0,
                                           "fecha_objetivo": str(fom), "frecuencia_abono": frm,
                                           "monto_abono_planeado": mpm})
            st.success(f"✅ Meta '{nmb}' creada. ¡Tú puedes!"); st.rerun()

    if metas.empty:
        st.info("Crea tu primera meta arriba 👆")
    else:
        for _, meta in metas.iterrows():
            pct   = min(meta["acumulado"]/meta["objetivo"],1.0) if meta["objetivo"]>0 else 0
            falta = meta["objetivo"] - meta["acumulado"]
            hoy_d = date.today()

            mh1,mh2,mh3 = st.columns([3,1.5,1.5])
            mh1.markdown(f"### 🎯 {meta['nombre']}")
            mh2.metric("Acumulado", fmt(meta["acumulado"]))
            mh3.metric("Faltan",    fmt(falta))
            st.progress(pct)
            st.markdown(f"<span class='tag tb'>{pct*100:.0f}% completado</span>",
                        unsafe_allow_html=True)

            # Fecha objetivo
            fo = meta.get("fecha_objetivo"); fo_str = str(fo) if fo else ""
            dias_restantes = None
            if fo_str and fo_str not in ["None","nan",""]:
                try:
                    fobj = date.fromisoformat(fo_str[:10])
                    dias_restantes = (fobj-hoy_d).days
                    tc_str = "tag tg" if dias_restantes>30 else ("tag ty" if dias_restantes>0 else "tag tr")
                    dias_txt = f"Quedan {dias_restantes} días" if dias_restantes>=0 else f"Venció hace {abs(dias_restantes)}d"
                    st.markdown(f"<span class='{tc_str}'>📅 {dias_txt} — {fo_str[:10]}</span>",
                                unsafe_allow_html=True)
                except: pass

            mab = float(meta.get("monto_abono_planeado") or 0)
            fab = str(meta.get("frecuencia_abono") or "semanal")
            if falta>0 and dias_restantes and dias_restantes>0 and mab>0:
                fd   = {"semanal":7,"quincenal":15,"mensual":30}.get(fab,30)
                ar   = max(dias_restantes//fd,1)
                nec  = falta/ar
                if mab>=nec: st.success(f"✅ Vas bien. Tu abono (${mab:,.0f}) cubre lo necesario (${nec:,.0f}/{fab}).")
                else:        st.warning(f"⚠️ Necesitas **${nec:,.0f}/{fab}** — tienes planeado ${mab:,.0f}. Faltan ${nec-mab:,.0f} más.")

            # Abonar
            with st.form(f"ab_{meta['id']}", clear_on_submit=True):
                ab1,ab2 = st.columns(2)
                mab2 = ab1.number_input("Abonar ($)", min_value=0.01, step=50.0,
                                        value=float(mab) if mab>0 else 100.0,
                                        key=f"abm_{meta['id']}", format="%.2f")
                fab2 = ab2.date_input("Fecha", value=hoy_d, key=f"abf_{meta['id']}")
                ok_ab = st.form_submit_button("💾 Registrar abono", use_container_width=True)
            if ok_ab and mab2>0:
                mdb().meta_ahorro.update_one({"_id": _oid(meta["id"])}, {"$inc": {"acumulado": mab2}})
                mdb().abonos_meta.insert_one({"meta_id": meta["id"], "fecha": str(fab2), "monto": mab2})
                st.success(f"✅ Abono de ${mab2:,.2f} registrado."); st.rerun()

            # Historial
            abonos = abonos_df(meta["id"])
            if not abonos.empty:
                st.markdown("##### 📅 Progreso de abonos")
                abc = abonos.copy()
                abc["fecha"] = pd.to_datetime(abc["fecha"])
                abc = abc.set_index("fecha")["monto"].cumsum().rename("Acumulado ($)")
                if moneda_vista=="USD": abc = abc/TC
                st.area_chart(abc, use_container_width=True, height=150, color="#4A6FA5")
                dh = abonos[["fecha","monto"]].rename(columns={"fecha":"Fecha","monto":"Abono ($)"}).copy()
                dh["Abono ($)"] = dh["Abono ($)"].apply(lambda x: fmt(x))
                st.dataframe(dh, use_container_width=True, hide_index=True)

            # Editar
            with st.expander("✏️ Editar meta"):
                with st.form(f"em_{meta['id']}"):
                    e1,e2 = st.columns(2)
                    emn = e1.text_input("Nombre",   value=meta["nombre"])
                    emo = e2.number_input("Objetivo", value=float(meta["objetivo"]), min_value=1.0, step=500.0)
                    e3,e4,e5 = st.columns(3)
                    fo_date = date.fromisoformat(fo_str[:10]) if fo_str and fo_str not in ["None","nan",""] else hoy_d+timedelta(days=180)
                    emf     = e3.date_input("Fecha objetivo", value=fo_date)
                    frq_o   = ["semanal","quincenal","mensual"]
                    cur_fr  = str(meta.get("frecuencia_abono") or "semanal")
                    emfr    = e4.selectbox("Frecuencia", frq_o, index=frq_o.index(cur_fr) if cur_fr in frq_o else 0)
                    empl    = e5.number_input("Abono planeado", value=float(meta.get("monto_abono_planeado") or 0), min_value=0.0, step=100.0)
                    ok_em   = st.form_submit_button("💾 Guardar cambios")
                if ok_em:
                    mdb().meta_ahorro.update_one({"_id": _oid(meta["id"])},
                        {"$set": {"nombre": emn, "objetivo": emo, "fecha_objetivo": str(emf),
                                  "frecuencia_abono": emfr, "monto_abono_planeado": empl}})
                    st.success("Meta actualizada."); st.rerun()

            if st.button("🗑️ Eliminar meta", key=f"md_{meta['id']}"):
                mdb().abonos_meta.delete_many({"meta_id": meta["id"]})
                mdb().meta_ahorro.delete_one({"_id": _oid(meta["id"])}); st.rerun()
            st.markdown("---")

# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════════════════
elif page == "config":
    st.markdown('<div class="sh">⚙️ Configuración</div>', unsafe_allow_html=True)
    st.markdown('<div class="ss">Ajusta preferencias y exporta tus datos.</div>', unsafe_allow_html=True)

    st.markdown("#### 📧 Correo para recordatorios")
    with st.form("fe"):
        fe1,fe2 = st.columns(2)
        snd = fe1.text_input("Tu correo Gmail",  value=st.session_state.email_sender)
        rcv = fe2.text_input("Correo destino",   value=st.session_state.email_receiver)
        with st.expander("🔐 App Password"):
            st.caption("myaccount.google.com → Seguridad → Contraseñas de aplicación")
            apw = st.text_input("App Password (16 dígitos)", value=st.session_state.email_app_password, type="password")
        ok_e = st.form_submit_button("💾 Guardar", use_container_width=True)
    if ok_e:
        st.session_state.email_sender       = snd
        st.session_state.email_receiver     = rcv
        st.session_state.email_app_password = apw
        st.session_state.email_configured   = bool(apw)
        st.success("✅ Configuración guardada.")

    st.markdown("---")
    st.markdown("#### 📥 Exportar datos")
    gastos = gastos_df(); ingresos = ingresos_df(); pagos = pagos_df()
    ec1,ec2,ec3 = st.columns(3)
    if not gastos.empty:
        ec1.download_button("📤 Gastos CSV",   gastos.to_csv(index=False).encode(),   "gastos.csv",      "text/csv", use_container_width=True)
    if not ingresos.empty:
        ec2.download_button("📤 Ingresos CSV", ingresos.to_csv(index=False).encode(), "ingresos.csv",    "text/csv", use_container_width=True)
    if not pagos.empty:
        ec3.download_button("📤 Pagos CSV",    pagos.to_csv(index=False).encode(),    "pagos_fijos.csv", "text/csv", use_container_width=True)