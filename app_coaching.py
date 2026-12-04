"""
Mon Coaching — plateforme coach / clients (entraînement, nutrition, suivi, messages)
Données : base Supabase (tables créées avec supabase_tables.sql).
Secrets Streamlit attendus :
    SUPABASE_URL   = "https://xxxx.supabase.co"
    SUPABASE_KEY   = "sb_secret_..."   (clé secrète, ou ancienne clé service_role)
    COACH_PASSWORD = "votre mot de passe coach"
    APP_URL        = "https://votre-app.streamlit.app"   (facultatif, pour les liens clients)
    APP_TITRE      = "Yohan"                              (facultatif : nom affiché dans la bannière)
Accès client : lien personnel  https://votre-app.streamlit.app/?code=XXXXXXXX
"""
import hmac
import html
import os
import secrets as _secrets
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import plotly.graph_objects as go
import requests
import streamlit as st

st.set_page_config(page_title="Yohan Coaching", page_icon="💗", layout="centered")

ROSE, VERT, ROUGE, AMBRE = "#e8508a", "#34c38f", "#f06a7a", "#f6b04a"
PARIS = ZoneInfo("Europe/Paris")

st.markdown(
    "<style>"
    "@import url('https://fonts.googleapis.com/css2?family=Quicksand:wght@400;500;600;700&family=Dancing+Script:wght@600;700&display=swap');"
    ".stApp{background:radial-gradient(900px 480px at 0% -6%,rgba(255,182,213,.55),transparent 60%),"
    "radial-gradient(800px 460px at 105% 2%,rgba(252,215,236,.7),transparent 60%),#fff6fa;color:#4a2a3a}"
    "[data-testid='stHeader'],[data-testid='stToolbar'],[data-testid='stDecoration'],#MainMenu,.stAppDeployButton{display:none!important}"
    ".stApp p,.stApp li,.stApp label,.stApp input,.stApp textarea,.stApp h1,.stApp h2,.stApp h3,.stApp h4,.card,.banner,.tb,.msg,.tile"
    "{font-family:'Quicksand',sans-serif!important}"
    ".stApp p,.stApp li{font-weight:500}"
    ".block-container{padding-top:1.4rem;max-width:820px}"
    "footer{visibility:hidden}"
    ".banner{position:relative;overflow:hidden;border-radius:28px;padding:26px 22px 22px;margin:0 0 18px;text-align:center;"
    "background:linear-gradient(135deg,#ffd3e5 0%,#fff0f6 52%,#fde2f3 100%);border:1px solid #f9bfd5;"
    "box-shadow:0 14px 40px rgba(232,80,138,.18)}"
    ".banner:before,.banner:after{content:'';position:absolute;border-radius:50%;filter:blur(2px)}"
    ".banner:before{width:190px;height:190px;left:-60px;top:-70px;background:radial-gradient(circle,rgba(255,255,255,.85),transparent 70%)}"
    ".banner:after{width:230px;height:230px;right:-80px;bottom:-110px;background:radial-gradient(circle,rgba(244,143,177,.45),transparent 70%)}"
    ".bn-content{position:relative;z-index:1}"
    ".bn-hearts{font-size:.9rem;letter-spacing:.4em;color:#f48fb1}"
    ".bn-name{font-family:'Dancing Script',cursive;font-weight:700;font-size:clamp(3.2rem,15vw,4.8rem);line-height:1;margin:4px 0 0;"
    "background:linear-gradient(90deg,#e8508a,#c2185b 50%,#f06292);-webkit-background-clip:text;background-clip:text;color:transparent;"
    "filter:drop-shadow(0 4px 10px rgba(232,80,138,.25))}"
    ".bn-coaching{font-family:'Quicksand',sans-serif;font-weight:700;font-size:.95rem;letter-spacing:.55em;color:#c2185b;margin:6px 0 12px;"
    "padding-left:.55em}"
    ".bn-role{display:inline-block;font-family:'Quicksand',sans-serif;font-weight:700;font-size:1rem;color:#7a3352;background:#fff;"
    "padding:6px 16px;border-radius:999px;border:1px solid #f7b6cf;box-shadow:0 4px 14px rgba(232,80,138,.12)}"
    ".bn-chips{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin:14px 0 4px}"
    ".bn-chips span{font-family:'Quicksand',sans-serif;font-weight:600;font-size:.84rem;color:#6b3a52;background:rgba(255,255,255,.75);"
    "padding:6px 12px;border-radius:999px;border:1px solid #fbd3e2}"
    ".bn-sub{font-family:'Quicksand',sans-serif;font-weight:600;color:#a2577a;font-size:.95rem;margin-top:12px}"
    ".card{border:1px solid #fbd3e2;border-radius:22px;padding:16px 18px;margin-bottom:12px;background:#fff;"
    "box-shadow:0 8px 24px rgba(232,80,138,.09);color:#4a2a3a}"
    ".hdr{border-radius:24px;padding:18px 20px;margin-bottom:12px;border:1px solid #f7b6cf;"
    "background:linear-gradient(135deg,#ffe1ed,#fff7fb);box-shadow:0 8px 24px rgba(232,80,138,.10)}"
    ".hdr-name{font-family:'Dancing Script',cursive;font-size:2.1rem;font-weight:700;color:#c2185b;line-height:1.1}"
    ".hdr-sub{color:#8a4a68;font-size:.88rem;margin-top:3px;font-family:'Quicksand',sans-serif;font-weight:600}"
    ".sec{font-family:'Quicksand',sans-serif;font-size:1.08rem;font-weight:700;margin:18px 0 8px;color:#c2185b}"
    ".sec:before{content:'♡ ';color:#f48fb1}"
    ".muted{color:#8a5a72;font-size:.86rem}"
    ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:10px;margin-bottom:12px}"
    ".tile{border:1px solid #fbd3e2;border-radius:18px;padding:12px 14px;background:#fff;box-shadow:0 6px 18px rgba(232,80,138,.08)}"
    ".tile .l{color:#a2577a;font-size:.8rem;font-weight:600}.tile .v{font-size:1.35rem;font-weight:700;margin-top:2px;color:#c2185b}"
    ".tile .h{color:#b98aa0;font-size:.75rem;margin-top:2px}"
    ".bar{height:10px;border-radius:999px;background:#fde3ee;overflow:hidden;margin:5px 0 10px}"
    ".bar i{display:block;height:100%;border-radius:999px}"
    ".tb{width:100%;border-collapse:collapse;font-size:.9rem;color:#4a2a3a}"
    ".tb th{text-align:left;color:#b06a88;font-weight:600;padding:6px 4px;border-bottom:1px solid #fbd3e2}"
    ".tb td{padding:8px 4px;border-bottom:1px solid #fdebf2}"
    ".msg{max-width:85%;padding:10px 14px;border-radius:20px;margin:6px 0;line-height:1.45;white-space:pre-wrap;color:#4a2a3a}"
    ".msg .d{display:block;color:#a2577a;font-size:.72rem;margin-top:4px}"
    ".moi{margin-left:auto;background:#ffe0ec;border:1px solid #f7b6cf;border-bottom-right-radius:6px}"
    ".lui{background:#fff;border:1px solid #f3d9e4;border-bottom-left-radius:6px}"
    ".code{font-family:'Quicksand',sans-serif;font-size:1.5rem;letter-spacing:.25em;font-weight:700;color:#d6336c}"
    "div[data-testid='stButton'],.stButton{width:100%}"
    ".stButton button{width:100%;justify-content:flex-start;text-align:left;border-radius:18px;padding:.7rem 1rem;"
    "background:#fff;border:1px solid #f8c6d8;color:#4a2a3a;box-shadow:0 4px 14px rgba(232,80,138,.07);transition:all .15s ease}"
    ".stButton button:hover{border-color:#e8508a;background:#fff0f6;box-shadow:0 0 0 1px #e8508a,0 6px 20px rgba(232,80,138,.18);color:#c2185b}"
    ".stButton button p{text-align:left;font-family:'Quicksand',sans-serif;font-weight:600}"
    "</style>",
    unsafe_allow_html=True,
)


