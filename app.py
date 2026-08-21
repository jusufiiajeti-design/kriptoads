import os
import re
import sqlite3
import hashlib
import secrets
import time
import math
import random
import io
import csv
import json
import datetime as _dt
from datetime import timedelta
from functools import wraps

from flask import (Flask, request, redirect, url_for, session,
                   render_template, flash, jsonify, Response)

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "data.db")

app = Flask(__name__)
app.permanent_session_lifetime = timedelta(days=30)

_keyfile = os.path.join(BASE, ".secret_key")
if os.path.exists(_keyfile):
    with open(_keyfile) as f:
        app.secret_key = f.read().strip()
else:
    _k = secrets.token_hex(32)
    with open(_keyfile, "w") as f:
        f.write(_k)
    app.secret_key = _k


# ---- template-at e fuqizuara brenda (një skedar i vetëm) ----
import jinja2
TEMPLATES = {
    'base.html': '<!doctype html>\n<html lang="sq">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{% block title %}KriptoAds{% endblock %}</title>\n<style>\n:root{--bg:#0a0f1e;--card:#121a2e;--line:#22304f;--txt:#e9edf5;--muted:#8b98b8;--gold:#f7b733;--green:#2ecc71;--red:#ff6b6b}\n*{box-sizing:border-box;margin:0;padding:0}\nbody{font-family:"Segoe UI",system-ui,-apple-system,sans-serif;background:radial-gradient(1200px 600px at 80% -10%,#1a2440 0%,var(--bg) 60%);color:var(--txt);min-height:100vh}\nnav{background:rgba(10,15,30,.85);border-bottom:1px solid var(--line);position:sticky;top:0;backdrop-filter:blur(8px);z-index:5}\n.nav-in{max-width:1000px;margin:0 auto;padding:12px 16px;display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}\n.logo{font-weight:800;font-size:20px;color:var(--txt);text-decoration:none}\n.logo span{color:var(--gold)}\n.links{display:flex;gap:14px;align-items:center;flex-wrap:wrap}\n.links a{color:var(--muted);text-decoration:none;font-size:14px}\n.links a:hover{color:var(--txt)}\n.links a.out{color:var(--red)}\n.chip{background:#1b2a45;border:1px solid var(--line);color:var(--gold);padding:4px 10px;border-radius:999px;font-size:13px;font-weight:700}\n.chip.lvl{background:#12203a;color:#8fd3ff}\n.container{max-width:1000px;margin:0 auto;padding:26px 16px 70px}\nh1{font-size:26px;margin-bottom:4px}\nh2{font-size:19px;margin:26px 0 12px}\n.muted{color:var(--muted);font-size:14px}\n.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px}\n.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:18px 0}\n.stat .lbl{display:block;color:var(--muted);font-size:13px;margin-bottom:6px}\n.stat .val{font-size:26px;font-weight:800;color:var(--gold)}\n.stat .val small{font-size:13px;color:var(--muted);font-weight:600}\n.stat .sub{display:block;color:var(--muted);font-size:12px;margin-top:4px}\n.note{background:#2a2313;border:1px solid #57461c;color:#ffd97a;padding:10px 14px;border-radius:10px;font-size:13.5px;margin:14px 0}\n.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(290px,1fr));gap:14px}\n.ad{display:flex;flex-direction:column;gap:10px}\n.ad h3{font-size:16px}\n.ad-top{display:flex;justify-content:space-between;align-items:center}\n.badge{background:rgba(46,204,113,.12);border:1px solid rgba(46,204,113,.4);color:var(--green);padding:3px 10px;border-radius:999px;font-weight:700;font-size:13px}\n.badge.off{background:rgba(255,107,107,.1);border-color:rgba(255,107,107,.35);color:var(--red)}\n.badge.neutral{background:rgba(139,152,184,.12);border-color:rgba(139,152,184,.35);color:var(--muted)}\n.ad-foot{display:flex;justify-content:space-between;align-items:center;margin-top:auto;gap:8px;flex-wrap:wrap}\n.btn{display:inline-block;background:linear-gradient(135deg,#f7b733,#e8850c);color:#241a04;font-weight:800;border:none;padding:9px 18px;border-radius:10px;cursor:pointer;text-decoration:none;font-size:14px}\n.btn:hover{filter:brightness(1.08)}\n.btn:disabled{filter:grayscale(.6);opacity:.5;cursor:not-allowed}\n.btn.danger{background:linear-gradient(135deg,#ff6b6b,#c0392b);color:#fff}\n.flash{padding:11px 14px;border-radius:10px;margin:10px 0;font-size:14px}\n.flash.ok{background:rgba(46,204,113,.12);border:1px solid rgba(46,204,113,.4);color:#8df0b4}\n.flash.err{background:rgba(255,107,107,.1);border:1px solid rgba(255,107,107,.4);color:#ffb3b3}\ntable{width:100%;border-collapse:collapse;font-size:14px}\nth,td{padding:9px 8px;border-bottom:1px solid var(--line);text-align:left}\nth{color:var(--muted);font-weight:600;font-size:12.5px;text-transform:uppercase;letter-spacing:.4px}\ninput,textarea,select{width:100%;padding:10px 12px;background:#0d1526;border:1px solid #2a3a63;border-radius:9px;color:var(--txt);font-size:14px;font-family:inherit}\ninput:focus,textarea:focus{outline:1px solid var(--gold)}\nlabel{display:block;font-size:13px;color:var(--muted);margin:12px 0 5px}\nform .row{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}\n.ok-msg{background:rgba(46,204,113,.12);border:1px solid rgba(46,204,113,.4);color:#8df0b4;padding:12px;border-radius:10px;margin-top:12px;text-align:center;font-size:16px;font-weight:700}\n.err-msg{background:rgba(255,107,107,.1);border:1px solid rgba(255,107,107,.4);color:#ffb3b3;padding:12px;border-radius:10px;margin-top:12px;text-align:center}\n.adbox{min-height:260px;display:flex;align-items:center;justify-content:center;border:1px dashed #2a3a63;border-radius:12px;padding:20px;text-align:center;margin:14px 0 18px;background:#0d1526;overflow:hidden}\n.demo-emoji{font-size:64px;margin-bottom:8px}\n.timer-wrap{display:flex;flex-direction:column;align-items:center;gap:14px}\n.timer{font-size:44px;font-weight:800;color:var(--gold);min-width:80px;text-align:center}\n.bar{width:100%;max-width:420px;height:8px;background:#1b2743;border-radius:99px;overflow:hidden}\n.bar>div{height:100%;width:0%;background:linear-gradient(90deg,#f7b733,#2ecc71);transition:width 1s linear}\n.bars{display:flex;gap:5px;height:140px;margin-top:6px}\n.bcol{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:5px;height:100%;min-width:0}\n.b{width:100%;background:linear-gradient(180deg,#f7b733,#e8850c);border-radius:5px 5px 2px 2px;min-height:2px}\n.b.zero{background:#22304f}\n.blabel{font-size:9.5px;color:var(--muted);white-space:nowrap}\n.btn.small{padding:5px 12px;font-size:12.5px}\n.heat{display:grid;grid-template-columns:repeat(7,1fr);gap:5px}\n.hlabel{font-size:10.5px;color:var(--muted);text-align:center;padding-bottom:2px}\n.hcell{aspect-ratio:1/1;border-radius:6px;display:flex;align-items:center;justify-content:center;font-size:11.5px;background:#101828;color:#5b688a;border:1px solid transparent}\n.hcell.lv1{background:rgba(247,183,51,.22);color:#ffe9bd}\n.hcell.lv2{background:rgba(247,183,51,.42);color:#241a04}\n.hcell.lv3{background:rgba(247,183,51,.68);color:#241a04;font-weight:700}\n.hcell.lv4{background:#f7b733;color:#241a04;font-weight:800}\n.hcell.today{border-color:#8fd3ff}\n.hcell.future{opacity:.35}\n.hleg{width:12px;height:12px;border-radius:3px;display:inline-block}\n.hleg.lv1{background:rgba(247,183,51,.22)}\n.hleg.lv2{background:rgba(247,183,51,.42)}\n.hleg.lv3{background:rgba(247,183,51,.68)}\n.hleg.lv4{background:#f7b733}\n.empty{text-align:center;color:var(--muted);padding:30px 10px}\n</style>\n</head>\n<body>\n<nav>\n  <div class="nav-in">\n    <a class="logo" href="/">💰 Kripto<span>Ads</span></a>\n    <div class="links">\n      <a href="/">Paneli</a>\n      <a href="/wallet">Portofoli</a>\n      {% if is_admin %}<a href="/admin">Cilësimet</a>{% endif %}\n      {% if nav_level is defined %}<span class="chip lvl">⭐ Niv. {{ nav_level }}</span>{% endif %}\n      {% if nav_balance is defined %}<span class="chip">{{ nav_balance|sats }} sats</span>{% endif %}\n      {% if username is defined %}<span class="chip" style="color:#e9edf5">👤 {{ username }}{% if is_admin %} ⭐{% endif %}</span>{% endif %}\n      <a href="/logout" class="out">Dalje</a>\n    </div>\n  </div>\n</nav>\n<div class="container">\n  {% with msgs = get_flashed_messages(with_categories=true) %}\n    {% for cat, m in msgs %}<div class="flash {{ cat }}">{{ m }}</div>{% endfor %}\n  {% endwith %}\n  {% block content %}{% endblock %}\n</div>\n</body>\n</html>\n',
    'login.html': '<!doctype html>\n<html lang="sq">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Hyr — KriptoAds</title>\n<style>\n:root{--bg:#0a0f1e;--card:#121a2e;--line:#22304f;--txt:#e9edf5;--muted:#8b98b8;--gold:#f7b733;--green:#2ecc71;--red:#ff6b6b}\n*{box-sizing:border-box;margin:0;padding:0}\nbody{font-family:"Segoe UI",system-ui,sans-serif;background:radial-gradient(1200px 600px at 70% -10%,#1a2440 0%,var(--bg) 60%);color:var(--txt);min-height:100vh;display:flex;align-items:center;justify-content:center;padding:16px}\n.box{width:100%;max-width:390px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:30px 26px;text-align:center}\n.ic{font-size:44px;margin-bottom:6px}\nh1{font-size:26px;margin-bottom:4px}\nh1 span{color:var(--gold)}\np{color:var(--muted);font-size:14px;margin-bottom:16px}\nlabel{display:block;text-align:left;font-size:13px;color:var(--muted);margin:12px 0 5px}\ninput{width:100%;padding:11px 12px;background:#0d1526;border:1px solid #2a3a63;border-radius:9px;color:var(--txt);font-size:15px}\ninput:focus{outline:1px solid var(--gold)}\n.btn{width:100%;margin-top:16px;background:linear-gradient(135deg,#f7b733,#e8850c);color:#241a04;font-weight:800;border:none;padding:11px;border-radius:10px;cursor:pointer;font-size:15px}\n.btn:hover{filter:brightness(1.08)}\n.flash{padding:10px 12px;border-radius:10px;margin:10px 0;font-size:13.5px}\n.flash.err{background:rgba(255,107,107,.1);border:1px solid rgba(255,107,107,.4);color:#ffb3b3}\n.hint{margin-top:14px;font-size:12px;color:var(--muted)}\n.hint a{color:var(--gold);text-decoration:none;font-weight:700}\n</style>\n</head>\n<body>\n<div class="box">\n  <div class="ic">🔐</div>\n  <h1>Kripto<span>Ads</span></h1>\n  <p>Hyr në llogarinë tënde.</p>\n  {% with msgs = get_flashed_messages(with_categories=true) %}\n    {% for cat, m in msgs %}<div class="flash {{ cat }}">{{ m }}</div>{% endfor %}\n  {% endwith %}\n  <form method="post">\n    <label>Emri i përdoruesit</label>\n    <input type="text" name="username" autofocus required placeholder="p.sh. admin">\n    <label>Fjalëkalimi</label>\n    <input type="password" name="password" required placeholder="••••••••">\n    <button class="btn">Hyr</button>\n  </form>\n  <div class="hint">S\'ke llogari? <a href="/register">Regjistrohu falas →</a></div>\n</div>\n</body>\n</html>\n',
    'register.html': '<!doctype html>\n<html lang="sq">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Regjistrohu — KriptoAds</title>\n<style>\n:root{--bg:#0a0f1e;--card:#121a2e;--line:#22304f;--txt:#e9edf5;--muted:#8b98b8;--gold:#f7b733}\n*{box-sizing:border-box;margin:0;padding:0}\nbody{font-family:"Segoe UI",system-ui,sans-serif;background:radial-gradient(1200px 600px at 70% -10%,#1a2440 0%,var(--bg) 60%);color:var(--txt);min-height:100vh;display:flex;align-items:center;justify-content:center;padding:16px}\n.box{width:100%;max-width:390px;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:30px 26px;text-align:center}\n.ic{font-size:44px;margin-bottom:6px}\nh1{font-size:24px;margin-bottom:4px}\nh1 span{color:var(--gold)}\np{color:var(--muted);font-size:14px;margin-bottom:16px}\nlabel{display:block;text-align:left;font-size:13px;color:var(--muted);margin:12px 0 5px}\ninput{width:100%;padding:11px 12px;background:#0d1526;border:1px solid #2a3a63;border-radius:9px;color:var(--txt);font-size:15px}\ninput:focus{outline:1px solid var(--gold)}\n.btn{width:100%;margin-top:16px;background:linear-gradient(135deg,#f7b733,#e8850c);color:#241a04;font-weight:800;border:none;padding:11px;border-radius:10px;cursor:pointer;font-size:15px}\n.btn:hover{filter:brightness(1.08)}\n.flash{padding:10px 12px;border-radius:10px;margin:10px 0;font-size:13.5px;text-align:left}\n.flash.err{background:rgba(255,107,107,.1);border:1px solid rgba(255,107,107,.4);color:#ffb3b3}\n.hint{margin-top:14px;font-size:12px;color:var(--muted)}\n.hint a{color:var(--gold);text-decoration:none;font-weight:700}\n</style>\n</head>\n<body>\n<div class="box">\n  <div class="ic">🎉</div>\n  <h1>Kripto<span>Ads</span></h1>\n  <p>Krijo llogari falas dhe fillo të fitosh sats.</p>\n  {% with msgs = get_flashed_messages(with_categories=true) %}\n    {% for cat, m in msgs %}<div class="flash {{ cat }}">{{ m }}</div>{% endfor %}\n  {% endwith %}\n  <form method="post">\n    <label>Emri i përdoruesit (3–20 shkronja/numra)</label>\n    <input type="text" name="username" autofocus required minlength="3" maxlength="20" placeholder="p.sh. agimi_88">\n    <label>Fjalëkalimi (min. 6)</label>\n    <input type="password" name="password" required minlength="6" placeholder="••••••••">\n    <label>Përsërit fjalëkalimin</label>\n    <input type="password" name="password2" required minlength="6" placeholder="••••••••">\n    <button class="btn">Krijo llogarinë 🚀</button>\n  </form>\n  <div class="hint">Ke llogari? <a href="/login">Hyr këtu →</a></div>\n</div>\n</body>\n</html>\n',
    'dashboard.html': '{% extends "base.html" %}\n{% block title %}Paneli — KriptoAds{% endblock %}\n{% block content %}\n<h1>Përshëndetje 👋</h1>\n<p class="muted">Shiko reklamat, mblidh sats dhe terhiqi kur të arrish minimumin.</p>\n\n<div class="stats">\n  <div class="card stat">\n    <span class="lbl">Balanci</span>\n    <span class="val">{{ t.balance|sats }} <small>sats</small></span>\n    <span class="sub">≈ {{ \'%.8f\'|format(t.balance / 100000000) }} BTC</span>\n  </div>\n  <div class="card stat">\n    <span class="lbl">Fituar sot</span>\n    <span class="val">{{ t.today|sats }} <small>sats</small></span>\n  </div>\n  <div class="card stat">\n    <span class="lbl">Total fituar</span>\n    <span class="val">{{ t.earned|sats }} <small>sats</small></span>\n  </div>\n  <div class="card stat">\n    <span class="lbl">Tërhequr</span>\n    <span class="val">{{ t.withdrawn|sats }} <small>sats</small></span>\n  </div>\n</div>\n\n<div class="stats">\n  <div class="card stat">\n    <span class="lbl">⭐ Niveli {{ lvl.level }}{% if lvl.mult > 0 %} · +{{ (lvl.mult * 100)|round(0)|int }}% shpërblim{% endif %}</span>\n    <span class="val">{{ lvl.level }} <small>/ {{ lvl.level + 1 }}</small></span>\n    <div class="bar" style="margin:10px 0 6px"><div style="width:{{ lvl.pct|round(1) }}%"></div></div>\n    <span class="sub">{{ t.earned|sats }} / {{ lvl.next|sats }} sats deri në nivelin {{ lvl.level + 1 }}</span>\n  </div>\n  <div class="card stat">\n    <span class="lbl">🔥 Seri ditor</span>\n    <span class="val">{{ bon.active_streak }} <small>dite</small></span>\n    <span class="sub">Merr bonusin çdo ditë me radhë që të rritet seria</span>\n  </div>\n  <div class="card stat">\n    <span class="lbl">🎁 Bonusi i ditës</span>\n    {% if bon.claimed_today %}\n      <span class="val" style="color:#2ecc71">✅ Marrë</span>\n      <span class="sub">Nesër: +{{ bon.next_amount }} sats (seri {{ bon.active_streak + 1 }})</span>\n    {% else %}\n      <form method="post" action="/bonus">\n        <button class="btn" style="margin-top:6px">Merr +{{ bon.amount }} sats</button>\n      </form>\n      <span class="sub">Seria bëhet {{ bon.next_streak }} ditë{% if bon.next_streak >= 7 %} (max!) 🔥{% endif %}</span>\n    {% endif %}\n  </div>\n</div>\n\n<h2>🎯 Detyrat e ditës <span class="muted">(riset nga e para çdo ditë)</span></h2>\n<div class="grid">\n  {% for m in missions %}\n  <div class="card ad">\n    <div class="ad-top">\n      <span class="badge">+{{ m.reward }} sats</span>\n      <span class="muted">📺 {{ m.need }} reklama</span>\n    </div>\n    <h3>Shiko {{ m.need }} reklama sot</h3>\n    <div class="bar" style="margin:10px 0 6px"><div style="width:{{ (m.progress * 100 / m.need)|round(0)|int }}%"></div></div>\n    <div class="ad-foot">\n      <span class="muted">{{ m.progress }} / {{ m.need }} shikuara</span>\n      {% if m.claimed %}\n        <span class="badge">✅ Marrë</span>\n      {% elif m.done %}\n        <form method="post" action="/mission/{{ m.id }}"><button class="btn">Merr +{{ m.reward }} sats</button></form>\n      {% else %}\n        <span class="badge neutral">Në progres…</span>\n      {% endif %}\n    </div>\n  </div>\n  {% endfor %}\n</div>\n\n<div class="note">⚠️ <b>Mënyra DEMO:</b> sats-it këtu janë pikë demonstrimi, jo crypto reale.{% if is_admin %} Për fitim real duhen reklamues real që paguajnë (vendosi kodet e bannerave te <a href="/admin" style="color:inherit">Cilësimet</a>).{% endif %}</div>\n\n<h2>📺 Reklamat për të shikuar</h2>\n{% if ads %}\n<div class="grid">\n  {% for a in ads %}\n  <div class="card ad">\n    <div class="ad-top">\n      <span class="badge">+{{ a.reward }} sats</span>\n      <span class="muted">⏱ {{ a.duration }} sek</span>\n    </div>\n    <h3>{{ a.title }}</h3>\n    <p class="muted">{{ a.descr }}</p>\n    <div class="ad-foot">\n      <span class="muted">Mbetur sot: {{ a.remaining }}</span>\n      {% if a.remaining > 0 %}\n        <a class="btn" href="/watch/{{ a.id }}">Shiko ▶</a>\n      {% else %}\n        <span class="badge off">Limiti i arritur</span>\n      {% endif %}\n    </div>\n  </div>\n  {% endfor %}\n</div>\n{% else %}\n<div class="card empty">Nuk ka reklama aktive. Shto të tua te <a href="/admin" style="color:#f7b733">Cilësimet</a>.</div>\n{% endif %}\n\n<h2>📊 Fitimet — 14 ditët e fundit</h2>\n<div class="card">\n  <div class="bars">\n    {% for dd in chart %}\n    <div class="bcol" title="{{ dd.label }}: {{ dd.amount }} sats">\n      <div class="b{% if dd.amount == 0 %} zero{% endif %}" style="height:{{ dd.h }}%"></div>\n      <div class="blabel">{{ dd.label }}</div>\n    </div>\n    {% endfor %}\n  </div>\n  <div style="display:flex;gap:10px;margin-top:16px;flex-wrap:wrap">\n    <span class="chip">📅 Këtë javë: {{ week|sats }} sats</span>\n    <span class="chip lvl">🗓 Këtë muaj: {{ month|sats }} sats</span>\n  </div>\n</div>\n\n<h2>🗓 Kalendari i fitimeve — {{ hm.label }}</h2>\n<div class="card">\n  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;gap:8px;flex-wrap:wrap">\n    <a class="btn small" href="/?month={{ hm.prev }}">‹ Muaji i kaluar</a>\n    <span class="chip">{{ hm.total|sats }} sats në {{ hm.label }}</span>\n    {% if hm.allow_next %}<a class="btn small" href="/?month={{ hm.next }}">Muaji tjetër ›</a>{% else %}<span></span>{% endif %}\n  </div>\n  <div class="heat">\n    <div class="hlabel">Hë</div><div class="hlabel">Ma</div><div class="hlabel">Më</div><div class="hlabel">En</div><div class="hlabel">Pt</div><div class="hlabel">Sh</div><div class="hlabel">Di</div>\n    {% for _ in range(hm.lead) %}<div></div>{% endfor %}\n    {% for dd in hm.days %}\n      <div class="hcell{% if dd.amount > 0 %} lv{{ dd.lv }}{% endif %}{% if dd.today %} today{% endif %}{% if dd.future %} future{% endif %}" title="{{ dd.key }} — {{ dd.amount }} sats">{{ dd.d }}</div>\n    {% endfor %}\n  </div>\n  <div style="display:flex;gap:6px;align-items:center;margin-top:14px;justify-content:flex-end">\n    <span class="muted" style="font-size:11px">më pak</span>\n    <span class="hleg" style="background:#101828"></span>\n    <span class="hleg lv1"></span><span class="hleg lv2"></span><span class="hleg lv3"></span><span class="hleg lv4"></span>\n    <span class="muted" style="font-size:11px">më shumë</span>\n  </div>\n</div>\n{% endblock %}\n',
    'watch.html': '{% extends "base.html" %}\n{% block title %}Po shikon reklamën — KriptoAds{% endblock %}\n{% block content %}\n<div class="card">\n  <h1 style="font-size:20px">{{ ad.title }}</h1>\n  <p class="muted">Mbaj faqen hapur derisa të mbarojë koha, pastaj merr shpërblimin.</p>\n\n  <div class="adbox">\n    {% if ad.embed %}\n      {{ ad.embed|safe }}\n    {% else %}\n      <div>\n        <div class="demo-emoji">🚀</div>\n        <span class="badge neutral">VEND REKLAME — DEMO</span>\n        <h2 style="margin-top:10px">{{ ad.title }}</h2>\n        <p class="muted">{{ ad.descr }}</p>\n      </div>\n    {% endif %}\n  </div>\n\n  <div class="timer-wrap">\n    <label style="display:flex;gap:8px;align-items:center;margin:0;font-size:13px;color:#8b98b8">\n      <input type="checkbox" id="sndTgl" style="width:auto" checked> 🔔 Zë + dridhje kur të mbushet koha\n    </label>\n    <div class="bar"><div id="barfill"></div></div>\n    <div class="timer" id="timer">{{ ad.duration }}s</div>\n    {% if quiz %}\n    <div id="quizbox" style="display:none;flex-direction:column;align-items:center;gap:8px">\n      <p style="font-weight:700;font-size:15.5px">🧠 Pyetje e shpejtë: {{ quiz }}</p>\n      <input id="answer" type="text" inputmode="numeric" autocomplete="off"\n             placeholder="Përgjigja…" style="max-width:180px;text-align:center;font-size:18px">\n    </div>\n    {% endif %}\n    <button class="btn" id="claimBtn" disabled>Merr {{ show_reward }} sats 🎁</button>\n    <div id="result"></div>\n  </div>\n</div>\n\n<script>\n  const DURATION = {{ ad.duration }};\n  const TOKEN = "{{ token }}";\n  const REWARD = {{ ad.reward }};\n  let left = DURATION;\n  const btn = document.getElementById("claimBtn");\n  const timerEl = document.getElementById("timer");\n  const fill = document.getElementById("barfill");\n\n  const sndTgl = document.getElementById("sndTgl");\n  try { sndTgl.checked = localStorage.getItem("kads_snd") !== "0"; } catch (e) {}\n  sndTgl.onchange = () => {\n    try { localStorage.setItem("kads_snd", sndTgl.checked ? "1" : "0"); } catch (e) {}\n    if (sndTgl.checked && "Notification" in window && Notification.permission === "default") {\n      try { Notification.requestPermission(); } catch (e) {}\n    }\n  };\n  let audioCtx = null;\n  function ding() {\n    if (!sndTgl.checked) return;\n    try {\n      audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)();\n      if (audioCtx.state === "suspended") audioCtx.resume();\n      [880, 1318].forEach((f, i) => {\n        const o = audioCtx.createOscillator(), g = audioCtx.createGain();\n        o.type = "sine"; o.frequency.value = f;\n        const t0 = audioCtx.currentTime + i * 0.18;\n        g.gain.setValueAtTime(0.0001, t0);\n        g.gain.exponentialRampToValueAtTime(0.3, t0 + 0.02);\n        g.gain.exponentialRampToValueAtTime(0.0001, t0 + 0.16);\n        o.connect(g); g.connect(audioCtx.destination);\n        o.start(t0); o.stop(t0 + 0.2);\n      });\n    } catch (e) {}\n  }\n  function timeUp() {\n    ding();\n    const qb = document.getElementById("quizbox");\n    if (qb) qb.style.display = "flex";\n    try { if (navigator.vibrate) navigator.vibrate([120, 60, 120]); } catch (e) {}\n    if ("Notification" in window && Notification.permission === "granted" && document.hidden) {\n      try { new Notification("KriptoAds 🎁", { body: "Koha mbaroi — merr " + REWARD + " sats!" }); } catch (e) {}\n    }\n  }\n\n  fill.style.width = "0%";\n  const iv = setInterval(() => {\n    left -= 1;\n    timerEl.textContent = left + "s";\n    fill.style.width = Math.round(((DURATION - left) / DURATION) * 100) + "%";\n    if (left <= 0) {\n      clearInterval(iv);\n      timerEl.textContent = "✅";\n      fill.style.width = "100%";\n      btn.disabled = false;\n      timeUp();\n    }\n  }, 1000);\n\n  btn.onclick = async () => {\n    ding();\n    const res = document.getElementById("result");\n    const ansEl = document.getElementById("answer");\n    let answer = "";\n    if (ansEl) {\n      answer = ansEl.value.trim();\n      if (!answer) {\n        res.innerHTML = \'<div class="err-msg">Shkruaj përgjigjen e pyetjes! 🧠</div>\';\n        ansEl.focus();\n        return;\n      }\n    }\n    btn.disabled = true;\n    try {\n      const r = await fetch("/claim", {\n        method: "POST",\n        headers: {"Content-Type": "application/json"},\n        body: JSON.stringify({token: TOKEN, answer: answer})\n      });\n      const d = await r.json();\n      if (d.ok) {\n        res.innerHTML = \'<div class="ok-msg">+\' + REWARD + \' sats ✅ &nbsp;Balanci: \' +\n          d.balance.toLocaleString("de-DE") + \' sats</div>\';\n        setTimeout(() => { location.href = "/"; }, 1700);\n      } else {\n        res.innerHTML = \'<div class="err-msg">\' + d.msg + \'</div>\';\n        if (d.wrong) {\n          btn.disabled = false;\n          if (ansEl) { ansEl.value = ""; ansEl.focus(); }\n        }\n      }\n    } catch (e) {\n      res.innerHTML = \'<div class="err-msg">Gabim rrjeti. Provo përsëri.</div>\';\n    }\n  };\n</script>\n{% endblock %}\n',
    'wallet.html': '{% extends "base.html" %}\n{% block title %}Portofoli — KriptoAds{% endblock %}\n{% block content %}\n<h1>👛 Portofoli</h1>\n<p class="muted">Balanci, tërheqjet dhe historiku i fitimeve.</p>\n\n<div class="stats">\n  <div class="card stat">\n    <span class="lbl">Balanci i disponueshëm</span>\n    <span class="val">{{ t.balance|sats }} <small>sats</small></span>\n    <span class="sub">≈ {{ \'%.8f\'|format(t.balance / 100000000) }} BTC</span>\n  </div>\n  <div class="card stat">\n    <span class="lbl">Minimumi për tërheqje</span>\n    <span class="val">{{ min_w|sats }} <small>sats</small></span>\n    <span class="sub">përcaktohet nga platforma</span>\n  </div>\n</div>\n\n<div class="card" style="margin-bottom:22px">\n  <h2 style="margin-top:0">💸 Kërko tërheqje</h2>\n  <div class="note">⚠️ DEMO: kërkesa regjistrohet, por <b>asgjë nuk dërgohet</b> — s\'ka kripto real pas platformës derisa ta lidhësh me fitime reale.</div>\n  <form method="post">\n    <label>Adresa e portofolit (BTC / wallet)</label>\n    <input name="wallet" value="{{ wallet }}" placeholder="bc1q..." required>\n    <label>Shuma (sats)</label>\n    <input name="amount" type="number" min="1" required placeholder="{{ min_w }}">\n    <button class="btn" style="margin-top:16px">Dërgo kërkesën</button>\n  </form>\n</div>\n\n<div class="card" style="margin-bottom:22px">\n  <h2 style="margin:0 0 10px">💾 Eksporto & Backup</h2>\n  <div style="display:flex;gap:10px;flex-wrap:wrap">\n    <a class="btn" href="/export/claims">⬇ Fitimet (CSV)</a>\n    <a class="btn" href="/export/withdrawals">⬇ Tërheqjet (CSV)</a>\n    <a class="btn" href="/export/backup">⬇ Backup i plotë (JSON)</a>\n  </div>\n  <p class="muted" style="margin-top:10px">CSV hapet me Excel / Google Sheets (me shkronjat shqipe korrekt). JSON është kopje rezervë e plotë e të dhënave.</p>\n</div>\n\n<div class="card" style="margin-bottom:22px">\n  <h2 style="margin:0 0 10px">🔑 Llogaria</h2>\n  <form method="post" action="/account">\n    <div class="row">\n      <div><label>Fjalëkalimi i vjetër</label><input type="password" name="old" required></div>\n      <div><label>I ri (min. 6)</label><input type="password" name="new1" required minlength="6"></div>\n      <div><label>Konfirmo të rin</label><input type="password" name="new2" required minlength="6"></div>\n    </div>\n    <button class="btn" style="margin-top:14px">Ndrysho fjalëkalimin</button>\n  </form>\n</div>\n\n<h2>📜 Tërheqjet</h2>\n<div class="card">\n  {% if withdrawals %}\n  <table>\n    <tr><th>Data</th><th>Shuma</th><th>Adresa</th><th>Statusi</th></tr>\n    {% for w in withdrawals %}\n    <tr>\n      <td>{{ w.ts|dt }}</td>\n      <td>{{ w.amount|sats }} sats</td>\n      <td style="max-width:220px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{{ w.wallet }}</td>\n      <td><span class="badge neutral">⏳ {{ w.status }}</span></td>\n    </tr>\n    {% endfor %}\n  </table>\n  {% else %}\n  <div class="empty">Nuk ka tërheqje ende.</div>\n  {% endif %}\n</div>\n\n<h2>🪙 Fitimet e fundit</h2>\n<div class="card">\n  {% if claims %}\n  <table>\n    <tr><th>Data</th><th>Reklama</th><th>Shpërblimi</th></tr>\n    {% for c in claims %}\n    <tr>\n      <td>{{ c.ts|dt }}</td>\n      <td>{% if c.kindx == 1 %}🎯 Detyra e ditës{% elif c.kindx == 2 %}🎁 Bonusi ditar{% else %}{{ c.title or "(e fshirë)" }}{% endif %}</td>\n      <td style="color:#2ecc71;font-weight:700">+{{ c.reward }} sats</td>\n    </tr>\n    {% endfor %}\n  </table>\n  {% else %}\n  <div class="empty">Nuk ka fitime ende — fillo nga <a href="/" style="color:#f7b733">Paneli</a>.</div>\n  {% endif %}\n</div>\n{% endblock %}\n',
    'admin.html': '{% extends "base.html" %}\n{% block title %}Cilësimet — KriptoAds{% endblock %}\n{% block content %}\n<h1>⚙️ Cilësimet</h1>\n<p class="muted">Gjithçka private — vetëm ti e ke hyrjen.</p>\n\n<div class="stats">\n  <div class="card">\n    <h2 style="margin:0 0 10px">👥 Përdoruesët ({{ users|length }})</h2>\n    <table>\n      <tr><th>Përdoruesi</th><th>Fituar</th><th>Balanci</th><th>Nga</th><th></th></tr>\n      {% for u in users %}\n      <tr>\n        <td><b>{{ u.username }}</b>{% if u.is_admin %} ⭐{% endif %}</td>\n        <td>{{ u.earned|sats }} sats</td>\n        <td>{{ u.balance|sats }} sats</td>\n        <td class="muted">{{ u.created|dt }}</td>\n        <td>\n          {% if not u.is_admin %}\n          <form method="post" onsubmit="return confirm(\'Të fshihet {{ u.username }} me gjithë të dhëna?\')" style="margin:0">\n            <input type="hidden" name="action" value="delete_user">\n            <input type="hidden" name="uid" value="{{ u.id }}">\n            <button class="btn danger" style="padding:4px 10px;font-size:12px">Fshi</button>\n          </form>\n          {% endif %}\n        </td>\n      </tr>\n      {% endfor %}\n    </table>\n    <p class="muted" style="margin-top:10px">Regjistrimi është i hapur: të ftuarit hyjnë te <b>/register</b>. Totali i platformës: <b>{{ g_earned|sats }} sats</b>. Fjalëkalimin tënd e ndryshon te <a href="/wallet" style="color:#f7b733">Portofoli → Llogaria</a>.</p>\n  </div>\n\n  <div class="card">\n    <h2 style="margin:0 0 10px">💰 Tërheqjet</h2>\n    <form method="post">\n      <input type="hidden" name="action" value="settings">\n      <label>Minimumi për tërheqje (sats)</label>\n      <input type="number" name="min_withdraw" min="1" value="{{ min_w }}">\n      <label style="display:flex;gap:8px;align-items:center;margin-top:12px">\n        <input type="checkbox" name="quiz" style="width:auto" {% if quiz_on %}checked{% endif %}> 🧠 Pyetje verifikimi pas reklamave\n      </label>\n      <button class="btn" style="margin-top:16px">Ruaj</button>\n    </form>\n    <p class="muted" style="margin-top:12px">1 sat = 0.00000001 BTC. 10000 sats ≈ minimumi tipik i faucet-eve.</p>\n  </div>\n</div>\n\n<h2>🌐 Reklama REALE — si të fitosh vërtet</h2>\n<div class="card" style="margin-bottom:14px">\n  <ol style="margin-left:18px;line-height:2;font-size:14.5px">\n    <li>Regjistrohu në një rrjet reklamash që paguajnë në <b>Bitcoin</b> — p.sh. <b>a-ads.com</b> (Anonymous Ads, pranon pa aprovim), ose Coinzilla / Bitmedia.</li>\n    <li>Krijo një <b>njësi reklamash</b> (Ad Unit) dhe kopjo <b>kodin e bannerit</b> (HTML / iframe).</li>\n    <li>Ngjite kodin këtu poshtë → shfaqet si reklamë me timer e shpërblim në platformë.</li>\n    <li>Kur rrjeti të paguajë, i tërheq BTC-të në portofolin tënd — atëherë fitimi është real. 💰</li>\n  </ol>\n  <div class="note" style="margin:10px 0 14px">⚠️ Deri atëherë, sats-it brenda platformës janë demo. Shpërblimet reale i vendos nga fitimi real që merr nga rrjeti.</div>\n  <form method="post">\n    <input type="hidden" name="action" value="add_banner">\n    <div class="row">\n      <div><label>Titulli (opsionale)</label><input name="title" placeholder="Banner Real"></div>\n      <div><label>Shpërblim (sats)</label><input name="reward" type="number" min="1" value="15"></div>\n      <div><label>Kohëzgjatja (sek)</label><input name="duration" type="number" min="3" value="10"></div>\n    </div>\n    <label>Kodi i bannerit (HTML / iframe)</label>\n    <textarea name="embed" rows="3" placeholder="<a href=\'...\'><img src=\'...\'></a>  ose  <iframe ...></iframe>" required></textarea>\n    <button class="btn" style="margin-top:14px">➕ Shto banner real</button>\n  </form>\n</div>\n\n<h2>➕ Shto reklamë të re</h2>\n<div class="card">\n  <form method="post">\n    <input type="hidden" name="action" value="add_ad">\n    <div class="row">\n      <div><label>Titulli</label><input name="title" required></div>\n      <div><label>Shpërblim (sats)</label><input name="reward" type="number" min="1" value="10"></div>\n      <div><label>Kohëzgjatja (sek)</label><input name="duration" type="number" min="3" value="10"></div>\n      <div><label>Limit ditor (vështrime)</label><input name="daily_limit" type="number" min="1" value="10"></div>\n    </div>\n    <label>Përshkrimi</label>\n    <input name="descr" placeholder="Çfarë shihet në reklamë…">\n    <label>Kod embed / banner real (HTML — opsionale)</label>\n    <textarea name="embed" rows="2" placeholder="<a href=\'...\'><img src=\'...\'></a>  ose  <iframe ...></iframe>"></textarea>\n    <button class="btn" style="margin-top:16px">Shto reklamën</button>\n  </form>\n</div>\n\n<h2>📺 Reklamat ({{ ads|length }})</h2>\n{% for a in ads %}\n<div class="card" style="margin-bottom:14px">\n  <form method="post">\n    <input type="hidden" name="action" value="update_ad">\n    <input type="hidden" name="ad_id" value="{{ a.id }}">\n    <div class="row">\n      <div style="grid-column:span 2"><label>Titulli</label><input name="title" value="{{ a.title }}"></div>\n      <div><label>Shpërblim (sats)</label><input name="reward" type="number" min="1" value="{{ a.reward }}"></div>\n      <div><label>Kohëzgjatja (sek)</label><input name="duration" type="number" min="3" value="{{ a.duration }}"></div>\n      <div><label>Limit ditor</label><input name="daily_limit" type="number" min="1" value="{{ a.daily_limit }}"></div>\n    </div>\n    <label>Përshkrimi</label>\n    <input name="descr" value="{{ a.descr }}">\n    <label>Kod embed / banner real (HTML)</label>\n    <textarea name="embed" rows="2">{{ a.embed }}</textarea>\n    <div style="display:flex;gap:14px;align-items:center;margin-top:14px;flex-wrap:wrap">\n      <label style="margin:0;display:flex;align-items:center;gap:7px">\n        <input type="checkbox" name="active" style="width:auto" {% if a.active %}checked{% endif %}> Aktive\n      </label>\n      <span class="muted">Shikuar sot: {{ [a.daily_limit - a.remaining, 0]|max }} / {{ a.daily_limit }}</span>\n      <button class="btn">Ruaj</button>\n    </div>\n  </form>\n  <form method="post" onsubmit="return confirm(\'Të fshihet kjo reklamë?\')" style="margin-top:8px">\n    <input type="hidden" name="action" value="delete_ad">\n    <input type="hidden" name="ad_id" value="{{ a.id }}">\n    <button class="btn danger">🗑 Fshi</button>\n  </form>\n</div>\n{% else %}\n<div class="card empty">Nuk ka reklama. Shto një më lart.</div>\n{% endfor %}\n{% endblock %}\n',
}
app.jinja_loader = jinja2.DictLoader(TEMPLATES)

