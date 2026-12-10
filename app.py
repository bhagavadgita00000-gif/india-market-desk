import html as H
import os
import time
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import engine as E

st.set_page_config(page_title="PPM Trading Desk · Parth Madhak", page_icon="📈", layout="wide")
for k in ("GIST_TOKEN", "GITHUB_TOKEN", "GIST_ID"):          # read-only viewer: the scanner itself runs in GitHub Actions
    try:
        if k in st.secrets: os.environ[k] = str(st.secrets[k])
    except Exception: pass
CFG = E.read_config(); C = {**E.DEFAULTS, **CFG}; FEES = {**E.DEFAULTS["fees"], **(CFG.get("fees") or {})}
IST = 19800
def ist(ts, f="%d %b %H:%M"): return time.strftime(f, time.gmtime(ts + IST))
def month_of(x): return x.get("month") or ist(x.get("closed", 0), "%Y-%m")
def inr(v): return ("-" if v < 0 else "") + "₹" + "{:,.0f}".format(abs(v))

st.markdown("""<style>
.stApp{background:radial-gradient(1100px 520px at 8% -8%,#1d2b57 0%,transparent 60%),radial-gradient(900px 480px at 100% 0%,#2c1760 0%,transparent 55%),#0a0f1e;color:#e8ecf5}
header[data-testid="stHeader"]{background:transparent} #MainMenu,footer{visibility:hidden}
.block-container{padding-top:1.1rem;max-width:1500px}
@keyframes fadeUp{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(25,195,125,.65)}70%{box-shadow:0 0 0 11px rgba(25,195,125,0)}100%{box-shadow:0 0 0 0 rgba(25,195,125,0)}}
@keyframes glow{0%,100%{box-shadow:0 0 16px rgba(124,92,255,.55)}50%{box-shadow:0 0 34px rgba(0,212,255,.8)}}
@keyframes shine{0%{background-position:0% 50%}100%{background-position:200% 50%}}
@keyframes scroll{from{transform:translateX(0)}to{transform:translateX(-50%)}}
.hero{display:flex;align-items:center;gap:18px;padding:18px 22px;border-radius:18px;background:linear-gradient(120deg,rgba(124,92,255,.24),rgba(0,212,255,.12));border:1px solid rgba(255,255,255,.09);animation:fadeUp .6s both}
.logo{width:70px;height:70px;border-radius:50%;padding:3px;background:conic-gradient(from 210deg,#7c5cff,#00d4ff,#19c37d,#7c5cff);animation:glow 3s ease-in-out infinite;flex:none}
.logo i{display:flex;align-items:center;justify-content:center;width:100%;height:100%;border-radius:50%;background:#0a0f1e;font-style:normal;font-weight:900;font-size:19px;letter-spacing:1px;color:#fff}
.ttl{font-size:31px;font-weight:800;line-height:1.1;background:linear-gradient(90deg,#fff,#9fd8ff,#c8b6ff,#fff);background-size:200% auto;-webkit-background-clip:text;background-clip:text;color:transparent;animation:shine 6s linear infinite}
.sub{color:#9aa6c4;font-size:13px;margin-top:4px}.sub b{color:#fff}
.pill{margin-left:auto;display:flex;align-items:center;gap:9px;padding:8px 15px;border-radius:999px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.1);font-size:13px;font-weight:600;white-space:nowrap}
.dot{width:10px;height:10px;border-radius:50%;background:#19c37d;animation:pulse 1.8s infinite}.dot.amber{background:#f5a524;animation:none}.dot.grey{background:#6b7694;animation:none}
.ticker{overflow:hidden;white-space:nowrap;margin:12px 0;border-radius:12px;background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.07);padding:9px 0}
.ticker div{display:inline-block;animation:scroll 55s linear infinite}.ticker span{margin:0 26px;font-size:13px;color:#cfd6ea}.up{color:#19c37d}.dn{color:#ff5d73}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:6px 0 14px}
.kpi{padding:14px 16px;border-radius:16px;background:linear-gradient(160deg,rgba(255,255,255,.08),rgba(255,255,255,.03));border:1px solid rgba(255,255,255,.08);animation:fadeUp .6s both;transition:transform .25s,border-color .25s}
.kpi:hover{transform:translateY(-4px);border-color:rgba(124,92,255,.7)}.kpi label{font-size:12px;color:#9aa6c4;display:block}.kpi b{font-size:25px;display:block;margin-top:2px}.kpi small{color:#9aa6c4}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(430px,1fr));gap:14px;margin:8px 0 14px}
.sig{border-radius:18px;padding:16px 18px;background:linear-gradient(165deg,rgba(255,255,255,.09),rgba(255,255,255,.03));border:1px solid rgba(255,255,255,.09);border-left:5px solid var(--c);animation:fadeUp .55s both;transition:transform .25s,box-shadow .25s}
.sig:hover{transform:translateY(-4px);box-shadow:0 14px 34px rgba(0,0,0,.45)}
.top{display:flex;align-items:center;gap:10px}.badge{padding:3px 11px;border-radius:8px;font-weight:800;font-size:12px;color:#06101e}.sym{font-size:21px;font-weight:800}.kind{color:#9aa6c4;font-size:12px;text-transform:uppercase;letter-spacing:1px}
.ring{margin-left:auto;width:58px;height:58px;border-radius:50%;background:conic-gradient(var(--c) calc(var(--p)*1%),rgba(255,255,255,.12) 0);display:flex;align-items:center;justify-content:center}
.ring b{display:flex;align-items:center;justify-content:center;width:46px;height:46px;border-radius:50%;background:#0f1630;font-size:13px}
.grid{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:14px 0 10px}.grid label{display:block;font-size:11px;color:#9aa6c4;text-transform:uppercase;letter-spacing:.6px}
.grid b{font-size:16px}.grid small{display:block;font-size:11px}.g{color:#19c37d}.r{color:#ff5d73}
.chips{display:flex;flex-wrap:wrap;gap:6px}.chip{font-size:11px;padding:3px 9px;border-radius:999px;background:rgba(25,195,125,.13);color:#9be8c6;border:1px solid rgba(25,195,125,.25)}
.empty{padding:26px;text-align:center;border-radius:16px;border:1px dashed rgba(255,255,255,.18);color:#9aa6c4;margin:8px 0 14px}
.funnel{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 10px}.fn{font-size:12px;padding:5px 12px;border-radius:999px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.09);color:#cfd6ea}.fn b{color:#fff}
.foot{margin:26px 0 8px;text-align:center;color:#7f8aa8;font-size:12px}.foot b{color:#cfd6ea}
</style>""", unsafe_allow_html=True)