def secret(name):
    try:
        return st.secrets[name]
    except Exception:
        return os.environ.get(name)


SB_URL = (secret("SUPABASE_URL") or "").rstrip("/")
SB_KEY = secret("SUPABASE_KEY") or ""
COACH_PWD = secret("COACH_PASSWORD") or ""
APP_URL = (secret("APP_URL") or "").rstrip("/")
TITRE = secret("APP_TITRE") or "Yohan"
BIO = ["🏋️ Coaching privé · Domicile · Extérieur", "🎯 Tous niveaux · Séances adaptées", "🥗 Suivi nutritionnel"]

GROUPES = ["Pectoraux", "Dos", "Jambes", "Épaules", "Bras", "Abdos et gainage", "Cardio", "Mobilité", "Autre"]
MOMENTS = ["Petit-déjeuner", "Déjeuner", "Collation", "Dîner"]
ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"

DEPART = [
    ("Développé couché", "Pectoraux", "Omoplates serrées, barre descendue au niveau des pectoraux, pieds bien ancrés au sol."),
    ("Développé incliné haltères", "Pectoraux", "Banc à 30°, descendre lentement, coudes à 45° du buste."),
    ("Pompes", "Pectoraux", "Corps gainé et aligné, poitrine près du sol, mains un peu plus larges que les épaules."),
    ("Écarté à la poulie", "Pectoraux", "Bras légèrement fléchis, ramener les mains devant la poitrine en contractant."),
    ("Tractions", "Dos", "Partir bras tendus, tirer la poitrine vers la barre, sans élan."),
    ("Rowing barre", "Dos", "Buste penché à 45°, dos plat, tirer la barre vers le nombril."),
    ("Tirage vertical", "Dos", "Tirer la barre vers le haut de la poitrine, coudes vers le bas."),
    ("Rowing haltère un bras", "Dos", "Genou et main en appui sur le banc, tirer le coude vers la hanche."),
    ("Squat", "Jambes", "Pieds largeur d'épaules, dos droit, descendre au moins cuisses parallèles au sol."),
    ("Presse à cuisses", "Jambes", "Pieds à plat, ne pas verrouiller les genoux en haut, bas du dos collé au dossier."),
    ("Fentes", "Jambes", "Grand pas en avant, genou arrière proche du sol, buste droit."),
    ("Soulevé de terre jambes tendues", "Jambes", "Dos plat, pousser les hanches en arrière, sentir l'étirement des ischios."),
    ("Leg curl", "Jambes", "Mouvement contrôlé, sans décoller les hanches."),
    ("Leg extension", "Jambes", "Tendre les jambes sans à-coups, contrôler la descente."),
    ("Mollets debout", "Jambes", "Monter sur la pointe des pieds au maximum, descendre lentement."),
    ("Hip thrust", "Jambes", "Haut du dos sur le banc, pousser le bassin vers le haut en serrant les fessiers."),
    ("Développé militaire", "Épaules", "Gainage fort, pousser la charge au-dessus de la tête sans cambrer."),
    ("Élévations latérales", "Épaules", "Coudes légèrement fléchis, monter jusqu'à l'horizontale."),
    ("Oiseau", "Épaules", "Buste penché, écarter les bras pour travailler l'arrière des épaules."),
    ("Curl biceps", "Bras", "Coudes fixes le long du corps, pas d'élan."),
    ("Curl marteau", "Bras", "Prise neutre, pouces vers le haut."),
    ("Extension triceps à la poulie", "Bras", "Coudes collés au corps, tendre complètement les bras."),
    ("Dips", "Bras", "Descendre jusqu'à 90° aux coudes, buste légèrement penché."),
    ("Gainage planche", "Abdos et gainage", "Corps aligné de la tête aux pieds, ventre rentré, respirer calmement."),
    ("Gainage latéral", "Abdos et gainage", "Appui sur l'avant-bras, bassin haut et aligné."),
    ("Crunch", "Abdos et gainage", "Enrouler le haut du dos, sans tirer sur la nuque."),
    ("Relevés de jambes", "Abdos et gainage", "Bas du dos plaqué, monter les jambes sans élan."),
    ("Course à pied", "Cardio", "Allure où l'on peut encore parler, sauf indication contraire."),
    ("Vélo", "Cardio", "Selle à bonne hauteur, cadence régulière."),
    ("Rameur", "Cardio", "Pousser d'abord avec les jambes, puis tirer avec les bras."),
    ("Corde à sauter", "Cardio", "Petits sauts sur l'avant du pied, poignets qui tournent."),
    ("Burpees", "Cardio", "Enchaîner squat, planche, pompe, saut, à rythme constant."),
    ("Étirements des ischios", "Mobilité", "Tenir 30 secondes sans à-coups, respirer profondément."),
    ("Mobilité des hanches", "Mobilité", "Cercles et ouvertures de hanches lents et contrôlés."),
]


# ---------- Base de données (API Supabase) ----------
class ErreurBase(Exception):
    pass


def _hdr():
    h = {"apikey": SB_KEY, "Content-Type": "application/json", "Prefer": "return=representation"}
    if not SB_KEY.startswith("sb_"):  # ancienne clé service_role (JWT)
        h["Authorization"] = f"Bearer {SB_KEY}"
    return h


def db(method, table, params=None, corps=None):
    try:
        r = requests.request(method, f"{SB_URL}/rest/v1/{table}", headers=_hdr(), params=params, json=corps, timeout=15)
    except Exception as e:
        raise ErreurBase(f"pas de connexion avec la base ({e.__class__.__name__})")
    if r.status_code >= 300:
        raise ErreurBase(f"code {r.status_code} : {r.text[:200]}")
    return r.json() if r.text else []


def _filtres(f):
    p = {}
    for k, v in f.items():
        if isinstance(v, bool):
            v = "true" if v else "false"
        p[k] = f"eq.{v}"
    return p


