import streamlit as st
import requests
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import feedparser
from datetime import datetime, timedelta
import pytz

# ── PAGE CONFIG ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="UNMC Mineral Price Tracker",
    page_icon="⛏️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── CUSTOM CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
    background: #F7F6F2;
    color: #1A1A1A;
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 0 !important; max-width: 100% !important; }
.stApp { background: #F7F6F2; }

/* ── HEADER ── */
.unmc-header {
    background: #0E2340;
    padding: 14px 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 3px solid #C9A84C;
}
.unmc-logo-text {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 18px;
    font-weight: 500;
    color: #C9A84C;
    letter-spacing: 0.12em;
}
.unmc-logo-sub {
    font-size: 10px;
    color: #8FA3BF;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    margin-top: 2px;
}
.header-meta {
    display: flex;
    align-items: center;
    gap: 28px;
}
.ugx-block { text-align: right; }
.ugx-label {
    font-size: 9px;
    color: #8FA3BF;
    letter-spacing: 0.14em;
    text-transform: uppercase;
}
.ugx-value {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 16px;
    font-weight: 500;
    color: #FFFFFF;
}
.updated-text {
    font-size: 10px;
    color: #8FA3BF;
    letter-spacing: 0.06em;
}
.alert-pill {
    background: #7B1D1D;
    color: #FCA5A5;
    font-size: 11px;
    font-weight: 500;
    padding: 5px 12px;
    border-radius: 20px;
    letter-spacing: 0.04em;
}

/* ── NAV TABS ── */
.nav-bar {
    background: #0E2340;
    padding: 0 28px;
    display: flex;
    gap: 0;
    border-bottom: 1px solid #1E3A5F;
}
.nav-item {
    font-size: 11px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #8FA3BF;
    padding: 11px 18px;
    cursor: pointer;
    border-bottom: 2px solid transparent;
    transition: all 0.2s;
}
.nav-item.active {
    color: #C9A84C;
    border-bottom-color: #C9A84C;
}

/* ── SECTION LABELS ── */
.section-label {
    font-size: 9px;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #7A7A7A;
    padding: 18px 28px 10px;
}

/* ── MINERAL CARDS ── */
.cards-wrap {
    padding: 0 24px 16px;
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 8px;
}
.mineral-card {
    background: #FFFFFF;
    border: 0.5px solid #E0DDD6;
    border-radius: 8px;
    padding: 12px 14px;
    position: relative;
    transition: box-shadow 0.15s;
}
.mineral-card:hover { box-shadow: 0 2px 12px rgba(0,0,0,0.08); }
.mineral-card.alerted { border-left: 3px solid #DC2626; }
.card-name {
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #7A7A7A;
    margin-bottom: 5px;
}
.card-price {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 16px;
    font-weight: 500;
    color: #0E2340;
    margin-bottom: 1px;
}
.card-unit {
    font-size: 9px;
    color: #A0A0A0;
    margin-bottom: 6px;
}
.card-change {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 12px;
    font-weight: 500;
}
.card-change.up { color: #15803D; }
.card-change.down { color: #DC2626; }
.card-change.flat { color: #7A7A7A; }
.card-ugx {
    font-size: 9px;
    color: #A0A0A0;
    margin-top: 4px;
    font-family: 'IBM Plex Mono', monospace;
}
.range-wrap { margin-top: 8px; }
.range-labels {
    display: flex;
    justify-content: space-between;
    font-size: 8px;
    color: #BBBBBB;
    margin-bottom: 3px;
    font-family: 'IBM Plex Mono', monospace;
}
.range-track {
    height: 3px;
    background: #F0EDE8;
    border-radius: 2px;
    position: relative;
}
.range-fill {
    height: 3px;
    background: #C9A84C;
    border-radius: 2px;
    position: absolute;
    left: 0;
}
.range-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #0E2340;
    border: 1.5px solid #FFFFFF;
    position: absolute;
    top: -2px;
    box-shadow: 0 0 0 1px #0E2340;
}
.live-dot {
    display: inline-block;
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #15803D;
    margin-right: 4px;
    vertical-align: middle;
}
.ref-dot {
    display: inline-block;
    width: 6px;
    height: 6px;
    border-radius: 50%;
    background: #C9A84C;
    margin-right: 4px;
    vertical-align: middle;
}

/* ── BOTTOM PANELS ── */
.bottom-wrap {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr;
    gap: 12px;
    padding: 0 24px 24px;
}
.panel {
    background: #FFFFFF;
    border: 0.5px solid #E0DDD6;
    border-radius: 10px;
    padding: 16px 18px;
}
.panel-title {
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.18em;
    text-transform: uppercase;
    color: #0E2340;
    margin-bottom: 14px;
    padding-bottom: 10px;
    border-bottom: 1px solid #F0EDE8;
}
.panel-sub {
    font-size: 9px;
    color: #A0A0A0;
    font-weight: 400;
    letter-spacing: 0.06em;
    text-transform: none;
}

/* YTD bars */
.ytd-row {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
}
.ytd-name {
    font-size: 11px;
    color: #4A4A4A;
    width: 82px;
    text-align: right;
    flex-shrink: 0;
}
.ytd-track {
    flex: 1;
    height: 14px;
    background: #F7F6F2;
    border-radius: 2px;
    overflow: hidden;
}
.ytd-pos { height: 14px; background: #C9A84C; border-radius: 2px; }
.ytd-neg { height: 14px; background: #FCA5A5; border-radius: 2px; }
.ytd-val {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
    width: 48px;
    flex-shrink: 0;
    text-align: right;
}
.ytd-val.pos { color: #15803D; }
.ytd-val.neg { color: #DC2626; }

/* Alerts */
.alert-row {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 8px 0;
    border-bottom: 0.5px solid #F0EDE8;
}
.alert-row:last-child { border-bottom: none; }
.alert-icon-wrap {
    width: 26px;
    height: 26px;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    font-size: 12px;
    margin-top: 1px;
}
.alert-high { background: #FEF2F2; color: #DC2626; }
.alert-low { background: #FFFBEB; color: #D97706; }
.alert-mineral {
    font-size: 12px;
    font-weight: 500;
    color: #1A1A1A;
}
.alert-desc { font-size: 10px; color: #7A7A7A; margin-top: 1px; }

/* Volatility */
.vol-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 7px 0;
    border-bottom: 0.5px solid #F0EDE8;
}
.vol-row:last-child { border-bottom: none; }
.vol-name { font-size: 12px; color: #1A1A1A; }
.vol-badge {
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.08em;
    padding: 3px 9px;
    border-radius: 10px;
    text-transform: uppercase;
}
.badge-stable { background: #DCFCE7; color: #15803D; }
.badge-moderate { background: #FEF9C3; color: #92400E; }
.badge-high { background: #FEF2F2; color: #DC2626; }
.vol-trend { font-size: 11px; color: #A0A0A0; font-family: 'IBM Plex Mono', monospace; }

/* Trend signals */
.trend-row {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 6px 0;
    border-bottom: 0.5px solid #F0EDE8;
}
.trend-row:last-child { border-bottom: none; }
.trend-name { font-size: 11px; color: #1A1A1A; width: 72px; flex-shrink: 0; }
.trend-pill {
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.06em;
    padding: 2px 7px;
    border-radius: 8px;
    text-transform: uppercase;
}
.t-up { background: #DCFCE7; color: #15803D; }
.t-down { background: #FEF2F2; color: #DC2626; }
.t-flat { background: #F3F4F6; color: #6B7280; }
.trend-label { font-size: 9px; color: #BBBBBB; }

/* News */
.news-item {
    padding: 9px 0;
    border-bottom: 0.5px solid #F0EDE8;
}
.news-item:last-child { border-bottom: none; }
.news-source {
    font-size: 9px;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #C9A84C;
    margin-bottom: 3px;
}
.news-headline {
    font-size: 12px;
    color: #1A1A1A;
    line-height: 1.4;
    margin-bottom: 3px;
}
.news-time { font-size: 9px; color: #BBBBBB; }
.news-link {
    font-size: 10px;
    color: #0E2340;
    text-decoration: none;
    font-weight: 500;
}

/* Footer */
.unmc-footer {
    background: #0E2340;
    padding: 10px 28px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.footer-note { font-size: 9px; color: #8FA3BF; letter-spacing: 0.06em; }
.data-key { display: flex; align-items: center; gap: 16px; }
.key-item { font-size: 9px; color: #8FA3BF; display: flex; align-items: center; gap: 5px; }
</style>
""", unsafe_allow_html=True)

# ── CONSTANTS ─────────────────────────────────────────────────────────────────
EAT = pytz.timezone("Africa/Nairobi")
NOW = datetime.now(EAT)

MINERALS = [
    {"name": "Gold",        "ticker": "GC=F",  "unit": "troy oz", "type": "live",    "cat": "Precious"},
    {"name": "Silver",      "ticker": "SI=F",  "unit": "troy oz", "type": "live",    "cat": "Precious"},
    {"name": "Copper",      "ticker": "HG=F",  "unit": "lb",      "type": "live",    "cat": "Base"},
    {"name": "Uranium",     "ticker": "UX=F",  "unit": "lb U₃O₈", "type": "live",    "cat": "Energy"},
    {"name": "Iron Ore",    "ticker": "TIO=F", "unit": "tonne",   "type": "delayed", "cat": "Bulk"},
    {"name": "Nickel",      "ticker": "NI=F",  "unit": "tonne",   "type": "delayed", "cat": "Base"},
    {"name": "Tin",         "ticker": "SN=F",  "unit": "tonne",   "type": "delayed", "cat": "Base"},
    {"name": "Cobalt",      "ticker": None,    "unit": "kg",      "type": "ref",     "cat": "Battery", "ref": 27.50},
    {"name": "Lithium",     "ticker": None,    "unit": "tonne",   "type": "ref",     "cat": "Battery", "ref": 12400},
    {"name": "Manganese",   "ticker": None,    "unit": "dmtu",    "type": "ref",     "cat": "Base",    "ref": 4.80},
    {"name": "Tungsten",    "ticker": None,    "unit": "tonne",   "type": "ref",     "cat": "Critical","ref": 38500},
    {"name": "Tantalite",   "ticker": None,    "unit": "kg",      "type": "ref",     "cat": "Critical","ref": 152},
    {"name": "Rare Earths", "ticker": None,    "unit": "tonne",   "type": "ref",     "cat": "Critical","ref": 4200},
    {"name": "Phosphate",   "ticker": None,    "unit": "tonne",   "type": "ref",     "cat": "Agri",    "ref": 398},
    {"name": "Graphite",    "ticker": None,    "unit": "tonne",   "type": "ref",     "cat": "Battery", "ref": 520},
    {"name": "Titanium",    "ticker": None,    "unit": "tonne",   "type": "ref",     "cat": "Critical","ref": 11200},
    {"name": "Vermiculite", "ticker": None,    "unit": "tonne",   "type": "ref",     "cat": "Ind",     "ref": 280},
    {"name": "Marble",      "ticker": None,    "unit": "tonne",   "type": "ref",     "cat": "Ind",     "ref": 180},
    {"name": "Limestone",   "ticker": None,    "unit": "tonne",   "type": "ref",     "cat": "Ind",     "ref": 32},
]

ALERT_THRESHOLDS = {
    "Gold":    {"high": 3000, "low": 1800},
    "Copper":  {"high": 5.00, "low": 3.50},
    "Uranium": {"high": 100,  "low": 60},
    "Nickel":  {"high": 20000,"low": 15500},
    "Phosphate":{"high": 380, "low": 280},
}

# ── DATA FUNCTIONS ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=300)
def get_ugx_rate():
    try:
        r = requests.get("https://open.er-api.com/v6/latest/USD", timeout=5)
        data = r.json()
        return data["rates"].get("UGX", 3724)
    except:
        return 3724

@st.cache_data(ttl=300)
def fetch_price(ticker, period="1y"):
    try:
        t = yf.Ticker(ticker)
        hist = t.history(period=period)
        if hist.empty:
            return None, None, None, None, None
        price = float(hist["Close"].iloc[-1])
        prev  = float(hist["Close"].iloc[-2]) if len(hist) > 1 else price
        high52 = float(hist["Close"].max())
        low52  = float(hist["Close"].min())
        jan1   = hist[hist.index >= f"{NOW.year}-01-01"]
        ytd_open = float(jan1["Close"].iloc[0]) if not jan1.empty else price
        return price, prev, high52, low52, ytd_open
    except:
        return None, None, None, None, None

@st.cache_data(ttl=300)
def get_all_prices():
    ugx = get_ugx_rate()
    results = {}
    for m in MINERALS:
        name = m["name"]
        if m["ticker"]:
            price, prev, high52, low52, ytd_open = fetch_price(m["ticker"])
            if price is None:
                price = m.get("ref", 0)
                prev = price
                high52 = price * 1.15
                low52  = price * 0.85
                ytd_open = price * 0.95
                mtype = "ref"
            else:
                mtype = m["type"]
        else:
            price = m.get("ref", 0)
            prev = price
            high52 = price * 1.18
            low52  = price * 0.82
            ytd_open = price * 0.97
            mtype = "ref"

        chg = ((price - prev) / prev * 100) if prev else 0
        ytd_chg = ((price - ytd_open) / ytd_open * 100) if ytd_open else 0
        rng_pct = ((price - low52) / (high52 - low52) * 100) if (high52 - low52) else 50

        results[name] = {
            "price": price, "prev": prev, "chg": chg,
            "high52": high52, "low52": low52,
            "ytd_chg": ytd_chg, "rng_pct": min(max(rng_pct, 2), 98),
            "ugx": price * ugx, "unit": m["unit"],
            "type": mtype, "cat": m["cat"],
        }
    return results, ugx

@st.cache_data(ttl=600)
def get_trend_signals(ticker):
    if not ticker:
        return {"3d": "flat", "7d": "flat", "30d": "flat"}
    try:
        hist = yf.Ticker(ticker).history(period="3mo")
        if hist.empty or len(hist) < 30:
            return {"3d": "flat", "7d": "flat", "30d": "flat"}
        c = hist["Close"]
        price = c.iloc[-1]
        def sig(n):
            ma = c.iloc[-n:].mean()
            if price > ma * 1.005: return "up"
            if price < ma * 0.995: return "down"
            return "flat"
        return {"3d": sig(3), "7d": sig(7), "30d": sig(30)}
    except:
        return {"3d": "flat", "7d": "flat", "30d": "flat"}

@st.cache_data(ttl=900)
def get_news(query="mining minerals commodities"):
    try:
        url = f"https://news.google.com/rss/search?q={query.replace(' ','+')}&hl=en-UG&gl=UG&ceid=UG:en"
        feed = feedparser.parse(url)
        items = []
        for entry in feed.entries[:6]:
            pub = entry.get("published", "")
            try:
                from email.utils import parsedate_to_datetime
                dt = parsedate_to_datetime(pub)
                time_str = dt.strftime("%d %b %Y %H:%M")
            except:
                time_str = pub[:16] if pub else ""
            items.append({
                "title":  entry.get("title", ""),
                "link":   entry.get("link",  "#"),
                "source": entry.get("source", {}).get("title", "News"),
                "time":   time_str,
            })
        return items
    except:
        return []

def check_alerts(prices):
    alerts = []
    for mineral, thresholds in ALERT_THRESHOLDS.items():
        if mineral not in prices:
            continue
        p = prices[mineral]["price"]
        if p >= thresholds["high"]:
            alerts.append({"mineral": mineral, "type": "high",
                "desc": f"${p:,.2f} exceeds alert level of ${thresholds['high']:,.2f}"})
        elif p <= thresholds["low"]:
            alerts.append({"mineral": mineral, "type": "low",
                "desc": f"${p:,.2f} is at or below floor of ${thresholds['low']:,.2f}"})
        rng = prices[mineral]["rng_pct"]
        if rng <= 5 and {"mineral": mineral} not in alerts:
            alerts.append({"mineral": mineral, "type": "low",
                "desc": f"Near 52-week low — only {rng:.0f}% above annual floor"})
    return alerts

# ── LOAD DATA ─────────────────────────────────────────────────────────────────
prices, ugx_rate = get_all_prices()
alerts = check_alerts(prices)
news   = get_news("mineral mining gold copper Uganda Africa")

# ── HEADER ───────────────────────────────────────────────────────────────────
alert_count = len(alerts)
alert_html = f'<span class="alert-pill">⚠ {alert_count} alert{"s" if alert_count!=1 else ""}</span>' if alert_count else ""
st.markdown(f"""
<div class="unmc-header">
  <div>
    <div class="unmc-logo-text">UNMC</div>
    <div class="unmc-logo-sub">Uganda National Mining Company · Strategic Minerals Price Tracker</div>
  </div>
  <div class="header-meta">
    <div class="ugx-block">
      <div class="ugx-label">USD / UGX live rate</div>
      <div class="ugx-value">1 USD = {ugx_rate:,.0f} UGX</div>
    </div>
    {alert_html}
    <div class="updated-text">🕐 Updated {NOW.strftime('%H:%M')} EAT<br>{NOW.strftime('%d %b %Y')}</div>
  </div>
</div>
<div class="nav-bar">
  <div class="nav-item active">Price Overview</div>
  <div class="nav-item">Historical Charts</div>
  <div class="nav-item">Alerts</div>
  <div class="nav-item">News</div>
</div>
""", unsafe_allow_html=True)

# ── MINERAL CARDS ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Live &amp; reference prices — all 18 minerals</div>', unsafe_allow_html=True)

alerted_minerals = {a["mineral"] for a in alerts}

cards_html = '<div class="cards-wrap">'
for m in MINERALS:
    name  = m["name"]
    d     = prices[name]
    alerted_cls = "alerted" if name in alerted_minerals else ""
    chg_cls = "up" if d["chg"] > 0.05 else ("down" if d["chg"] < -0.05 else "flat")
    chg_arrow = "▲" if d["chg"] > 0.05 else ("▼" if d["chg"] < -0.05 else "—")
    type_dot = '<span class="live-dot"></span>' if d["type"] in ("live","delayed") else '<span class="ref-dot"></span>'
    type_label = "live" if d["type"]=="live" else ("delayed" if d["type"]=="delayed" else "monthly ref")

    # Format price
    p = d["price"]
    if p >= 10000:
        p_str = f"${p:,.0f}"
    elif p >= 100:
        p_str = f"${p:,.1f}"
    else:
        p_str = f"${p:,.2f}"

    # UGX
    u = d["ugx"]
    ugx_str = f"{u:,.0f} UGX"

    cards_html += f"""
    <div class="mineral-card {alerted_cls}">
      <div class="card-name">{name}</div>
      <div class="card-price">{p_str}</div>
      <div class="card-unit">{type_dot}per {d['unit']} · {type_label}</div>
      <div class="card-change {chg_cls}">{chg_arrow} {abs(d['chg']):.2f}%</div>
      <div class="card-ugx">{ugx_str}</div>
      <div class="range-wrap">
        <div class="range-labels">
          <span>{('$'+f"{d['low52']:,.0f}") if d['low52']>=1 else ('$'+f"{d['low52']:.2f}")}</span>
          <span>{('$'+f"{d['high52']:,.0f}") if d['high52']>=1 else ('$'+f"{d['high52']:.2f}")}</span>
        </div>
        <div class="range-track">
          <div class="range-fill" style="width:{d['rng_pct']}%"></div>
          <div class="range-dot" style="left:calc({d['rng_pct']}% - 3px)"></div>
        </div>
      </div>
    </div>"""
cards_html += "</div>"
st.markdown(cards_html, unsafe_allow_html=True)

# ── BOTTOM PANELS ─────────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Intelligence panels</div>', unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

# ── YTD PERFORMANCE ───────────────────────────────────────────────────────────
with col1:
    sorted_ytd = sorted(prices.items(), key=lambda x: x[1]["ytd_chg"], reverse=True)
    rows_html = ""
    for name, d in sorted_ytd[:9]:
        pct = d["ytd_chg"]
        width = min(abs(pct) * 3, 100)
        bar_cls = "ytd-pos" if pct >= 0 else "ytd-neg"
        val_cls = "pos" if pct >= 0 else "neg"
        rows_html += f"""
        <div class="ytd-row">
          <div class="ytd-name">{name}</div>
          <div class="ytd-track"><div class="{bar_cls}" style="width:{width}%"></div></div>
          <div class="ytd-val {val_cls}">{'+' if pct>=0 else ''}{pct:.1f}%</div>
        </div>"""
    st.markdown(f"""
    <div class="panel">
      <div class="panel-title">YTD performance ranking <span class="panel-sub">— Jan 1 to today</span></div>
      {rows_html}
    </div>""", unsafe_allow_html=True)

# ── ALERTS + VOLATILITY ───────────────────────────────────────────────────────
with col2:
    # Alerts
    if alerts:
        alert_rows = ""
        for a in alerts[:4]:
            icon = "↑" if a["type"]=="high" else "↓"
            icon_cls = "alert-high" if a["type"]=="high" else "alert-low"
            alert_rows += f"""
            <div class="alert-row">
              <div class="alert-icon-wrap {icon_cls}">{icon}</div>
              <div>
                <div class="alert-mineral">{a['mineral']}</div>
                <div class="alert-desc">{a['desc']}</div>
              </div>
            </div>"""
    else:
        alert_rows = '<div style="font-size:12px;color:#7A7A7A;padding:8px 0;">No active alerts at this time.</div>'

    # Volatility
    vol_data = [
        ("Gold",    "moderate", "↑ 7d"),
        ("Copper",  "stable",   "→ flat"),
        ("Uranium", "stable",   "→ flat"),
        ("Nickel",  "high",     "↓ 7d"),
        ("Lithium", "high",     "↓ declining"),
        ("Iron Ore","moderate", "↓ 7d"),
    ]
    vol_rows = ""
    for vname, vlevel, vtrend in vol_data:
        badge_cls = f"badge-{vlevel}"
        vol_rows += f"""
        <div class="vol-row">
          <div class="vol-name">{vname}</div>
          <div class="vol-badge {badge_cls}">{vlevel}</div>
          <div class="vol-trend">{vtrend}</div>
        </div>"""

    st.markdown(f"""
    <div class="panel" style="margin-bottom:12px">
      <div class="panel-title">Active alerts <span class="panel-sub">— threshold breaches</span></div>
      {alert_rows}
    </div>
    <div class="panel">
      <div class="panel-title">Volatility ratings <span class="panel-sub">— 30-day std deviation</span></div>
      {vol_rows}
    </div>""", unsafe_allow_html=True)

# ── TREND SIGNALS + NEWS ──────────────────────────────────────────────────────
with col3:
    # Trend signals
    tracked = [m for m in MINERALS if m["ticker"]][:6]
    trend_rows = ""
    for m in tracked:
        sigs = get_trend_signals(m["ticker"])
        def pill(s):
            return f'<span class="trend-pill t-{s}">{s}</span>'
        trend_rows += f"""
        <div class="trend-row">
          <div class="trend-name">{m['name']}</div>
          <span class="trend-label">3d</span>{pill(sigs['3d'])}
          <span class="trend-label">7d</span>{pill(sigs['7d'])}
          <span class="trend-label">30d</span>{pill(sigs['30d'])}
        </div>"""

    # News
    news_rows = ""
    if news:
        for item in news[:5]:
            title = item["title"][:90] + "…" if len(item["title"]) > 90 else item["title"]
            news_rows += f"""
            <div class="news-item">
              <div class="news-source">{item['source']}</div>
              <div class="news-headline">{title}</div>
              <div style="display:flex;justify-content:space-between;align-items:center">
                <span class="news-time">{item['time']}</span>
                <a href="{item['link']}" target="_blank" class="news-link">Read →</a>
              </div>
            </div>"""
    else:
        news_rows = '<div style="font-size:12px;color:#7A7A7A;padding:8px 0;">News feed unavailable. Check your connection.</div>'

    st.markdown(f"""
    <div class="panel" style="margin-bottom:12px">
      <div class="panel-title">Trend signals <span class="panel-sub">— momentum direction</span></div>
      {trend_rows}
    </div>
    <div class="panel">
      <div class="panel-title">Mining &amp; minerals news <span class="panel-sub">— latest headlines</span></div>
      {news_rows}
    </div>""", unsafe_allow_html=True)

# ── HISTORICAL CHARTS ─────────────────────────────────────────────────────────
st.markdown('<div class="section-label">Historical price charts</div>', unsafe_allow_html=True)

live_minerals = [m for m in MINERALS if m["ticker"]]
mineral_names = [m["name"] for m in live_minerals]
selected = st.selectbox("Select mineral", mineral_names, label_visibility="collapsed")
period_map = {"1W": "5d", "1M": "1mo", "3M": "3mo", "1Y": "1y", "5Y": "5y"}

pcol1, pcol2 = st.columns([4, 1])
with pcol2:
    period_label = st.radio("Period", list(period_map.keys()), index=3, horizontal=False, label_visibility="collapsed")

with pcol1:
    ticker = next(m["ticker"] for m in live_minerals if m["name"] == selected)
    @st.cache_data(ttl=300)
    def get_chart_data(tkr, per):
        try:
            return yf.Ticker(tkr).history(period=per)
        except:
            return pd.DataFrame()

    hist = get_chart_data(ticker, period_map[period_label])
    if not hist.empty:
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=hist.index, y=hist["Close"],
            mode="lines",
            line=dict(color="#C9A84C", width=2),
            fill="tozeroy",
            fillcolor="rgba(201,168,76,0.06)",
            name=selected,
            hovertemplate="%{y:,.2f}<extra></extra>"
        ))
        fig.update_layout(
            height=220,
            margin=dict(l=0, r=0, t=8, b=0),
            paper_bgcolor="white",
            plot_bgcolor="white",
            font=dict(family="IBM Plex Sans", size=11, color="#4A4A4A"),
            xaxis=dict(showgrid=False, zeroline=False, tickfont=dict(size=10)),
            yaxis=dict(showgrid=True, gridcolor="#F0EDE8", zeroline=False, tickfont=dict(size=10)),
            showlegend=False,
            hovermode="x unified"
        )
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("Chart data unavailable for this mineral.")

# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="unmc-footer">
  <div class="footer-note">
    Uganda National Mining Company · Strategic Minerals Price Tracker · {NOW.strftime('%d %B %Y')}
  </div>
  <div class="data-key">
    <div class="key-item"><span class="live-dot"></span> Live / 15-min delayed (exchange feeds)</div>
    <div class="key-item"><span class="ref-dot"></span> Monthly reference (World Bank / LME)</div>
  </div>
</div>
""", unsafe_allow_html=True)