@st.cache_data(ttl=20)
def get_state():
    try: return E.remote_state() or {"_error": "No saved state yet. The scanner has not run, or GIST_ID / GIST_TOKEN are missing in Streamlit Secrets."}
    except Exception as ex: return {"_error": "Could not read the saved state: " + repr(ex)}

@st.cache_data(ttl=90)
def bars_for(ysym):
    try: return E.fetch(ysym, "5m", "5d")[0] or []
    except Exception: return []

def net_of(x):
    """(net, charges, gross) of a closed trade; older records without charges are computed on the fly."""
    if x.get("net_rs") is not None: return x["net_rs"], x.get("charges", 0.0), x.get("pnl_rs", 0)
    q = x.get("qty") or 0
    if not q or x.get("exit") is None: g = x.get("pnl_rs") or 0; return g, 0.0, g
    s = 1 if x["side"] == "BUY" else -1
    ch = E.charges(x["kind"], q, *((x["entry"], x["exit"]) if s == 1 else (x["exit"], x["entry"])), f=FEES)["total"]
    g = q * s * (x["exit"] - x["entry"]); return g - ch, ch, g

def cdet_of(x):
    if x.get("cdet"): return x["cdet"]
    q = x.get("qty") or 0
    if not q or x.get("exit") is None: return {}
    s = 1 if x["side"] == "BUY" else -1
    d = E.charges(x["kind"], q, *((x["entry"], x["exit"]) if s == 1 else (x["exit"], x["entry"])), f=FEES); d.pop("total", None); return d