def lire(table, ordre=None, **f):
    p = {"select": "*", **_filtres(f)}
    if ordre:
        p["order"] = ordre
    return db("GET", table, params=p)


def lire_un(table, **f):
    rows = lire(table, **f)
    return rows[0] if rows else None


def ajouter(table, row):
    res = db("POST", table, corps=row)
    return res[0] if res else None


def modifier(table, filtres, **chg):
    db("PATCH", table, params=_filtres(filtres), corps=chg)


def supprimer(table, **f):
    db("DELETE", table, params=_filtres(f))


# ---------- Utilitaires ----------
def esc(x):
    return html.escape(str(x if x is not None else ""))


def plein(fn, *a, **k):
    try:
        return fn(*a, width="stretch", **k)
    except Exception:
        return fn(*a, use_container_width=True, **k)


def bouton(label, key):
    return plein(st.button, label, key=key)


def choix(label, options, key, default):
    mem = "_" + key
    st.session_state.setdefault(mem, default)
    cur = st.session_state[mem] if st.session_state[mem] in options else default
    if hasattr(st, "segmented_control"):
        v = st.segmented_control(label, options, default=cur, key=key, label_visibility="collapsed")
    else:
        v = st.radio(label, options, index=options.index(cur), key=key, horizontal=True, label_visibility="collapsed")
    v = v or cur
    st.session_state[mem] = v
    return v


def section(t):
    st.markdown(f"<div class='sec'>{t}</div>", unsafe_allow_html=True)


def tuile(label, val, hint=""):
    return f"<div class='tile'><div class='l'>{esc(label)}</div><div class='v'>{esc(val)}</div><div class='h'>{esc(hint)}</div></div>"


def aujourdhui():
    return datetime.now(PARIS).date()


def maintenant_iso():
    return datetime.now(PARIS).isoformat(timespec="seconds")


def fdate(x):
    if not x:
        return ""
    try:
        return datetime.fromisoformat(str(x)[:19]).strftime("%d/%m/%Y")
    except Exception:
        return str(x)


def fdatetime(x):
    try:
        d = datetime.fromisoformat(str(x).replace("Z", "+00:00"))
        if d.tzinfo:
            d = d.astimezone(PARIS)
        return d.strftime("%d/%m %H:%M")
    except Exception:
        return str(x or "")


def fnum(x, d=1):
    if x is None or x == "":
        return "—"
    try:
        x = float(x)
    except Exception:
        return str(x)
    s = f"{x:,.{d}f}".replace(",", " ").replace(".", ",")
    return s[:-2] if d and s.endswith(",0") else s


def nouveau_code():
    return "".join(_secrets.choice(ALPHABET) for _ in range(8))


def lien_client(code):
    base = APP_URL
    if not base:
        try:
            host = st.context.headers.get("host") or st.context.headers.get("Host")
            base = f"https://{host}" if host else ""
        except Exception:
            base = ""
    return f"{base}/?code={code}" if base else f"(adresse de votre app)/?code={code}"


def ligne_exo(e):
    morceaux = []
    if e.get("series") or e.get("reps"):
        morceaux.append(f"{e.get('series') or '?'} × {e.get('reps') or '?'}")
    if e.get("charge"):
        morceaux.append(str(e["charge"]))
    if e.get("repos"):
        morceaux.append(f"repos {e['repos']}")
    return " · ".join(morceaux)


def barre(label, val, obj, unite):
    if not obj:
        return f"<div class='muted'>{esc(label)} : {fnum(val, 0)} {unite}</div>"
    pct = max(0, min(100, val / obj * 100))
    col = VERT if 85 <= pct <= 110 else AMBRE if pct < 85 else ROUGE
    return (f"<div style='display:flex;justify-content:space-between;font-size:.92rem'><span>{esc(label)}</span>"
            f"<b>{fnum(val, 0)} / {fnum(obj, 0)} {unite}</b></div>"
            f"<div class='bar'><i style='width:{pct:.0f}%;background:{col}'></i></div>")


def fil_messages(msgs, moi):
    if not msgs:
        st.info("Aucun message pour l’instant.")
        return
    h = "".join(f"<div class='msg {'moi' if m['auteur'] == moi else 'lui'}'>{esc(m['texte'])}"
                f"<span class='d'>{'Vous' if m['auteur'] == moi else ('Coach' if m['auteur'] == 'coach' else 'Client')}"
                f" · {fdatetime(m.get('cree_le'))}</span></div>" for m in msgs)
    st.markdown(f"<div style='display:flex;flex-direction:column'>{h}</div>", unsafe_allow_html=True)


def graphique_mesures(mesures):
    df = pd.DataFrame(mesures)
    if df.empty or "poids" not in df or df["poids"].dropna().empty:
        return
    df = df.dropna(subset=["poids"]).sort_values("date")
    fig = go.Figure(go.Scatter(x=pd.to_datetime(df["date"]), y=df["poids"].astype(float), mode="lines+markers",
                               line=dict(color=ROSE, width=3, shape="spline"), marker=dict(size=8, color="#c2185b"),
                               fill="tozeroy", fillcolor="rgba(232,80,138,.08)", name="Poids"))
    y = df["poids"].astype(float)
    fig.update_layout(height=280, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", yaxis_title="kg",
                      font=dict(family="Quicksand, sans-serif", color="#6b3a52"), margin=dict(t=10, b=10, l=10, r=10))
    fig.update_xaxes(gridcolor="rgba(194,24,91,.08)")
    fig.update_yaxes(gridcolor="rgba(194,24,91,.08)", range=[y.min() - 2, y.max() + 2])
    plein(st.plotly_chart, fig, config={"displayModeBar": False})


def tableau_mesures(mesures):
    if not mesures:
        return
    cols = [("poids", "Poids (kg)"), ("taille", "Tour de taille"), ("hanches", "Hanches"), ("poitrine", "Poitrine"),
            ("bras", "Bras"), ("cuisses", "Cuisses")]
    entetes = "".join(f"<th>{l}</th>" for _, l in cols)
    corps = "".join("<tr><td>" + fdate(m["date"]) + "</td>" + "".join(f"<td>{fnum(m.get(c))}</td>" for c, _ in cols) + "</tr>"
                    for m in sorted(mesures, key=lambda m: m["date"], reverse=True)[:12])
    st.markdown(f"<div class='card' style='overflow-x:auto'><table class='tb'><tr><th>Date</th>{entetes}</tr>{corps}</table></div>",
                unsafe_allow_html=True)


def evolution(mesures):
    pts = sorted([m for m in mesures if m.get("poids") is not None], key=lambda m: m["date"])
    if len(pts) < 2:
        return None
    return float(pts[-1]["poids"]) - float(pts[0]["poids"]), pts[0]["date"]