# ---------------- database ----------------

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(16)
    h = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 120_000).hex()
    return salt + "$" + h


def check_pw(pw, stored):
    try:
        salt = stored.split("$", 1)[0]
    except Exception:
        return False
    return secrets.compare_digest(hash_pw(pw, salt), stored)


SEED_ADS = [
    ("Kripto News Daily", "Ofertat e reja të kriptove çdo ditë. 10 sekonda.", 15, 10, 20),
    ("Cloud Mining Pro", "Shiko prezantimin e minierës në cloud. 15 sekonda.", 20, 15, 15),
    ("NFT Gallery", "Zbulo koleksionin më të ri NFT. 20 sekonda.", 25, 20, 10),
    ("Staking Rewards", "Fito 12% APY me staking. 15 sekonda.", 20, 15, 10),
    ("Exchange Bonus", "Claim bonusin e regjistrimit. 30 sekonda.", 50, 30, 5),
    ("Airdrop Alert", "Airdrope falas çdo ditë. 5 sekonda.", 5, 5, 30),
]


def init_db():
    conn = db()
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0,
            bonus_last TEXT DEFAULT '',
            bonus_streak INTEGER DEFAULT 0,
            created REAL);
        CREATE TABLE IF NOT EXISTS settings(
            key TEXT PRIMARY KEY, value TEXT);
        CREATE TABLE IF NOT EXISTS ads(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            descr TEXT DEFAULT '',
            reward INTEGER DEFAULT 10,
            duration INTEGER DEFAULT 10,
            daily_limit INTEGER DEFAULT 10,
            embed TEXT DEFAULT '',
            active INTEGER DEFAULT 1,
            created REAL);
        CREATE TABLE IF NOT EXISTS claims(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            ad_id INTEGER,
            ts REAL,
            reward INTEGER,
            token TEXT UNIQUE,
            kind TEXT DEFAULT 'ad');
        CREATE TABLE IF NOT EXISTS withdrawals(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            wallet TEXT,
            amount INTEGER,
            ts REAL,
            status TEXT DEFAULT 'pending');
        CREATE TABLE IF NOT EXISTS tokens(
            token TEXT PRIMARY KEY,
            user_id INTEGER,
            ad_id INTEGER,
            started REAL,
            used INTEGER DEFAULT 0,
            quiz_q TEXT,
            quiz_a TEXT);
    """)

    # ---- migrime për DB të vjetra ----
    cols = [r[1] for r in c.execute("PRAGMA table_info(claims)").fetchall()]
    if "kind" not in cols:
        c.execute("ALTER TABLE claims ADD COLUMN kind TEXT DEFAULT 'ad'")
        c.execute("UPDATE claims SET kind='bonus' WHERE ad_id IS NULL")
    if "user_id" not in cols:
        c.execute("ALTER TABLE claims ADD COLUMN user_id INTEGER")
    if "user_id" not in [r[1] for r in c.execute("PRAGMA table_info(withdrawals)")]:
        c.execute("ALTER TABLE withdrawals ADD COLUMN user_id INTEGER")
    tcols = [r[1] for r in c.execute("PRAGMA table_info(tokens)").fetchall()]
    if "quiz_q" not in tcols:
        c.execute("ALTER TABLE tokens ADD COLUMN quiz_q TEXT")
        c.execute("ALTER TABLE tokens ADD COLUMN quiz_a TEXT")
    if "user_id" not in tcols:
        c.execute("ALTER TABLE tokens ADD COLUMN user_id INTEGER")
    c.execute("UPDATE claims SET user_id=1 WHERE user_id IS NULL")
    c.execute("UPDATE withdrawals SET user_id=1 WHERE user_id IS NULL")
    c.execute("UPDATE tokens SET user_id=1 WHERE user_id IS NULL")

    defaults = {
        "password": hash_pw("demo1234"),
        "min_withdraw": "10000",
        "quiz": "1",
    }
    for k, v in defaults.items():
        c.execute("INSERT OR IGNORE INTO settings VALUES (?,?)", (k, v))

    # ---- admin-i i pare merr fjalëkalimin ekzistues ----
    row = c.execute("SELECT value FROM settings WHERE key='password'").fetchone()
    admin_pw = row["value"] if row else hash_pw("demo1234")
    c.execute("INSERT OR IGNORE INTO users(id, username, password, is_admin, created) "
              "VALUES (1, 'admin', ?, 1, ?)", (admin_pw, time.time()))

    if c.execute("SELECT COUNT(*) FROM ads").fetchone()[0] == 0:
        for t, d, r, dur, lim in SEED_ADS:
            c.execute(
                "INSERT INTO ads(title,descr,reward,duration,daily_limit,active,created)"
                " VALUES (?,?,?,?,?,1,?)", (t, d, r, dur, lim, time.time()))
    conn.commit()
    conn.close()


init_db()


# ---------------- helpers ----------------

def get_setting(conn, key):
    r = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    return r["value"] if r else ""


def set_setting(conn, key, value):
    conn.execute(
        "INSERT INTO settings VALUES (?,?) "
        "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, str(value)))


def totals(conn, uid=None):
    w1 = "WHERE user_id=?" if uid is not None else ""
    p1 = (uid,) if uid is not None else ()
    earned = conn.execute(
        "SELECT COALESCE(SUM(reward),0) AS s FROM claims " + w1, p1).fetchone()["s"]
    withdrawn = conn.execute(
        "SELECT COALESCE(SUM(amount),0) AS s FROM withdrawals " + w1, p1).fetchone()["s"]
    today = conn.execute(
        "SELECT COALESCE(SUM(reward),0) AS s FROM claims " + w1 +
        (" AND" if uid is not None else "WHERE") +
        " date(ts,'unixepoch','localtime')=date('now','localtime')", p1).fetchone()["s"]
    return {"earned": earned, "withdrawn": withdrawn,
            "balance": earned - withdrawn, "today": today}


def level_info(total_earned):
    lvl = int(math.sqrt(total_earned / 100.0)) + 1
    cur = 100 * (lvl - 1) ** 2
    nxt = 100 * lvl ** 2
    pct = 0 if nxt == cur else (total_earned - cur) * 100.0 / (nxt - cur)
    pct = min(100.0, max(0.0, pct))
    mult = min(0.50, 0.03 * (lvl - 1))
    return {"level": lvl, "pct": pct, "cur": cur, "next": nxt, "mult": mult}


def _today_str():
    return _dt.date.today().strftime("%Y-%m-%d")


def _yesterday_str():
    return (_dt.date.today() - timedelta(days=1)).strftime("%Y-%m-%d")


def bonus_state(conn, uid):
    u = conn.execute("SELECT bonus_last, bonus_streak FROM users WHERE id=?",
                     (uid,)).fetchone()
    last = u["bonus_last"] or "" if u else ""
    streak = u["bonus_streak"] or 0 if u else 0
    claimed_today = (last == _today_str())
    if last == _today_str() or last == _yesterday_str():
        next_streak = streak + 1
    else:
        next_streak = 1
    if claimed_today:
        next_streak = streak
    next_amount = 10 + 5 * min(next_streak - 1, 6)
    active_streak = streak if (last == _today_str() or last == _yesterday_str()) else 0
    return {"claimed_today": claimed_today, "next_streak": next_streak,
            "amount": next_amount, "next_amount": next_amount,
            "active_streak": active_streak}


def make_quiz():
    kind = random.choice(["add", "sub", "mul", "big"])
    if kind == "add":
        a, b = random.randint(2, 12), random.randint(2, 12)
        return "Sa është {} + {}?".format(a, b), str(a + b)
    if kind == "sub":
        a, b = random.randint(6, 15), random.randint(1, 5)
        return "Sa është {} − {}?".format(a, b), str(a - b)
    if kind == "mul":
        a, b = random.randint(2, 6), random.randint(2, 6)
        return "Sa është {} × {}?".format(a, b), str(a * b)
    a = random.randint(10, 99)
    dg = list(str(a))
    random.shuffle(dg)
    b = int("".join(dg))
    if b == a:
        b = a + 7
    return "Cili numër është më i madh: {} apo {}? (shkruaj numrin)".format(a, b), str(max(a, b))


MISSIONS = [
    {"id": 1, "need": 3, "reward": 20},
    {"id": 2, "need": 8, "reward": 50},
    {"id": 3, "need": 15, "reward": 100},
]


def missions_state(conn, uid):
    watched = conn.execute(
        "SELECT COUNT(*) AS n FROM claims WHERE user_id=? AND ad_id IS NOT NULL "
        "AND date(ts,'unixepoch','localtime')=date('now','localtime')", (uid,)).fetchone()["n"]
    today = _today_str()
    out = []
    for m in MISSIONS:
        tok = "m{}-{}-{}".format(m["id"], uid, today)
        claimed = conn.execute("SELECT 1 FROM claims WHERE token=?", (tok,)).fetchone() is not None
        out.append({"id": m["id"], "need": m["need"], "reward": m["reward"],
                    "progress": min(watched, m["need"]), "done": watched >= m["need"],
                    "claimed": claimed})
    return out


MONTHS_SQ = ["Janar", "Shkurt", "Mars", "Prill", "Maj", "Qershor",
             "Korrik", "Gusht", "Shtator", "Tetor", "Nëntor", "Dhjetor"]


def month_heatmap(conn, ym=None, uid=None):
    today = _dt.date.today()
    first = None
    if ym:
        try:
            y, m = map(int, str(ym).split("-"))
            if 1 <= m <= 12:
                first = _dt.date(y, m, 1)
        except Exception:
            first = None
    if first is None:
        first = _dt.date(today.year, today.month, 1)
    nxt = _dt.date(first.year + (1 if first.month == 12 else 0),
                   1 if first.month == 12 else first.month + 1, 1)
    extra, params = "", []
    if uid is not None:
        extra = " AND user_id=?"
        params = [uid]
    rows = conn.execute(
        "SELECT date(ts,'unixepoch','localtime') AS d, SUM(reward) AS s FROM claims "
        "WHERE date(ts,'unixepoch','localtime') >= ? AND date(ts,'unixepoch','localtime') < ?"
        + extra + " GROUP BY d",
        [first.strftime("%Y-%m-%d"), nxt.strftime("%Y-%m-%d")] + params).fetchall()
    by_day = {r["d"]: r["s"] for r in rows}
    days, d, total = [], first, 0
    while d < nxt:
        k = d.strftime("%Y-%m-%d")
        amt = by_day.get(k, 0)
        total += amt
        days.append({"d": d.day, "key": k, "amount": amt,
                     "future": d > today, "today": d == today})
        d += timedelta(days=1)
    mx = max([x["amount"] for x in days] + [1])
    for x in days:
        if x["amount"] == 0:
            x["lv"] = 0
        elif x["amount"] <= mx * 0.25:
            x["lv"] = 1
        elif x["amount"] <= mx * 0.5:
            x["lv"] = 2
        elif x["amount"] <= mx * 0.75:
            x["lv"] = 3
        else:
            x["lv"] = 4
    return {"days": days, "lead": first.weekday(), "total": total,
            "label": MONTHS_SQ[first.month - 1] + " " + str(first.year),
            "prev": (first - timedelta(days=1)).strftime("%Y-%m"),
            "next": nxt.strftime("%Y-%m"),
            "allow_next": nxt <= today}


def earnings_chart(conn, uid, days=14):
    since = time.time() - days * 86400
    rows = conn.execute(
        "SELECT date(ts,'unixepoch','localtime') AS d, SUM(reward) AS s "
        "FROM claims WHERE ts >= ? AND user_id=? GROUP BY d", (since, uid)).fetchall()
    by_day = {r["d"]: r["s"] for r in rows}
    data = []
    for i in range(days - 1, -1, -1):
        d = (_dt.date.today() - timedelta(days=i)).strftime("%Y-%m-%d")
        data.append({"label": d[8:10] + "." + d[5:7], "amount": by_day.get(d, 0)})
    mx = max([x["amount"] for x in data] + [1])
    for x in data:
        x["h"] = 0 if x["amount"] == 0 else max(4, int(round(x["amount"] * 100.0 / mx)))
    week = conn.execute(
        "SELECT COALESCE(SUM(reward),0) AS s FROM claims "
        "WHERE user_id=? AND date(ts,'unixepoch','localtime') >= date('now','localtime','-6 days')",
        (uid,)).fetchone()["s"]
    month = conn.execute(
        "SELECT COALESCE(SUM(reward),0) AS s FROM claims "
        "WHERE user_id=? AND strftime('%Y-%m',ts,'unixepoch','localtime') = strftime('%Y-%m','now','localtime')",
        (uid,)).fetchone()["s"]
    return data, week, month


def ads_with_remaining(conn, uid=None, only_active=True):
    where = "WHERE a.active=1" if only_active else ""
    uw, params = "", []
    if uid is not None:
        uw = " AND c.user_id=?"
        params = [uid]
    q = """
        SELECT a.*, (a.daily_limit -
            (SELECT COUNT(*) FROM claims c
             WHERE c.ad_id = a.id AND c.user_id IS NOT NULL{uw}
               AND date(c.ts,'unixepoch','localtime') = date('now','localtime'))
        ) AS remaining
        FROM ads a {where}
        ORDER BY a.active DESC, a.reward DESC
    """.format(uw=uw, where=where)
    return conn.execute(q, params).fetchall()


def current_user():
    uid = session.get("uid")
    if not uid:
        return None
    conn = db()
    u = conn.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    conn.close()
    return u


def login_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        if current_user() is None:
            return redirect(url_for("login", next=request.path))
        return f(*a, **kw)
    return wrapper


def admin_required(f):
    @wraps(f)
    def wrapper(*a, **kw):
        u = current_user()
        if u is None:
            return redirect(url_for("login", next=request.path))
        if not u["is_admin"]:
            flash("Vetëm admini ka hyrje atje.", "err")
            return redirect("/")
        return f(*a, **kw)
    return wrapper


@app.template_filter("dt")
def _dt_filter(ts):
    return _dt.datetime.fromtimestamp(ts).strftime("%d.%m.%Y %H:%M")


@app.template_filter("sats")
def _sats_filter(n):
    return "{:,}".format(int(n)).replace(",", " ")


@app.context_processor
def inject_nav():
    u = current_user()
    if u:
        conn = db()
        t = totals(conn, u["id"])
        lvl = level_info(t["earned"])
        conn.close()
        return {"nav_balance": t["balance"], "nav_level": lvl["level"],
                "username": u["username"], "is_admin": bool(u["is_admin"])}
    return {"is_admin": False}


# ---------------- auth ----------------

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        pw = request.form.get("password", "")
        conn = db()
        u = conn.execute("SELECT * FROM users WHERE LOWER(username)=LOWER(?)",
                         (username,)).fetchone()
        ok = u is not None and check_pw(pw, u["password"])
        conn.close()
        if ok:
            session.permanent = True
            session["uid"] = u["id"]
            nxt = request.args.get("next") or "/"
            if not nxt.startswith("/") or nxt.startswith("//"):
                nxt = "/"
            return redirect(nxt)
        flash("Emër ose fjalëkalim i gabuar.", "err")
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        pw1 = request.form.get("password", "")
        pw2 = request.form.get("password2", "")
        if not re.match(r"^[A-Za-z0-9_.-]{3,20}$", username):
            flash("Emri: 3–20 shkronja, numra, _ . - (pa hapësira).", "err")
        elif len(pw1) < 6:
            flash("Fjalëkalimi duhet të jetë së paku 6 shkronja.", "err")
        elif pw1 != pw2:
            flash("Fjalëkalimet nuk përputhen.", "err")
        else:
            conn = db()
            exists = conn.execute("SELECT 1 FROM users WHERE LOWER(username)=LOWER(?)",
                                  (username,)).fetchone()
            if exists:
                flash("Ky emër është i zënë — provo një tjetër.", "err")
            else:
                cur = conn.execute(
                    "INSERT INTO users(username, password, is_admin, created) "
                    "VALUES (?,?,0,?)", (username, hash_pw(pw1), time.time()))
                conn.commit()
                session.permanent = True
                session["uid"] = cur.lastrowid
                conn.close()
                flash("Mirë se erdhe, {}! 🎉 Fillo me reklamat.".format(username), "ok")
                return redirect("/")
            conn.close()
    return render_template("register.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------- faqet ----------------

@app.route("/")
@login_required
def dashboard():
    uid = session["uid"]
    conn = db()
    t = totals(conn, uid)
    ads = ads_with_remaining(conn, uid)
    lvl = level_info(t["earned"])
    bon = bonus_state(conn, uid)
    missions = missions_state(conn, uid)
    chart, week, month = earnings_chart(conn, uid)
    hm = month_heatmap(conn, request.args.get("month"), uid)
    conn.close()
    return render_template("dashboard.html", t=t, ads=ads, lvl=lvl, bon=bon,
                           missions=missions, chart=chart, week=week, month=month,
                           hm=hm)


@app.route("/watch/<int:ad_id>")
@login_required
def watch(ad_id):
    uid = session["uid"]
    conn = db()
    ad = conn.execute("SELECT * FROM ads WHERE id=? AND active=1", (ad_id,)).fetchone()
    if ad is None:
        conn.close()
        flash("Reklama nuk u gjet.", "err")
        return redirect("/")
    ads = ads_with_remaining(conn, uid)
    remaining = next((a["remaining"] for a in ads if a["id"] == ad_id), 0)
    if remaining <= 0:
        conn.close()
        flash("Ke arritur limitin ditor për këtë reklamë.", "err")
        return redirect("/")
    lvl = level_info(totals(conn, uid)["earned"])
    show_reward = int(round(ad["reward"] * (1 + lvl["mult"])))
    quiz_q = quiz_a = None
    if get_setting(conn, "quiz") == "1":
        quiz_q, quiz_a = make_quiz()
    token = secrets.token_hex(16)
    conn.execute("INSERT INTO tokens(token, user_id, ad_id, started, used, quiz_q, quiz_a) "
                 "VALUES (?,?,?,?,0,?,?)", (token, uid, ad_id, time.time(), quiz_q, quiz_a))
    conn.commit()
    conn.close()
    return render_template("watch.html", ad=ad, token=token,
                           show_reward=show_reward, lvl=lvl, quiz=quiz_q)


@app.route("/claim", methods=["POST"])
@login_required
def claim():
    uid = session["uid"]
    data = request.get_json(silent=True) or {}
    token = (data.get("token") or "").strip()
    conn = db()
    row = conn.execute("SELECT * FROM tokens WHERE token=?", (token,)).fetchone()
    if row is None or row["used"]:
        conn.close()
        return jsonify({"ok": False, "msg": "Sesion i pavlefshëm. Hap reklamën nga e para."})
    if row["user_id"] != uid:
        conn.close()
        return jsonify({"ok": False, "msg": "Kjo reklamë nuk është e tua."})
    ad = conn.execute("SELECT * FROM ads WHERE id=? AND active=1", (row["ad_id"],)).fetchone()
    if ad is None:
        conn.close()
        return jsonify({"ok": False, "msg": "Reklama nuk ekziston më."})
    if time.time() - row["started"] < ad["duration"] - 0.5:
        conn.close()
        return jsonify({"ok": False, "msg": "Prit derisa të mbarojë koha e reklamës."})
    ads = ads_with_remaining(conn, uid)
    remaining = next((a["remaining"] for a in ads if a["id"] == ad["id"]), 0)
    if remaining <= 0:
        conn.close()
        return jsonify({"ok": False, "msg": "Limiti ditor është arritur."})
    if row["quiz_q"]:
        ans = str(data.get("answer", "")).strip()
        if ans != str(row["quiz_a"]).strip():
            conn.close()
            return jsonify({"ok": False, "wrong": True,
                            "msg": "Përgjigje e gabuar! Provo përsëri. 🧠"})
    lvl = level_info(totals(conn, uid)["earned"])
    final_reward = int(round(ad["reward"] * (1 + lvl["mult"])))
    try:
        conn.execute("UPDATE tokens SET used=1 WHERE token=?", (token,))
        conn.execute("INSERT INTO claims(user_id, ad_id, ts, reward, token, kind) "
                     "VALUES (?,?,?,?,?, 'ad')",
                     (uid, ad["id"], time.time(), final_reward, token))
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"ok": False, "msg": "Kjo reklamë është claimuar tashmë."})
    t = totals(conn, uid)
    conn.close()
    return jsonify({"ok": True, "reward": final_reward, "base": ad["reward"],
                    "mult_pct": int(round(lvl["mult"] * 100)), "balance": t["balance"]})


@app.route("/bonus", methods=["POST"])
@login_required
def bonus():
    uid = session["uid"]
    conn = db()
    b = bonus_state(conn, uid)
    if b["claimed_today"]:
        conn.close()
        flash("Bonusin e ditës e ke marrë tashmë — kthehu nesër! 🔥", "err")
        return redirect("/")
    conn.execute("INSERT INTO claims(user_id, ad_id, ts, reward, token, kind) "
                 "VALUES (?,NULL,?,?,NULL,'bonus')", (uid, time.time(), b["amount"]))
    conn.execute("UPDATE users SET bonus_last=?, bonus_streak=? WHERE id=?",
                 (_today_str(), b["next_streak"], uid))
    conn.commit()
    flash("🎁 Bonusi ditor: +{} sats (seri: {} ditë)".format(
        b["amount"], b["next_streak"]), "ok")
    conn.close()
    return redirect("/")


@app.route("/mission/<int:mid>", methods=["POST"])
@login_required
def mission(mid):
    uid = session["uid"]
    m = next((x for x in MISSIONS if x["id"] == mid), None)
    conn = db()
    if m is None:
        conn.close()
        flash("Detyra nuk ekziston.", "err")
        return redirect("/")
    tok = "m{}-{}-{}".format(mid, uid, _today_str())
    if conn.execute("SELECT 1 FROM claims WHERE token=?", (tok,)).fetchone() is not None:
        conn.close()
        flash("Këtë detyrë e ke marrë tashmë.", "err")
        return redirect("/")
    watched = conn.execute(
        "SELECT COUNT(*) AS n FROM claims WHERE user_id=? AND ad_id IS NOT NULL "
        "AND date(ts,'unixepoch','localtime')=date('now','localtime')", (uid,)).fetchone()["n"]
    if watched < m["need"]:
        conn.close()
        flash("Ende nuk i ke shikuar {} reklamat e nevojshme (ke {}).".format(m["need"], watched), "err")
        return redirect("/")
    conn.execute("INSERT INTO claims(user_id, ad_id, ts, reward, token, kind) "
                 "VALUES (?,NULL,?,?,?,'mission')", (uid, time.time(), m["reward"], tok))
    conn.commit()
    flash("🎯 Detyra u plotësua: +{} sats".format(m["reward"]), "ok")
    conn.close()
    return redirect("/")


@app.route("/account", methods=["POST"])
@login_required
def account():
    uid = session["uid"]
    conn = db()
    u = conn.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    old = request.form.get("old", "")
    new1 = request.form.get("new1", "")
    new2 = request.form.get("new2", "")
    if not check_pw(old, u["password"]):
        flash("Fjalëkalimi i vjetër është i gabuar.", "err")
    elif len(new1) < 6 or new1 != new2:
        flash("Fjalëkalimi i ri duhet të jetë së paku 6 shkronja dhe të përputhet me konfirmimin.", "err")
    else:
        conn.execute("UPDATE users SET password=? WHERE id=?", (hash_pw(new1), uid))
        conn.commit()
        flash("Fjalëkalimi u ndryshua ✅", "ok")
    conn.close()
    return redirect("/wallet")


@app.route("/wallet", methods=["GET", "POST"])
@login_required
def wallet():
    uid = session["uid"]
    conn = db()
    if request.method == "POST":
        w = request.form.get("wallet", "").strip()
        try:
            amount = int(request.form.get("amount", "0"))
        except ValueError:
            amount = 0
        t = totals(conn, uid)
        mn = int(get_setting(conn, "min_withdraw") or 0)
        if not w or len(w) < 15:
            flash("Vendos një adresë portofoli të vlefshme.", "err")
        elif amount < mn:
            flash("Minimumi për tërheqje është {:,} sats.".format(mn).replace(",", " "), "err")
        elif amount > t["balance"]:
            flash("Nuk ke balancë të mjaftueshme.", "err")
        else:
            conn.execute(
                "INSERT INTO withdrawals(user_id, wallet, amount, ts, status) "
                "VALUES (?,?,?,?,'pending')", (uid, w, amount, time.time()))
            conn.commit()
            flash("Kërkesa për {:,} sats u regjistrua (DEMO – asgjë nuk dërgohet realisht)."
                  .format(amount).replace(",", " "), "ok")
    t = totals(conn, uid)
    mn = int(get_setting(conn, "min_withdraw") or 0)
    last_wallet = conn.execute(
        "SELECT wallet FROM withdrawals WHERE user_id=? ORDER BY ts DESC LIMIT 1",
        (uid,)).fetchone()
    saved_wallet = last_wallet["wallet"] if last_wallet else ""
    wds = conn.execute("SELECT * FROM withdrawals WHERE user_id=? "
                       "ORDER BY ts DESC LIMIT 20", (uid,)).fetchall()
    claims = conn.execute(
        "SELECT c.*, a.title, CASE WHEN c.kind='mission' THEN 1 "
        "WHEN c.ad_id IS NULL THEN 2 ELSE 0 END AS kindx "
        "FROM claims c LEFT JOIN ads a ON a.id = c.ad_id "
        "WHERE c.user_id=? ORDER BY c.ts DESC LIMIT 25", (uid,)).fetchall()
    conn.close()
    return render_template("wallet.html", t=t, min_w=mn, wallet=saved_wallet,
                           withdrawals=wds, claims=claims)


@app.route("/export/<kind>")
@login_required
def export(kind):
    uid = session["uid"]
    conn = db()

    def csv_response(rows, headers, filename):
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(headers)
        for row in rows:
            w.writerow(row)
        return Response(buf.getvalue().encode("utf-8-sig"), mimetype="text/csv",
                        headers={"Content-Disposition": "attachment; filename=" + filename})

    kind_names = {"ad": "Reklamë", "bonus": "Bonus ditor", "mission": "Detyrë"}
    if kind == "claims":
        rows = conn.execute(
            "SELECT c.ts, c.kind, a.title, c.reward FROM claims c "
            "LEFT JOIN ads a ON a.id = c.ad_id WHERE c.user_id=? ORDER BY c.ts",
            (uid,)).fetchall()
        conn.close()
        data = [[_dt.datetime.fromtimestamp(r["ts"]).strftime("%d.%m.%Y %H:%M"),
                 kind_names.get(r["kind"], r["kind"] or ""), r["title"] or "", r["reward"]]
                for r in rows]
        return csv_response(data, ["Data", "Lloji", "Reklama", "Sats"], "kriptoads-fitimet.csv")
    if kind == "withdrawals":
        rows = conn.execute("SELECT ts, wallet, amount, status FROM withdrawals "
                            "WHERE user_id=? ORDER BY ts", (uid,)).fetchall()
        conn.close()
        data = [[_dt.datetime.fromtimestamp(r["ts"]).strftime("%d.%m.%Y %H:%M"),
                 r["wallet"], r["amount"], r["status"]] for r in rows]
        return csv_response(data, ["Data", "Adresa", "Sats", "Statusi"], "kriptoads-terheqjet.csv")
    if kind == "backup":
        t = totals(conn, uid)
        payload = {
            "exported_at": _dt.datetime.now().isoformat(),
            "totals": dict(t),
            "ads": [dict(r) for r in conn.execute("SELECT * FROM ads ORDER BY id")],
            "claims": [dict(r) for r in conn.execute(
                "SELECT * FROM claims WHERE user_id=? ORDER BY id", (uid,))],
            "withdrawals": [dict(r) for r in conn.execute(
                "SELECT * FROM withdrawals WHERE user_id=? ORDER BY id", (uid,))],
        }
        conn.close()
        return Response(json.dumps(payload, ensure_ascii=False, indent=2),
                        mimetype="application/json",
                        headers={"Content-Disposition": "attachment; filename=kriptoads-backup.json"})
    conn.close()
    flash("Eksport i panjohur.", "err")
    return redirect("/wallet")


@app.route("/admin", methods=["GET", "POST"])
@admin_required
def admin():
    conn = db()
    if request.method == "POST":
        action = request.form.get("action")

        def _int(name, default, mn):
            try:
                return max(mn, int(request.form.get(name, str(default))))
            except ValueError:
                return default

        if action == "settings":
            mn = _int("min_withdraw", 10000, 1)
            set_setting(conn, "min_withdraw", mn)
            set_setting(conn, "quiz", "1" if request.form.get("quiz") else "0")
            conn.commit()
            flash("Cilësimet u ruajtën ✅", "ok")

        elif action == "add_ad":
            conn.execute(
                "INSERT INTO ads(title,descr,reward,duration,daily_limit,embed,active,created)"
                " VALUES (?,?,?,?,?,?,1,?)",
                (request.form.get("title", "").strip() or "Reklamë e re",
                 request.form.get("descr", "").strip(),
                 _int("reward", 10, 1), _int("duration", 10, 3),
                 _int("daily_limit", 10, 1),
                 request.form.get("embed", "").strip(), time.time()))
            conn.commit()
            flash("Reklama u shtua ✅", "ok")

        elif action == "add_banner":
            embed = request.form.get("embed", "").strip()
            if not embed:
                flash("Vendos kodin e bannerit.", "err")
            else:
                conn.execute(
                    "INSERT INTO ads(title,descr,reward,duration,daily_limit,embed,active,created)"
                    " VALUES (?,?,?,?,?,?,1,?)",
                    (request.form.get("title", "").strip() or "Banner Real",
                     "Banner real nga rrjeti i reklamave.",
                     _int("reward", 15, 1), _int("duration", 10, 3), 20,
                     embed, time.time()))
                conn.commit()
                flash("Banneri real u shtua ✅", "ok")

        elif action == "update_ad":
            aid = request.form.get("ad_id", "0")
            conn.execute(
                "UPDATE ads SET title=?, descr=?, reward=?, duration=?, daily_limit=?,"
                " embed=?, active=? WHERE id=?",
                (request.form.get("title", "").strip() or "Reklamë",
                 request.form.get("descr", "").strip(),
                 _int("reward", 10, 1), _int("duration", 10, 3),
                 _int("daily_limit", 10, 1),
                 request.form.get("embed", "").strip(),
                 1 if request.form.get("active") else 0, aid))
            conn.commit()
            flash("Reklama u ruajt ✅", "ok")

        elif action == "delete_ad":
            try:
                aid = int(request.form.get("ad_id", "0"))
            except ValueError:
                aid = 0
            conn.execute("DELETE FROM ads WHERE id=?", (aid,))
            conn.commit()
            flash("Reklama u fshi.", "ok")

        elif action == "delete_user":
            try:
                target = int(request.form.get("uid", "0"))
            except ValueError:
                target = 0
            me = current_user()
            if target and target != me["id"]:
                conn.execute("DELETE FROM claims WHERE user_id=?", (target,))
                conn.execute("DELETE FROM withdrawals WHERE user_id=?", (target,))
                conn.execute("DELETE FROM tokens WHERE user_id=?", (target,))
                conn.execute("DELETE FROM users WHERE id=? AND is_admin=0", (target,))
                conn.commit()
                flash("Përdoruesi u fshi.", "ok")
            else:
                flash("Vetveten s'mund ta fshish.", "err")

    ads = ads_with_remaining(conn, None, only_active=False)
    mn = get_setting(conn, "min_withdraw")
    quiz_on = get_setting(conn, "quiz") == "1"
    users = []
    for u in conn.execute("SELECT * FROM users ORDER BY id"):
        t = totals(conn, u["id"])
        users.append({"id": u["id"], "username": u["username"],
                      "is_admin": u["is_admin"], "created": u["created"],
                      "earned": t["earned"], "balance": t["balance"]})
    g_earned = totals(conn)["earned"]
    conn.close()
    return render_template("admin.html", ads=ads, min_w=mn, quiz_on=quiz_on,
                           users=users, g_earned=g_earned)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