def style(fig, h=360):
    fig.update_layout(template="plotly_dark", height=h, margin=dict(l=10, r=10, t=40, b=10), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#cfd6ea"), legend=dict(orientation="h", y=-0.15), transition=dict(duration=500))
    fig.update_xaxes(gridcolor="rgba(255,255,255,.06)"); fig.update_yaxes(gridcolor="rgba(255,255,255,.06)")
    return fig

def kpi(label, value, sub="", cls="", delay=0):
    return f'<div class="kpi" style="animation-delay:{delay}s"><label>{label}</label><b class="{cls}">{value}</b><small>{sub}</small></div>'

def card(x, i=0):
    buy = x["side"] == "BUY"; col = "#19c37d" if buy else "#ff5d73"; p = round(x["prob"] * 100)
    chips = "".join('<span class="chip">✓ %s</span>' % H.escape(c) for c in x.get("checks", [])[:9])
    nn = x.get("net_now", x.get("pnl_rs", 0)) or 0; cls = "g" if nn >= 0 else "r"
    npf = x.get("net_profit", x.get("cap_profit", 0)); nls = x.get("net_loss", x.get("cap_loss", 0)); np2 = x.get("net_profit2", x.get("cap_profit2", 0))
    return f'''<div class="sig" style="--c:{col};--p:{p};animation-delay:{i*0.08}s">
<div class="top"><span class="badge" style="background:{col}">{x["side"]}</span><span class="sym">{H.escape(x["sym"])}</span><span class="kind">{x["kind"]} · {ist(x["created"])} IST</span><span class="ring"><b>{p}%</b></span></div>
<div class="grid">
<div><label>Entry</label><b>{x["entry"]:,.2f}</b><small>Qty {x.get("qty", "-")}</small></div>
<div><label>Target</label><b class="g">{x["target"]:,.2f}</b><small class="g">+{inr(npf)} net</small></div>
<div><label>Stop-loss</label><b class="r">{x["stop"]:,.2f}</b><small class="r">-{inr(nls)} net</small></div>
<div><label>Risk : Reward</label><b>1 : {x["rr"]:.1f}</b><small>after charges</small></div>
<div><label>Stretch</label><b>{x.get("target2", 0):,.2f}</b><small class="g">+{inr(np2)} net</small></div>
<div><label>Chance (stretch)</label><b>{round((x.get("p2") or 0) * 100)}%</b><small>of hitting it</small></div>
<div><label>Live price</label><b>{x["last"]:,.2f}</b><small class="{cls}">{inr(nn)} now</small></div>
<div><label>Expected value</label><b>{inr(x.get("ev_rs", 0))}</b><small>per trade</small></div></div>
<div class="chips">{chips}</div></div>'''

def open_table(rows):
    if not rows:
        st.info("Nothing here right now."); return
    st.dataframe(pd.DataFrame([{
        "Stock": x["sym"], "Action": x["side"], "Qty": x.get("qty"), "Entry": x["entry"], "Target": x["target"], "Net profit at target ₹": x.get("net_profit"),
        "Stretch": x.get("target2"), "Net profit at stretch ₹": x.get("net_profit2"), "Stop-loss": x["stop"], "Net loss at stop ₹": x.get("net_loss"), "R:R (net)": x["rr"],
        "Chance %": round(x["prob"] * 100), "Live": x["last"], "Net now ₹": x.get("net_now", 0), "Opened (IST)": ist(x["created"]),
        "Why": x["why"] + (" | News: " + x["headline"] if x.get("headline") else "")} for x in rows]), hide_index=True, width="stretch",
        column_config={"Chance %": st.column_config.ProgressColumn("Chance %", min_value=0, max_value=100, format="%d%%"), "Why": st.column_config.TextColumn(width="large")})

def signals_tab(S, kind):
    op = sorted([x for x in S["open"] if x["kind"] == kind], key=lambda x: -x["prob"])
    f = S.get("status", {}).get("funnel", {}).get(kind, {})
    if f:
        st.markdown('<div class="funnel"><span class="fn">Today so far →</span>' + "".join(f'<span class="fn">{n} <b>{f.get(k, 0)}</b></span>' for k, n in (
            ("setups", "patterns found"), ("confirm", "failed market/trend check"), ("rr", f"failed 1:{C['min_rr']:g} reward-risk"), ("prob", "below min. chance"), ("veto", "blocked by news/results"), ("ok", "passed all"))) + "</div>", unsafe_allow_html=True)
    if S.get("status", {}).get("halt") == ist(time.time(), "%Y-%m-%d") and kind == "intraday":
        st.warning("Intraday is paused for today: the daily loss limit was reached. No new intraday signals until tomorrow.")
    if not op:
        st.markdown('<div class="empty">🛡️ <b>No trade meets every confirmation and the 1:%g reward-risk right now.</b><br>Staying out is a position. The scanner keeps checking and will alert your phone.</div>' % C["min_rr"], unsafe_allow_html=True)
    else:
        for side in ("BUY", "SELL"):
            rows = [x for x in op if x["side"] == side]
            if rows:
                st.subheader(f"{side} signals"); st.markdown('<div class="cards">' + "".join(card(x, i) for i, x in enumerate(rows)) + "</div>", unsafe_allow_html=True)
        with st.expander("Table view"): open_table(op)
    with st.expander("Watchlist: setups that passed the pattern but failed probability / expected value"):
        open_table(S.get("watch", {}).get(kind, []))

@st.fragment(run_every=30)
def live():
    S = get_state()
    if "_error" in S:
        st.error(S["_error"]); return
    s = S.get("status", {}); age = time.time() - s.get("last_scan", 0); now = time.time()
    t = time.gmtime(now + IST); mins = t.tm_hour * 60 + t.tm_min; hours = t.tm_wday < 5 and 9 * 60 + 15 <= mins <= 15 * 60 + 30
    stale = hours and age > 1500
    dot, label = ("amber", "Scanner delayed") if stale else (("", "LIVE · market open") if s.get("market_open") else ("grey", "Market closed"))
    st.markdown(f'''<div class="hero"><div class="logo"><i>PPM</i></div><div><div class="ttl">PPM Trading Desk</div>
<div class="sub">by <b>Parth Madhak</b> · NSE scanner · 1:{C["min_rr"]:g} risk-reward · all P&amp;L after charges</div></div>
<div class="pill"><span class="dot {dot}"></span>{label} · scan {age / 60:.0f} min ago</div></div>''', unsafe_allow_html=True)
    items = [f'<span>{i["name"]} {i["price"]:,.2f} <b class="{"up" if i["chg"] >= 0 else "dn"}">{"▲" if i["chg"] >= 0 else "▼"} {abs(i["chg"]):.2f}%</b></span>' for i in S.get("indices", [])]
    mv = S.get("movers") or {}
    items += [f'<span>{m["sym"]} <b class="up">▲ {m["chg"]:.1f}%</b></span>' for m in mv.get("up", [])[:6]] + [f'<span>{m["sym"]} <b class="dn">▼ {abs(m["chg"]):.1f}%</b></span>' for m in mv.get("down", [])[:6]]
    if items: st.markdown('<div class="ticker"><div>' + "".join(items * 2) + "</div></div>", unsafe_allow_html=True)
    if stale: st.warning(f"The scanner has not reported for {age / 60:.0f} minutes during market hours. GitHub may be delaying it; check the Actions tab.")
    tot = s.get("fetch_ok", 0) + s.get("fetch_fail", 0)
    if tot > 20 and s.get("fetch_fail", 0) > 0.5 * tot: st.error("Yahoo Finance is rejecting most requests from the scanner, so data may be stale.")
    cl = S.get("closed", []); cur = ist(now, "%Y-%m"); today = ist(now, "%Y-%m-%d")
    mc = [x for x in cl if month_of(x) == cur]; tc = [x for x in cl if ist(x.get("closed", 0), "%Y-%m-%d") == today]
    mnet = sum(net_of(x)[0] for x in mc); tnet = sum(net_of(x)[0] for x in tc); mch = sum(net_of(x)[1] for x in mc)
    wins = [net_of(x)[0] for x in mc if net_of(x)[0] > 0]; loss = [-net_of(x)[0] for x in mc if net_of(x)[0] < 0]
    wr = 100 * len(wins) / (len(wins) + len(loss)) if wins or loss else None
    be = 100 * (sum(loss) / len(loss)) / (sum(wins) / len(wins) + sum(loss) / len(loss)) if wins and loss else 100 / (1 + C["min_rr"])
    st.markdown('<div class="kpis">' + kpi("Open signals", len(S["open"]), "intraday + swing") + kpi("Today net P/L", inr(tnet), f"{len(tc)} closed", "g" if tnet >= 0 else "r", .05)
                + kpi("This month net P/L", inr(mnet), "after all charges", "g" if mnet >= 0 else "r", .1) + kpi("Charges paid (month)", inr(mch), "STT, brokerage, GST…", "", .15)
                + kpi("Win rate", "–" if wr is None else f"{wr:.0f}%", f"break-even needs {be:.0f}%", "g" if wr is not None and wr >= be else "", .2) + "</div>", unsafe_allow_html=True)
    t1, t2, t3, t4, t5, t6 = st.tabs(["📊 Intraday", "🌙 Swing 2–3 days", "📈 Live chart", "💰 Performance", "🧠 Insights", "🔥 Movers"])
    with t1: signals_tab(S, "intraday")
    with t2: signals_tab(S, "swing")
    with t3:
        if not S["open"]: st.markdown('<div class="empty">Open a signal to see its live chart with entry, target and stop-loss lines.</div>', unsafe_allow_html=True)
        else:
            names = [f'{x["sym"]} · {x["side"]} · {x["kind"]}' for x in S["open"]]; pick = st.selectbox("Signal", names, key="chart_pick"); x = S["open"][names.index(pick)]
            b = bars_for(x["ysym"])
            if not b: st.info("Live prices for the chart could not be loaded from this server right now.")
            else:
                tt = pd.to_datetime([r[0] + IST for r in b], unit="s"); c = [r[4] for r in b]
                fig = go.Figure(go.Candlestick(x=tt, open=[r[1] for r in b], high=[r[2] for r in b], low=[r[3] for r in b], close=c, name=x["sym"],
                                               increasing_line_color="#19c37d", decreasing_line_color="#ff5d73"))
                fig.add_trace(go.Scatter(x=tt, y=E.ema(c, 20), name="EMA20", line=dict(color="#f5a524", width=1.5)))
                for y_, nm_, col in ((x["entry"], "Entry", "#9fd8ff"), (x["target"], "Target", "#19c37d"), (x.get("target2"), "Stretch", "#7ee2b8"), (x["stop"], "Stop-loss", "#ff5d73")):
                    if y_: fig.add_hline(y=y_, line_dash="dot", line_color=col, annotation_text=f"{nm_} {y_:,.2f}", annotation_position="right")
                fig.update_xaxes(rangebreaks=[dict(bounds=["sat", "mon"]), dict(bounds=[15.5, 9.25], pattern="hour")], rangeslider_visible=False)
                st.plotly_chart(style(fig, 520), width="stretch")
    with t4:
        months = sorted({month_of(x) for x in cl} | {cur}, reverse=True); sel = st.selectbox("Month", months, index=0, key="month_pick")
        rows = sorted([x for x in cl if month_of(x) == sel], key=lambda r: r.get("closed", 0))
        nets = [net_of(r) for r in rows]; gross = sum(n[2] for n in nets); chg = sum(n[1] for n in nets); net = sum(n[0] for n in nets)
        ti = sum(n[0] for r, n in zip(rows, nets) if r["kind"] == "intraday"); ts_ = sum(n[0] for r, n in zip(rows, nets) if r["kind"] != "intraday")
        tax = max(0, ti) * C["tax_intraday_pct"] / 100 + max(0, ts_) * C["tax_swing_pct"] / 100
        st.markdown('<div class="kpis">' + kpi("Gross P/L", inr(gross), f"{len(rows)} closed trades", "g" if gross >= 0 else "r") + kpi("Charges & taxes on trades", inr(-chg), "STT, brokerage, stamp, GST, DP", "r", .05)
                    + kpi("Net P/L after charges", inr(net), "your real result", "g" if net >= 0 else "r", .1)
                    + kpi("Estimated income tax", inr(-tax), "if profit; set rates in config.json" if not C["tax_intraday_pct"] else "on profit, estimate", "", .15)
                    + kpi("Take-home estimate", inr(net - tax), "net minus estimated tax", "g" if net - tax >= 0 else "r", .2) + "</div>", unsafe_allow_html=True)
        if not rows: st.markdown('<div class="empty">No closed trades in this month yet.</div>', unsafe_allow_html=True)
        else:
            a, b_ = st.columns(2); cum = []; run = 0
            for n in nets: run += n[0]; cum.append(run)
            fig = go.Figure(go.Scatter(x=[ist(r.get("closed", 0), "%d %b %H:%M") for r in rows], y=cum, mode="lines+markers", fill="tozeroy",
                                       line=dict(color="#19c37d" if cum[-1] >= 0 else "#ff5d73", width=3), fillcolor="rgba(124,92,255,.18)"))
            fig.update_layout(title="Equity curve (net, after charges)"); a.plotly_chart(style(fig), width="stretch")
            days = {}
            for r, n in zip(rows, nets): days[ist(r.get("closed", 0), "%d %b")] = days.get(ist(r.get("closed", 0), "%d %b"), 0) + n[0]
            fig = go.Figure(go.Bar(x=list(days), y=list(days.values()), marker_color=["#19c37d" if v >= 0 else "#ff5d73" for v in days.values()]))
            fig.update_layout(title="Daily net P/L"); b_.plotly_chart(style(fig), width="stretch")
            c1, c2, c3 = st.columns(3); cats = {}
            for r in rows: k = r["status"].split(" (")[0]; cats[k] = cats.get(k, 0) + 1
            fig = go.Figure(go.Pie(labels=list(cats), values=list(cats.values()), hole=.62, marker=dict(colors=["#19c37d", "#ff5d73", "#f5a524", "#7c5cff"])))
            fig.update_layout(title="How trades ended"); c1.plotly_chart(style(fig, 320), width="stretch")
            bys = {}
            for r, n in zip(rows, nets): bys[r["sym"]] = bys.get(r["sym"], 0) + n[0]
            top = sorted(bys.items(), key=lambda kv: -abs(kv[1]))[:8]
            fig = go.Figure(go.Bar(x=[k for k, _ in top], y=[v for _, v in top], marker_color=["#19c37d" if v >= 0 else "#ff5d73" for _, v in top]))
            fig.update_layout(title="Net P/L by stock"); c2.plotly_chart(style(fig, 320), width="stretch")
            comp = {}
            for r in rows:
                for k, v in cdet_of(r).items(): comp[k] = comp.get(k, 0) + v
            comp = {k: v for k, v in comp.items() if v > 0}
            fig = go.Figure(go.Pie(labels=[k.upper() if k in ("stt", "gst", "dp") else k.title() for k in comp], values=list(comp.values()), hole=.55))
            fig.update_layout(title="Where the charges went"); c3.plotly_chart(style(fig, 320), width="stretch")
            w_ = [n[0] for n in nets if n[0] > 0]; l_ = [-n[0] for n in nets if n[0] < 0]
            if w_ and l_: st.caption(f"Average win {inr(sum(w_) / len(w_))} · average loss {inr(sum(l_) / len(l_))} · you need to win {100 * (sum(l_) / len(l_)) / (sum(w_) / len(w_) + sum(l_) / len(l_)):.0f}% of trades to break even at these averages.")
            d = pd.DataFrame([{"Closed (IST)": ist(r.get("closed", 0)), "Stock": r["sym"], "Type": r["kind"], "Action": r["side"], "Qty": r.get("qty"), "Entry": r["entry"], "Exit": r.get("exit"),
                               "Result": r["status"], "Reason": r.get("reason", ""), "Gross ₹": round(n[2]), "Charges ₹": round(n[1], 2), "Net ₹": round(n[0])} for r, n in zip(rows, nets)][::-1])
            st.dataframe(d, hide_index=True, width="stretch", column_config={"Reason": st.column_config.TextColumn(width="large")})
            st.download_button("Download this month as CSV", d.to_csv(index=False).encode(), file_name=f"ppm_closed_trades_{sel}.csv", mime="text/csv")
        st.caption("Charges use the rates in config.json (Zerodha-style defaults). Intraday profit is taxed at your slab rate; swing (delivery) short-term gains at 20% + cess. Income-tax figures are rough estimates, not tax advice.")
    with t5:
        if not S["open"]: st.markdown('<div class="empty">Insights appear for stocks on the signal lists.</div>', unsafe_allow_html=True)
        for x in sorted(S["open"], key=lambda x: -x["prob"]):
            f = x.get("fund") or {}
            with st.expander(f"{x['sym']} · {x['side']} · {x['kind']} · {round(x['prob'] * 100)}% chance · 1:{x['rr']:.1f}"):
                if x.get("checks"): st.markdown('<div class="chips">' + "".join('<span class="chip">✓ %s</span>' % H.escape(c) for c in x["checks"]) + "</div>", unsafe_allow_html=True)
                st.write("**Latest headline:** " + (x.get("headline") or "none in the last 3 days") + f"  (sentiment score {x.get('news', 0):+d})")
                st.write("**Past-trend context:** " + x["why"])
                if x.get("scen"):
                    st.write("**Simulation under different conditions** (context tilt %+.2f; + = bullish for price)" % x.get("tilt", 0))
                    st.dataframe(pd.DataFrame([{"Scenario": n, "Chance of hitting target %": round(p * 100, 1), "Weight %": round(w_ * 100)} for n, p, w_ in x["scen"]]), hide_index=True, width="stretch")
                    st.caption("Inputs (-1 bearish to +1 bullish): " + ", ".join("%s %+.2f" % (k, v) for k, v in x.get("ctx", {}).items()))
                if f.get("fsum"): st.write("**Latest quarterly results & balance sheet (Screener, quarter %s):** %s" % (f.get("qlast", "?"), f["fsum"]))
                if f.get("results_soon"): st.warning("A new quarterly result may be announced during this trade. Results days can gap the price either way.")
                if f.get("ratios"): st.write("**Key ratios (Screener):** " + " · ".join(f"{k}: {v}" for k, v in f["ratios"].items()))
                c1, c2 = st.columns(2)
                c1.write("**Pros (Screener)**"); [c1.write("• " + p) for p in f.get("pros", [])] or c1.write("–")
                c2.write("**Cons (Screener)**"); [c2.write("• " + p) for p in f.get("cons", [])] or c2.write("–")
    with t6:
        if mv:
            a, b_ = st.columns(2)
            for col, key, nm, colr in ((a, "up", "Top gainers", "#19c37d"), (b_, "down", "Top losers", "#ff5d73")):
                fig = go.Figure(go.Bar(x=[m["chg"] for m in mv[key]][::-1], y=[m["sym"] for m in mv[key]][::-1], orientation="h", marker_color=colr)); fig.update_layout(title=nm)
                col.plotly_chart(style(fig, 380), width="stretch")
    st.markdown('<div class="foot">© <b>Parth Madhak</b> · <b>PPM</b> Trading Desk · Research tool, not investment advice. Estimates can be wrong; always use a stop-loss order with your broker.</div>', unsafe_allow_html=True)

with st.sidebar:
    st.markdown('<div class="logo" style="margin:4px 0 10px"><i>PPM</i></div>', unsafe_allow_html=True)
    st.header("Parth Madhak")
    st.caption("PPM Trading Desk")
    cap, lv = C["capital"], C["lev_intraday"]
    st.markdown(f"""**Your setup**
- Capital **₹{cap:,.0f}**, intraday leverage **{lv:g}x** (exposure ₹{cap * lv:,.0f})
- Intraday target **{C['target_intraday']:g}%** of capital = **₹{cap * C['target_intraday'] / 100:,.0f}** = price move **{C['target_intraday'] / lv:.2f}%**
- Stretch **{C['stretch_intraday']:g}%** = ₹{cap * C['stretch_intraday'] / 100:,.0f} (price move {C['stretch_intraday'] / lv:.2f}%)
- Swing target **{C['target_swing']:g}%**, stretch {C['stretch_swing']:g}% (price move, 3 sessions, delivery)
- Minimum risk:reward **1:{C['min_rr']:g}** after charges
- Minimum chance **{C['min_prob']:g}%**, daily loss limit **{C['daily_loss_limit_pct']:g}%** of capital""")
    st.markdown("""**Every trade must pass:** breakout, VWAP, EMA9/EMA20 trend, RSI, volume surge, daily trend, market direction and strength versus Nifty (swing: EMA20/50, MACD, RSI, 20-day breakout, volume, strong close). Then the simulation, history and news/results checks.""")
    st.caption("Fees assume a Zerodha-style plan. Change them in config.json to match your broker.")
live()