def detail_seance(s, cote_coach):
    """Affiche le contenu d'une séance, et le retour du client si elle est faite."""
    retour = {r.get("i"): r for r in (s.get("retour") or [])}
    for i, e in enumerate(s.get("contenu") or []):
        r = retour.get(i)
        etat = ""
        if s.get("statut") == "faite":
            etat = "✅ " if r and r.get("fait") else "❌ "
        st.markdown(f"{etat}**{esc(e.get('nom'))}** — {esc(ligne_exo(e))}")
        details = []
        if e.get("note"):
            details.append(f"Consigne du coach : {e['note']}")
        if r and (r.get("charge") or r.get("reps")):
            details.append(f"Réalisé : {r.get('reps') or '?'} reps · {r.get('charge') or 'sans charge précisée'}")
        if details:
            st.caption(" · ".join(details))
    if s.get("statut") == "faite":
        st.caption(f"Faite le {fdatetime(s.get('fait_le'))} · difficulté ressentie {s.get('ressenti') or '?'}/10")
        if s.get("commentaire"):
            st.markdown(f"> {esc(s['commentaire'])}")


# ---------- Connexion ----------
def connexion():
    st.session_state.setdefault("role", None)
    if st.session_state.role:
        return
    code = (st.query_params.get("code") or "").strip().upper()
    if code:
        c = lire_un("clients", code=code)
        if c and c.get("actif", True):
            st.session_state.role, st.session_state.client = "client", c
            return
        st.error("Ce code n’est pas valide. Vérifiez le lien envoyé par votre coach.")
    st.markdown("<div class='card'><div class='sec' style='margin-top:0'>👋 Espace client</div>"
                "<div class='muted'>Entrez le code personnel que votre coach vous a donné.</div></div>", unsafe_allow_html=True)
    saisi = st.text_input("Votre code", key="code_saisi", placeholder="Ex. : K7P29QX4").strip().upper()
    if bouton("Entrer dans mon espace", "entrer") and saisi:
        c = lire_un("clients", code=saisi)
        if c and c.get("actif", True):
            st.session_state.role, st.session_state.client = "client", c
            try:
                st.query_params["code"] = saisi
            except Exception:
                pass
            st.rerun()
        else:
            st.error("Code inconnu. Vérifiez-le auprès de votre coach.")
    with st.expander("🔒 Espace coach"):
        if not COACH_PWD:
            st.warning("Ajoutez COACH_PASSWORD dans les Secrets de l’app pour activer l’espace coach.")
        else:
            mdp = st.text_input("Mot de passe", type="password", key="mdp")
            if bouton("Se connecter", "login_coach"):
                if hmac.compare_digest(mdp.encode(), COACH_PWD.encode()):
                    st.session_state.role = "coach"
                    st.rerun()
                else:
                    st.error("Mot de passe incorrect.")
    st.stop()


def deconnexion():
    for k in ("role", "client", "client_sel"):
        st.session_state.pop(k, None)
    try:
        if "code" in st.query_params:
            del st.query_params["code"]
    except Exception:
        pass
    st.rerun()


# ---------- Espace coach ----------
def coach_clients():
    with st.expander("➕ Nouveau client"):
        nom = st.text_input("Nom et prénom", key="nc_nom")
        obj = st.text_input("Objectif", key="nc_obj", placeholder="Ex. : perte de poids, prise de muscle, préparation trail…")
        notes = st.text_area("Notes privées (visibles par vous seul)", key="nc_notes", placeholder="Blessures, disponibilités, matériel…")
        if bouton("Créer le client", "nc_ok"):
            if not nom.strip():
                st.error("Indiquez au moins le nom.")
            else:
                code = nouveau_code()
                while lire_un("clients", code=code):
                    code = nouveau_code()
                c = ajouter("clients", {"nom": nom.strip(), "objectif": obj.strip(), "notes": notes.strip(), "code": code})
                st.session_state.nouveau = c
                st.rerun()
    if st.session_state.get("nouveau"):
        c = st.session_state.nouveau
        st.success(f"Client « {c['nom']} » créé. Envoyez-lui ce lien personnel :")
        st.code(lien_client(c["code"]), language=None)
        st.caption(f"Ou son code : {c['code']} (à entrer sur la page d’accueil de l’app).")
        if bouton("OK, compris", "nc_vu"):
            st.session_state.nouveau = None
            st.rerun()

    voir_archives = st.toggle("Afficher les clients archivés", key="archives") if hasattr(st, "toggle") else False
    clients = lire("clients", ordre="nom.asc")
    clients = [c for c in clients if voir_archives or c.get("actif", True)]
    non_lus = {}
    for m in lire("messages", auteur="client", lu=False):
        non_lus[m["client_id"]] = non_lus.get(m["client_id"], 0) + 1
    seances = lire("seances")
    if not clients:
        st.info("Aucun client pour l’instant. Créez-en un avec « ➕ Nouveau client ».")
    for c in clients:
        ss = [s for s in seances if s["client_id"] == c["id"]]
        faites = [s for s in ss if s.get("statut") == "faite"]
        prevues = [s for s in ss if s.get("statut") != "faite"]
        derniere = max((s.get("fait_le") or "" for s in faites), default="")
        morceaux = [f"**{esc(c['nom'])}**"]
        if c.get("objectif"):
            morceaux.append(esc(c["objectif"]))
        morceaux.append(f"{len(faites)} séance(s) faite(s), {len(prevues)} à faire")
        if derniere:
            morceaux.append(f"dernière le {fdate(derniere)}")
        if non_lus.get(c["id"]):
            morceaux.append(f":orange[💬 {non_lus[c['id']]} nouveau(x)]")
        if not c.get("actif", True):
            morceaux.append("(archivé)")
        if bouton(" · ".join(morceaux), f"cl_{c['id']}"):
            st.session_state.client_sel = c["id"]
            st.rerun()


def coach_fiche(cid):
    c = lire_un("clients", id=cid)
    if not c:
        st.session_state.client_sel = None
        st.rerun()
    if bouton("← Retour aux clients", "retour_clients"):
        st.session_state.client_sel = None
        st.rerun()
    st.markdown(f"<div class='hdr'><div class='hdr-name'>{esc(c['nom'])}</div>"
                f"<div class='hdr-sub'>{esc(c.get('objectif') or 'Objectif non précisé')} · client depuis le {fdate(c.get('cree_le'))}</div></div>",
                unsafe_allow_html=True)
    t_s, t_n, t_suivi, t_r, t_m, t_p = st.tabs(["🏋️ Séances", "🥗 Nutrition", "📈 Suivi", "🍽️ Repas", "💬 Messages", "⚙️ Profil"])
    with t_s:
        coach_seances(c)
    with t_n:
        coach_nutrition(c)
    with t_suivi:
        coach_suivi(c)
    with t_r:
        journal_repas(c, cote_coach=True)
    with t_m:
        messages(c, moi="coach")
    with t_p:
        coach_profil(c)


def coach_seances(c):
    cle = f"brouillon_{c['id']}"
    st.session_state.setdefault(cle, [])
    brouillon = st.session_state[cle]
    with st.expander("➕ Nouvelle séance", expanded=bool(brouillon)):
        titre = st.text_input("Titre", key=f"ns_titre_{c['id']}", placeholder="Ex. : Haut du corps, Cardio fractionné…")
        jour = st.date_input("Date prévue", value=aujourdhui(), key=f"ns_date_{c['id']}", format="DD/MM/YYYY")
        notes = st.text_area("Consignes générales", key=f"ns_notes_{c['id']}", placeholder="Échauffement, objectif de la séance…")
        biblio = lire("exercices", ordre="nom.asc")
        toutes = lire("seances", ordre="cree_le.desc")
        if toutes:
            noms_clients = {x["id"]: x["nom"] for x in lire("clients")}
            modeles = {f"{s.get('titre') or 'Sans titre'} · {noms_clients.get(s['client_id'], '?')} · {fdate(s.get('date_prevue'))}": s
                       for s in toutes[:60]}
            choisi = st.selectbox("Partir d’une séance existante (facultatif)", ["—"] + list(modeles), key=f"ns_modele_{c['id']}")
            if choisi != "—" and bouton("Copier ses exercices", f"ns_copier_{c['id']}"):
                st.session_state[cle] = [dict(e) for e in (modeles[choisi].get("contenu") or [])]
                st.rerun()
        if not biblio:
            st.info("Votre bibliothèque d’exercices est vide : remplissez-la dans l’onglet « 🏋️ Exercices ».")
        else:
            section("Ajouter un exercice")
            par_id = {e["id"]: e for e in biblio}
            exo_id = st.selectbox("Exercice", list(par_id), format_func=lambda i: f"{par_id[i]['nom']} ({par_id[i].get('groupe') or '—'})",
                                  key=f"ns_exo_{c['id']}")
            a1, a2 = st.columns(2)
            with a1:
                series = st.text_input("Séries", key=f"ns_series_{c['id']}", placeholder="4")
                charge = st.text_input("Charge", key=f"ns_charge_{c['id']}", placeholder="60 kg, poids du corps…")
            with a2:
                reps = st.text_input("Répétitions ou durée", key=f"ns_reps_{c['id']}", placeholder="8-10, 30 s, 5 km…")
                repos = st.text_input("Repos", key=f"ns_repos_{c['id']}", placeholder="90 s")
            note = st.text_input("Consigne pour cet exercice (facultatif)", key=f"ns_note_{c['id']}")
            if bouton("➕ Ajouter à la séance", f"ns_add_{c['id']}"):
                e = par_id[exo_id]
                brouillon.append({"exo_id": e["id"], "nom": e["nom"], "video": e.get("video") or "", "consignes": e.get("consignes") or "",
                                  "series": series.strip(), "reps": reps.strip(), "charge": charge.strip(), "repos": repos.strip(),
                                  "note": note.strip()})
                st.rerun()
        if brouillon:
            section(f"Séance en préparation ({len(brouillon)} exercice(s))")
            for i, e in enumerate(list(brouillon)):
                if bouton(f"🗑️ {e['nom']} — {ligne_exo(e) or 'à préciser'}", f"ns_del_{c['id']}_{i}"):
                    brouillon.pop(i)
                    st.rerun()
            st.caption("Touchez un exercice pour le retirer.")
            if bouton("💾 Enregistrer et envoyer la séance au client", f"ns_save_{c['id']}"):
                ajouter("seances", {"client_id": c["id"], "titre": titre.strip() or "Séance", "date_prevue": jour.isoformat(),
                                    "contenu": brouillon, "notes": notes.strip(), "statut": "prevue"})
                st.session_state[cle] = []
                st.toast("Séance envoyée au client ✅")
                st.rerun()

    seances = lire("seances", client_id=c["id"], ordre="date_prevue.desc")
    prevues = sorted([s for s in seances if s.get("statut") != "faite"], key=lambda s: s.get("date_prevue") or "")
    faites = [s for s in seances if s.get("statut") == "faite"]
    section(f"À faire ({len(prevues)})")
    if not prevues:
        st.caption("Aucune séance en attente.")
    for s in prevues:
        with st.expander(f"📅 {fdate(s.get('date_prevue'))} · {s.get('titre') or 'Séance'}"):
            if s.get("notes"):
                st.caption(s["notes"])
            detail_seance(s, True)
            if bouton("🗑️ Supprimer cette séance", f"del_s_{s['id']}"):
                supprimer("seances", id=s["id"])
                st.rerun()
    section(f"Faites ({len(faites)})")
    if not faites:
        st.caption("Aucune séance faite pour l’instant.")
    for s in sorted(faites, key=lambda s: s.get("fait_le") or "", reverse=True)[:20]:
        with st.expander(f"✅ {fdate(s.get('fait_le'))} · {s.get('titre') or 'Séance'} · difficulté {s.get('ressenti') or '?'}/10"):
            detail_seance(s, True)


def coach_nutrition(c):
    n = lire_un("nutrition", client_id=c["id"]) or {}
    st.caption("Ces objectifs et menus apparaissent dans l’espace du client, qui peut noter ses repas en face.")
    a1, a2 = st.columns(2)
    with a1:
        cal = st.number_input("Calories par jour (kcal)", min_value=0, max_value=10000, value=int(n.get("calories") or 0), step=50, key=f"nu_cal_{c['id']}")
        glu = st.number_input("Glucides (g)", min_value=0, max_value=2000, value=int(n.get("glucides") or 0), step=5, key=f"nu_glu_{c['id']}")
    with a2:
        pro = st.number_input("Protéines (g)", min_value=0, max_value=1000, value=int(n.get("proteines") or 0), step=5, key=f"nu_pro_{c['id']}")
        lip = st.number_input("Lipides (g)", min_value=0, max_value=1000, value=int(n.get("lipides") or 0), step=5, key=f"nu_lip_{c['id']}")
    if cal and (pro or glu or lip):
        total = pro * 4 + glu * 4 + lip * 9
        st.caption(f"Les macros donnent {total:.0f} kcal ({'cohérent' if abs(total - cal) <= cal * 0.08 else 'écart avec l’objectif de calories'}).")
    menus = st.text_area("Menus types et conseils", value=n.get("menus") or "", height=220, key=f"nu_menus_{c['id']}",
                         placeholder="Petit-déjeuner : …\nDéjeuner : …\nCollation : …\nDîner : …\n\nConseils : …")
    if bouton("💾 Enregistrer le plan nutrition", f"nu_save_{c['id']}"):
        val = {"calories": int(cal) or None, "proteines": int(pro) or None, "glucides": int(glu) or None,
               "lipides": int(lip) or None, "menus": menus.strip(), "maj": maintenant_iso()}
        if n.get("id"):
            modifier("nutrition", {"id": n["id"]}, **val)
        else:
            ajouter("nutrition", dict(val, client_id=c["id"]))
        st.toast("Plan nutrition enregistré ✅")
        st.rerun()
    if n.get("maj"):
        st.caption(f"Dernière mise à jour : {fdatetime(n['maj'])}")


def coach_suivi(c):
    mesures = lire("mesures", client_id=c["id"], ordre="date.asc")
    seances = lire("seances", client_id=c["id"])
    il_y_a_30 = (aujourdhui() - timedelta(days=30)).isoformat()
    faites_30 = [s for s in seances if s.get("statut") == "faite" and (s.get("fait_le") or "")[:10] >= il_y_a_30]
    prevues_30 = [s for s in seances if (s.get("date_prevue") or "") >= il_y_a_30 and (s.get("date_prevue") or "") <= aujourdhui().isoformat()]
    ressentis = [s["ressenti"] for s in faites_30 if s.get("ressenti")]
    ev = evolution(mesures)
    dernier = next((m for m in reversed(mesures) if m.get("poids") is not None), None)
    tiles = [tuile("Séances faites (30 j)", str(len(faites_30)), f"sur {len(prevues_30)} prévue(s)"),
             tuile("Difficulté moyenne", f"{sum(ressentis) / len(ressentis):.1f}/10" if ressentis else "—", "ressentie (30 j)"),
             tuile("Poids actuel", f"{fnum(dernier['poids'])} kg" if dernier else "—", fdate(dernier["date"]) if dernier else "")]
    if ev:
        tiles.append(tuile("Évolution du poids", f"{'+' if ev[0] > 0 else ''}{fnum(ev[0])} kg", f"depuis le {fdate(ev[1])}"))
    st.markdown("<div class='grid'>" + "".join(tiles) + "</div>", unsafe_allow_html=True)
    if mesures:
        section("Poids")
        graphique_mesures(mesures)
        section("Mensurations (cm)")
        tableau_mesures(mesures)
    else:
        st.info("Le client n’a pas encore saisi de mesures.")


def coach_profil(c):
    section("Accès du client")
    st.markdown(f"<div class='card'><div class='muted'>Code personnel</div><div class='code'>{esc(c['code'])}</div></div>", unsafe_allow_html=True)
    st.code(lien_client(c["code"]), language=None)
    st.caption("Envoyez ce lien au client. En l’ouvrant, il arrive directement dans son espace ; il peut l’ajouter à l’écran d’accueil de son téléphone.")
    if bouton("🔁 Générer un nouveau code (l’ancien ne marchera plus)", f"newcode_{c['id']}"):
        code = nouveau_code()
        while lire_un("clients", code=code):
            code = nouveau_code()
        modifier("clients", {"id": c["id"]}, code=code)
        st.rerun()
    section("Informations")
    nom = st.text_input("Nom", value=c["nom"], key=f"pr_nom_{c['id']}")
    obj = st.text_input("Objectif", value=c.get("objectif") or "", key=f"pr_obj_{c['id']}")
    notes = st.text_area("Notes privées", value=c.get("notes") or "", key=f"pr_notes_{c['id']}")
    if bouton("💾 Enregistrer", f"pr_save_{c['id']}") and nom.strip():
        modifier("clients", {"id": c["id"]}, nom=nom.strip(), objectif=obj.strip(), notes=notes.strip())
        st.toast("Profil enregistré ✅")
        st.rerun()
    section("Archiver ou supprimer")
    if c.get("actif", True):
        if bouton("📦 Archiver (le client ne pourra plus se connecter)", f"arch_{c['id']}"):
            modifier("clients", {"id": c["id"]}, actif=False)
            st.rerun()
    elif bouton("♻️ Réactiver ce client", f"react_{c['id']}"):
        modifier("clients", {"id": c["id"]}, actif=True)
        st.rerun()
    ok = st.checkbox("Je confirme la suppression définitive de ce client et de toutes ses données", key=f"conf_del_{c['id']}")
    if bouton("🗑️ Supprimer définitivement", f"del_c_{c['id']}") and ok:
        supprimer("clients", id=c["id"])
        st.session_state.client_sel = None
        st.rerun()


def coach_exercices():
    biblio = lire("exercices", ordre="nom.asc")
    if not biblio:
        st.info("Votre bibliothèque est vide. Vous pouvez partir d’une liste de départ, puis la compléter.")
        if bouton(f"📚 Ajouter {len(DEPART)} exercices courants", "seed"):
            for nom, groupe, consignes in DEPART:
                ajouter("exercices", {"nom": nom, "groupe": groupe, "consignes": consignes, "video": ""})
            st.rerun()
    with st.expander("➕ Nouvel exercice"):
        nom = st.text_input("Nom", key="ne_nom")
        groupe = st.selectbox("Groupe", GROUPES, key="ne_groupe")
        video = st.text_input("Lien vidéo (YouTube…) facultatif", key="ne_video", placeholder="https://www.youtube.com/watch?v=…")
        consignes = st.text_area("Consignes d’exécution", key="ne_consignes")
        if bouton("Ajouter l’exercice", "ne_ok") and nom.strip():
            ajouter("exercices", {"nom": nom.strip(), "groupe": groupe, "video": video.strip(), "consignes": consignes.strip()})
            st.toast("Exercice ajouté ✅")
            st.rerun()
    for g in GROUPES:
        exos = [e for e in biblio if (e.get("groupe") or "Autre") == g]
        if not exos:
            continue
        section(f"{g} ({len(exos)})")
        for e in exos:
            with st.expander(e["nom"] + ("  ▶️" if e.get("video") else "")):
                n = st.text_input("Nom", value=e["nom"], key=f"ex_nom_{e['id']}")
                gr = st.selectbox("Groupe", GROUPES, index=GROUPES.index(g), key=f"ex_gr_{e['id']}")
                v = st.text_input("Lien vidéo", value=e.get("video") or "", key=f"ex_v_{e['id']}")
                cs = st.text_area("Consignes", value=e.get("consignes") or "", key=f"ex_c_{e['id']}")
                c1, c2 = st.columns(2)
                with c1:
                    if bouton("💾 Enregistrer", f"ex_save_{e['id']}") and n.strip():
                        modifier("exercices", {"id": e["id"]}, nom=n.strip(), groupe=gr, video=v.strip(), consignes=cs.strip())
                        st.rerun()
                with c2:
                    if bouton("🗑️ Supprimer", f"ex_del_{e['id']}"):
                        supprimer("exercices", id=e["id"])
                        st.rerun()
    st.caption("Modifier un exercice ici ne change pas les séances déjà envoyées : chaque séance garde sa copie.")


def coach_messages():
    clients = [c for c in lire("clients", ordre="nom.asc") if c.get("actif", True)]
    if not clients:
        st.info("Aucun client pour l’instant.")
        return
    non_lus = {}
    for m in lire("messages", auteur="client", lu=False):
        non_lus[m["client_id"]] = non_lus.get(m["client_id"], 0) + 1
    clients.sort(key=lambda c: -non_lus.get(c["id"], 0))
    par_id = {c["id"]: c for c in clients}
    cid = st.selectbox("Conversation avec", list(par_id),
                       format_func=lambda i: par_id[i]["nom"] + (f"  ·  💬 {non_lus[i]} nouveau(x)" if non_lus.get(i) else ""),
                       key="msg_client")
    messages(par_id[cid], moi="coach")


# ---------- Commun coach / client ----------
def messages(c, moi):
    autre = "client" if moi == "coach" else "coach"
    msgs = lire("messages", client_id=c["id"], ordre="cree_le.asc")
    if any(m["auteur"] == autre and not m.get("lu") for m in msgs):
        modifier("messages", {"client_id": c["id"], "auteur": autre, "lu": False}, lu=True)
    fil_messages(msgs[-50:], moi)
    texte = st.text_area("Votre message", key=f"msg_{moi}_{c['id']}", placeholder="Écrivez ici…")
    if bouton("📨 Envoyer", f"send_{moi}_{c['id']}") and texte.strip():
        ajouter("messages", {"client_id": c["id"], "auteur": moi, "texte": texte.strip()})
        st.session_state[f"msg_{moi}_{c['id']}_vider"] = True
        st.rerun()


def journal_repas(c, cote_coach=False):
    n = lire_un("nutrition", client_id=c["id"]) or {}
    jour = st.date_input("Jour", value=aujourdhui(), key=f"rj_{'c' if cote_coach else 'k'}_{c['id']}", format="DD/MM/YYYY")
    repas = lire("repas", client_id=c["id"], date=jour.isoformat(), ordre="cree_le.asc")
    cal = sum(r.get("calories") or 0 for r in repas)
    pro = sum(r.get("proteines") or 0 for r in repas)
    st.markdown("<div class='card'>" + barre("Calories", cal, n.get("calories"), "kcal") + barre("Protéines", pro, n.get("proteines"), "g")
                + "</div>", unsafe_allow_html=True)
    if not repas:
        st.caption("Aucun repas noté ce jour-là.")
    for r in repas:
        infos = " · ".join(x for x in [f"{r['calories']} kcal" if r.get("calories") else "", f"{r['proteines']} g prot." if r.get("proteines") else ""] if x)
        st.markdown(f"**{esc(r.get('moment') or 'Repas')}** — {esc(r.get('description'))}" + (f"  \n<span class='muted'>{infos}</span>" if infos else ""),
                    unsafe_allow_html=True)
        if not cote_coach and bouton("🗑️ Retirer", f"del_r_{r['id']}"):
            supprimer("repas", id=r["id"])
            st.rerun()
    if cote_coach:
        semaine = lire("repas", client_id=c["id"], ordre="date.desc")
        jours = {}
        for r in semaine:
            if r["date"] >= (aujourdhui() - timedelta(days=6)).isoformat():
                jours.setdefault(r["date"], 0)
                jours[r["date"]] += r.get("calories") or 0
        if jours:
            section("7 derniers jours")
            corps = "".join(f"<tr><td>{fdate(d)}</td><td>{fnum(v, 0)} kcal</td></tr>" for d, v in sorted(jours.items(), reverse=True))
            st.markdown(f"<div class='card'><table class='tb'><tr><th>Jour</th><th>Calories notées</th></tr>{corps}</table></div>",
                        unsafe_allow_html=True)
        return
    section("Ajouter un repas")
    moment = st.selectbox("Moment", MOMENTS, key=f"ra_m_{c['id']}")
    desc = st.text_area("Qu’avez-vous mangé ?", key=f"ra_d_{c['id']}", placeholder="Ex. : 150 g de poulet, riz, haricots verts")
    a1, a2 = st.columns(2)
    with a1:
        kcal = st.number_input("Calories (si vous les connaissez)", min_value=0, max_value=5000, value=0, step=10, key=f"ra_k_{c['id']}")
    with a2:
        prot = st.number_input("Protéines en g (facultatif)", min_value=0, max_value=500, value=0, step=1, key=f"ra_p_{c['id']}")
    if bouton("➕ Ajouter ce repas", f"ra_ok_{c['id']}") and desc.strip():
        ajouter("repas", {"client_id": c["id"], "date": jour.isoformat(), "moment": moment, "description": desc.strip(),
                          "calories": int(kcal) or None, "proteines": int(prot) or None})
        st.toast("Repas ajouté ✅")
        st.rerun()


# ---------- Espace client ----------
def client_seances(c):
    seances = lire("seances", client_id=c["id"], ordre="date_prevue.asc")
    prevues = [s for s in seances if s.get("statut") != "faite"]
    faites = sorted([s for s in seances if s.get("statut") == "faite"], key=lambda s: s.get("fait_le") or "", reverse=True)
    section(f"À faire ({len(prevues)})")
    if not prevues:
        st.info("Pas de séance en attente. Votre coach vous en enverra bientôt 💪")
    for k, s in enumerate(prevues):
        en_retard = (s.get("date_prevue") or "9999") < aujourdhui().isoformat()
        with st.expander(f"{'⏰' if en_retard else '📅'} {fdate(s.get('date_prevue'))} · {s.get('titre') or 'Séance'}", expanded=(k == 0)):
            if s.get("notes"):
                st.markdown(f"<div class='card'>{esc(s['notes'])}</div>", unsafe_allow_html=True)
            retour = []
            for i, e in enumerate(s.get("contenu") or []):
                st.markdown(f"**{i + 1}. {esc(e.get('nom'))}** — {esc(ligne_exo(e))}")
                if e.get("note"):
                    st.caption(f"Consigne du coach : {e['note']}")
                if e.get("consignes"):
                    st.caption(f"Exécution : {e['consignes']}")
                if str(e.get("video") or "").startswith("https://"):
                    st.markdown(f"[▶️ Voir la vidéo]({e['video']})")
                fait = st.checkbox("Fait", value=True, key=f"f_{s['id']}_{i}")
                b1, b2 = st.columns(2)
                with b1:
                    reps = st.text_input("Répétitions faites", key=f"r_{s['id']}_{i}", placeholder=e.get("reps") or "")
                with b2:
                    charge = st.text_input("Charge utilisée", key=f"c_{s['id']}_{i}", placeholder=e.get("charge") or "")
                retour.append({"i": i, "fait": bool(fait), "reps": reps.strip(), "charge": charge.strip()})
            ressenti = st.slider("Difficulté ressentie", 1, 10, 6, key=f"res_{s['id']}")
            com = st.text_area("Un commentaire pour votre coach ?", key=f"com_{s['id']}", placeholder="Douleur, fatigue, sensations…")
            if bouton("✅ Valider la séance", f"val_{s['id']}"):
                modifier("seances", {"id": s["id"]}, statut="faite", fait_le=maintenant_iso(), retour=retour,
                         ressenti=int(ressenti), commentaire=com.strip())
                st.toast("Bravo, séance validée ! 💪")
                st.rerun()
    if faites:
        section(f"Déjà faites ({len(faites)})")
        for s in faites[:15]:
            with st.expander(f"✅ {fdate(s.get('fait_le'))} · {s.get('titre') or 'Séance'}"):
                detail_seance(s, False)


def client_nutrition(c):
    n = lire_un("nutrition", client_id=c["id"])
    if not n:
        st.info("Votre coach n’a pas encore préparé votre plan nutrition.")
    else:
        tiles = [tuile("Calories", f"{fnum(n.get('calories'), 0)} kcal" if n.get("calories") else "—", "par jour"),
                 tuile("Protéines", f"{fnum(n.get('proteines'), 0)} g" if n.get("proteines") else "—", "par jour"),
                 tuile("Glucides", f"{fnum(n.get('glucides'), 0)} g" if n.get("glucides") else "—", "par jour"),
                 tuile("Lipides", f"{fnum(n.get('lipides'), 0)} g" if n.get("lipides") else "—", "par jour")]
        st.markdown("<div class='grid'>" + "".join(tiles) + "</div>", unsafe_allow_html=True)
        if n.get("menus"):
            section("Menus types et conseils")
            st.markdown(f"<div class='card' style='white-space:pre-wrap'>{esc(n['menus'])}</div>", unsafe_allow_html=True)
    section("Mon journal alimentaire")
    journal_repas(c, cote_coach=False)


def client_suivi(c):
    mesures = lire("mesures", client_id=c["id"], ordre="date.asc")
    ev = evolution(mesures)
    if ev:
        st.markdown("<div class='grid'>" + tuile("Évolution du poids", f"{'+' if ev[0] > 0 else ''}{fnum(ev[0])} kg", f"depuis le {fdate(ev[1])}")
                    + "</div>", unsafe_allow_html=True)
    with st.expander("➕ Ajouter une mesure", expanded=not mesures):
        jour = st.date_input("Date", value=aujourdhui(), key="me_date", format="DD/MM/YYYY")
        poids = st.number_input("Poids (kg)", min_value=0.0, max_value=400.0, value=None, step=0.1, key="me_poids")
        a1, a2 = st.columns(2)
        with a1:
            taille = st.number_input("Tour de taille (cm)", min_value=0.0, max_value=300.0, value=None, step=0.5, key="me_taille")
            poitrine = st.number_input("Poitrine (cm)", min_value=0.0, max_value=300.0, value=None, step=0.5, key="me_poitrine")
            cuisses = st.number_input("Cuisse (cm)", min_value=0.0, max_value=200.0, value=None, step=0.5, key="me_cuisses")
        with a2:
            hanches = st.number_input("Hanches (cm)", min_value=0.0, max_value=300.0, value=None, step=0.5, key="me_hanches")
            bras = st.number_input("Bras (cm)", min_value=0.0, max_value=100.0, value=None, step=0.5, key="me_bras")
        notes = st.text_input("Remarque (facultatif)", key="me_notes")
        if bouton("💾 Enregistrer la mesure", "me_ok"):
            vals = {"poids": poids, "taille": taille, "hanches": hanches, "poitrine": poitrine, "bras": bras, "cuisses": cuisses}
            if all(v is None for v in vals.values()):
                st.error("Indiquez au moins une mesure.")
            else:
                ajouter("mesures", dict({k: v for k, v in vals.items() if v is not None}, client_id=c["id"],
                                        date=jour.isoformat(), notes=notes.strip()))
                st.toast("Mesure enregistrée ✅")
                st.rerun()
    if mesures:
        section("Mon poids")
        graphique_mesures(mesures)
        section("Mes mensurations (cm)")
        tableau_mesures(mesures)
        dernieres = sorted(mesures, key=lambda m: m["date"], reverse=True)[:5]
        with st.expander("Supprimer une mesure"):
            for m in dernieres:
                if bouton(f"🗑️ {fdate(m['date'])} · {fnum(m.get('poids'))} kg", f"del_m_{m['id']}"):
                    supprimer("mesures", id=m["id"])
                    st.rerun()


# ---------- Application ----------
def banniere(sous_titre):
    chips = "".join(f"<span>{esc(b)}</span>" for b in BIO)
    st.markdown(
        "<div class='banner'><div class='bn-content'><div class='bn-hearts'>♡ ♡ ♡</div>"
        f"<div class='bn-name'>{esc(TITRE)}</div><div class='bn-coaching'>COACHING</div>"
        "<div class='bn-role'>💪 Coach sportif diplômé</div>"
        f"<div class='bn-chips'>{chips}</div><div class='bn-sub'>{esc(sous_titre)}</div></div></div>",
        unsafe_allow_html=True)


def page_configuration():
    banniere("Configuration à terminer")
    st.warning("La base de données n’est pas encore reliée. Ajoutez SUPABASE_URL et SUPABASE_KEY dans les Secrets de l’app "
               "(⋮ > Settings > Secrets), puis redémarrez-la.")
    st.stop()


def principal():
    if not SB_URL or not SB_KEY:
        page_configuration()
    for k in [k for k in st.session_state.keys() if str(k).endswith("_vider")]:
        st.session_state.pop(k, None)
        cible = str(k)[: -len("_vider")]
        st.session_state.pop(cible, None)
    role = st.session_state.get("role")
    if not role:
        banniere("Votre espace d’entraînement et de nutrition")
        connexion()
        role = st.session_state.get("role")
    if role == "coach":
        if st.session_state.get("client_sel"):
            banniere("Espace coach")
            coach_fiche(st.session_state.client_sel)
        else:
            banniere("Espace coach")
            page = choix("Menu", ["👥 Clients", "🏋️ Exercices", "💬 Messages"], "menu_coach", "👥 Clients")
            if page == "👥 Clients":
                coach_clients()
            elif page == "🏋️ Exercices":
                coach_exercices()
            else:
                coach_messages()
    else:
        c = lire_un("clients", id=st.session_state.client["id"])
        if not c or not c.get("actif", True):
            st.error("Votre accès n’est plus actif. Contactez votre coach.")
            deconnexion()
        st.session_state.client = c
        banniere(f"Bonjour {c['nom'].split(' ')[0]} 👋")
        non_lus = len(lire("messages", client_id=c["id"], auteur="coach", lu=False))
        if non_lus:
            st.info(f"💬 Vous avez {non_lus} nouveau(x) message(s) de votre coach.")
        page = choix("Menu", ["🏋️ Séances", "🥗 Nutrition", "📈 Suivi", "💬 Messages"], "menu_client", "🏋️ Séances")
        if page == "🏋️ Séances":
            client_seances(c)
        elif page == "🥗 Nutrition":
            client_nutrition(c)
        elif page == "📈 Suivi":
            client_suivi(c)
        else:
            messages(c, moi="client")
    st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
    if bouton("🚪 Se déconnecter", "logout"):
        deconnexion()


try:
    principal()
except ErreurBase as e:
    st.error(f"Problème avec la base de données : {e}. Vérifiez SUPABASE_URL et SUPABASE_KEY dans les Secrets, "
             "et que le script des tables a bien été lancé dans Supabase.")
