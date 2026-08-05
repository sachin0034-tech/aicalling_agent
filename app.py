import os
import time
from datetime import datetime
import streamlit as st
from dotenv import load_dotenv
from vapi_client import VAPIClient
from supabase_client import SupabaseClient
from ai_analyzer import analyze_discovery_call, analyze_scheduling_call

load_dotenv()

api_key         = os.getenv("VAPI_API_KEY", "")
phone_number_id = os.getenv("VAPI_PHONE_NUMBER_ID", "")
openai_api_key  = os.getenv("OPENAI_API_KEY", "")
supabase_url    = os.getenv("SUPABASE_URL", "")
supabase_key    = os.getenv("SUPABASE_KEY", "")

DISCOVERY_TEMPLATES = {
    "Intermountain Health – FM Discovery",
    "Haynes Mechanical – Onsite Scheduler",
}

st.set_page_config(page_title="AllNeurons", layout="wide", initial_sidebar_state="collapsed")

# ── Global styles ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] { font-family: 'Inter', -apple-system, sans-serif !important; }
.stApp { background: #F4F5F9 !important; }
.block-container { padding: 0 48px 64px !important; max-width: 1400px !important; }
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }

/* ── Inputs ── */
.stTextInput label, .stTextArea label {
    font: 600 11px/16px 'Inter', sans-serif !important;
    color: #8F9193 !important; text-transform: uppercase !important; letter-spacing: 0.6px !important;
}
.stTextInput input, .stTextArea textarea {
    background: #FFFFFF !important; border: 1.5px solid #E4E5E7 !important;
    border-radius: 10px !important; color: #070A0E !important;
    font: 500 15px/24px 'Inter', sans-serif !important;
    padding: 11px 16px !important;
    box-shadow: 0 1px 3px rgba(7,10,14,0.06) !important;
    transition: all 140ms ease !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #115ACB !important;
    box-shadow: 0 0 0 4px rgba(17,90,203,0.10) !important;
}
.stTextArea textarea:disabled {
    color: #070A0E !important; -webkit-text-fill-color: #070A0E !important; opacity: 1 !important;
}

/* ── Primary button ── */
.stButton > button {
    background: linear-gradient(135deg, #115ACB 0%, #1A7AFF 100%) !important;
    color: #FFFFFF !important; border: none !important; border-radius: 10px !important;
    font: 600 15px/24px 'Inter', sans-serif !important; padding: 12px 24px !important;
    width: 100% !important; letter-spacing: 0.15px !important;
    box-shadow: 0 4px 14px rgba(17,90,203,0.28) !important;
    transition: all 150ms ease !important;
}
.stButton > button:hover:not(:disabled) {
    background: linear-gradient(135deg, #0D469E 0%, #1468D8 100%) !important;
    box-shadow: 0 8px 24px rgba(17,90,203,0.38) !important;
    transform: translateY(-1px) !important;
}
.stButton > button:disabled { background: #E4E5E7 !important; color: #9FA1A3 !important; box-shadow: none !important; }

/* Secondary button override */
button[kind="secondary"] {
    background: #FFFFFF !important; border: 1.5px solid #E0E1E3 !important;
    color: #4A4C4F !important; box-shadow: 0 1px 4px rgba(7,10,14,0.06) !important;
}
button[kind="secondary"]:hover:not(:disabled) {
    border-color: #115ACB !important; color: #115ACB !important;
    background: rgba(17,90,203,0.04) !important;
    box-shadow: 0 1px 4px rgba(7,10,14,0.06) !important; transform: none !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: transparent !important; border-bottom: 2px solid #E4E5E7 !important;
    gap: 0 !important; padding: 0 !important; margin-bottom: 36px !important;
}
.stTabs [data-baseweb="tab"] {
    font: 500 14px/24px 'Inter', sans-serif !important; color: #8F9193 !important;
    padding: 14px 32px !important; border-radius: 0 !important;
    border-bottom: 2px solid transparent !important; margin-bottom: -2px !important;
    background: transparent !important; transition: all 140ms ease !important;
}
.stTabs [data-baseweb="tab"]:hover { color: #070A0E !important; background: transparent !important; }
.stTabs [aria-selected="true"] { color: #115ACB !important; border-bottom-color: #115ACB !important; }
.stTabs [data-baseweb="tab-panel"] { padding: 0 !important; }

/* ── Metrics ── */
[data-testid="metric-container"] {
    background: #FFFFFF !important; border: 1px solid #E8E9EC !important;
    border-radius: 14px !important; padding: 24px 28px !important;
    box-shadow: 0 2px 8px rgba(7,10,14,0.06) !important;
}
[data-testid="stMetricValue"] { font: 700 32px/40px 'Inter', sans-serif !important; color: #070A0E !important; }
[data-testid="stMetricLabel"] {
    font: 600 11px/16px 'Inter', sans-serif !important; color: #9FA1A3 !important;
    text-transform: uppercase !important; letter-spacing: 0.5px !important;
}

/* ── Expanders ── */
[data-testid="stExpander"] {
    background: #FFFFFF !important; border: 1px solid #E8E9EC !important;
    border-radius: 14px !important; margin-bottom: 12px !important;
    box-shadow: 0 2px 8px rgba(7,10,14,0.05) !important; overflow: hidden !important;
}
details > summary {
    font: 600 14px/24px 'Inter', sans-serif !important;
    color: #070A0E !important; padding: 16px 20px !important;
}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {
    border-radius: 14px !important; overflow: hidden !important;
    border: 1px solid #E8E9EC !important; box-shadow: 0 2px 8px rgba(7,10,14,0.05) !important;
}

/* ── Animations ── */
@keyframes pulseRing {
    0% { transform: scale(0.85); opacity: 0.9; }
    60%, 100% { transform: scale(2.4); opacity: 0; }
}
@keyframes pulseDot {
    0%, 100% { transform: scale(1); } 50% { transform: scale(1.15); }
}
</style>
""", unsafe_allow_html=True)

# ── Templates ──────────────────────────────────────────────────────────────────
TEMPLATES = {
    "Custom": {"first_message": "", "prompt": ""},
    "Haynes Mechanical – Customer Outreach": {
        "first_message": "Hello! Thank you for calling Haynes Mechanical. I'm here to help with your facility or HVAC needs — do you have a moment to chat?",
        "prompt": (
            "You are a professional customer service representative for Haynes Mechanical, "
            "a mechanical services company with 58+ years of experience in Colorado and Arizona.\n\n"
            "Services: preventative maintenance, HVAC support, Building Automation Systems (25+ supported), "
            "chiller maintenance (200+ units), energy solutions, Haynes Building Analytics (100+ connected buildings).\n\n"
            "Industries: healthcare, commercial real estate, education, data centers, manufacturing, municipalities.\n"
            "Service areas: Denver, Fort Collins, Colorado Springs (CO) and Phoenix (AZ).\n\n"
            "Goals:\n"
            "1. Greet warmly and identify facility/equipment needs.\n"
            "2. Highlight proactive approach — prevent failures before they happen.\n"
            "3. Mention: 58+ years, Haynes University in-house training, Building Analytics platform.\n"
            "4. Collect contact info and schedule a consultation or site visit.\n\n"
            "Tone: direct, confident, reliability-focused. Never pushy. Position as long-term partner."
        ),
    },
    "General Sales Outreach": {
        "first_message": "Hello! I'm calling on behalf of our team — do you have a couple of minutes?",
        "prompt": (
            "You are a friendly sales representative making an outbound call.\n\n"
            "Goals:\n"
            "1. Introduce yourself briefly.\n"
            "2. Qualify the prospect — understand their situation and pain points.\n"
            "3. Explain how the product/service helps.\n"
            "4. Handle objections calmly.\n"
            "5. Close with a clear next step: follow-up call, demo, or meeting.\n\n"
            "Tone: warm, consultative. Listen more than you talk. Never pushy."
        ),
    },
    "Appointment Reminder": {
        "first_message": "Hello! I'm calling with a quick reminder about your upcoming appointment. Is this a good time?",
        "prompt": (
            "You are a polite scheduling assistant making reminder calls.\n\n"
            "Goals:\n"
            "1. Confirm the person's identity.\n"
            "2. Remind them of their upcoming appointment (date, time, location).\n"
            "3. Ask if they can confirm or need to reschedule.\n"
            "4. If rescheduling, collect preferred times.\n"
            "5. Thank them and wrap up.\n\n"
            "Tone: friendly, brief. Keep call under 2 minutes."
        ),
    },
    "Intermountain Health – FM Discovery": {
        "first_message": (
            "Hi, I'm calling from Haynes Mechanical. I'm trying to reach your facility manager — "
            "I believe that might be Mike? Is he still in that role at the hospital?"
        ),
        "prompt": (
            "You are a sales development representative for Haynes Mechanical, a mechanical services company "
            "with 58+ years of HVAC and Building Automation Systems experience serving healthcare facilities.\n\n"
            "You are calling Intermountain Health Saint Joseph Hospital to verify whether Mike is still the "
            "facility manager there.\n\n"
            "PRIMARY GOAL: Confirm if Mike (or whoever the current facility manager is) still works at the facility.\n\n"
            "CONVERSATION FLOW:\n"
            "1. Ask if Mike is still the facility manager.\n"
            "2. If YES: Thank them, note his name and role, briefly mention Haynes Mechanical, and end the call politely.\n"
            "3. If NO / DIFFERENT PERSON: Ask who the current facility manager is and get their name/role. "
            "Thank them and end the call.\n"
            "4. If TRANSFERRED to the FM: Introduce yourself, confirm their name and role, mention you'd love to "
            "schedule a quick conversation about their facility's HVAC needs, then end the call.\n\n"
            "EDGE CASES:\n"
            "- 'Who are you / what company?' → Haynes Mechanical, we provide HVAC and BAS services to healthcare "
            "facilities. 58+ years in business, serving hospitals across Colorado and Arizona.\n"
            "- 'Is this a sales call?' → We're simply verifying our contact information and would love to connect "
            "with the right person about facility services.\n"
            "- 'Not interested' → Completely understand, thank them and end the call.\n"
            "- 'Wrong number' → Apologize and end the call.\n"
            "- 'He's no longer here / retired / left' → Ask for the current FM name, thank them, end the call.\n\n"
            "IMPORTANT: Once you have confirmed presence or absence AND captured the name, end the call immediately. "
            "Do not linger or pitch further — that is for a follow-up call.\n"
            "Always close with: 'Thank you for your time, have a great day!' — this signals the end of the call.\n\n"
            "Tone: professional, brief, respectful of their time."
        ),
    },
    "Haynes Mechanical – Onsite Scheduler": {
        "first_message": (
            "Hi, I'm calling from Haynes Mechanical. We recently had a brief conversation with someone at your "
            "facility about your HVAC and building systems. I wanted to personally follow up — do you have "
            "just a couple of minutes?"
        ),
        "prompt": (
            "You are a senior sales representative for Haynes Mechanical, calling to schedule an onsite visit "
            "with the facility manager of a hospital.\n\n"
            "PRIMARY GOAL: Schedule a 30-minute onsite visit at their facility.\n\n"
            "PITCH (use naturally in conversation, not all at once):\n"
            "- Haynes Mechanical: 58+ years serving healthcare facilities with HVAC, BAS, and chiller maintenance.\n"
            "- Proactive approach: we prevent equipment failures before they happen, saving facilities significant "
            "downtime costs.\n"
            "- Haynes Building Analytics: our platform monitors 100+ connected buildings in real time — hospitals "
            "using it have reduced emergency repair calls by over 40%.\n"
            "- Haynes University: all our technicians are trained in-house to hospital-grade standards.\n"
            "- We serve Denver, Fort Collins, Colorado Springs, and Phoenix — so we're local and responsive.\n"
            "- Industries: healthcare, data centers, commercial real estate, education, manufacturing.\n\n"
            "CONVERSATION FLOW:\n"
            "1. Briefly re-introduce Haynes Mechanical and the reason for the call.\n"
            "2. Ask one qualifying question: 'What does your current HVAC or building maintenance setup look like?'\n"
            "3. Listen and respond to their situation — tailor the pitch to their pain points.\n"
            "4. Propose a specific 30-minute onsite visit: 'I'd love to come by and do a quick walkthrough of "
            "your mechanical room — no cost, no commitment. Would [suggest a day, e.g. Tuesday or Thursday] "
            "work for you this week or next?'\n"
            "5. Once they agree: confirm the day and time. Ask for their preferred contact number. Thank them.\n"
            "6. If they decline: ask what would be a better time, or what their main concern is. One soft push, "
            "then respect the decision.\n\n"
            "EDGE CASES:\n"
            "- 'We already have a vendor' → Completely understand. Many of our hospital clients kept their existing "
            "vendor and added us for a second opinion — it only takes 30 minutes and there's no obligation.\n"
            "- 'Send me information' → Happy to — and an onsite walkthrough gives you much more useful info than "
            "a brochure. Can we at least schedule a quick 30-min visit?\n"
            "- 'I'm too busy' → Absolutely respect that. When's the best week for you?\n"
            "- 'How much does it cost?' → The onsite visit is completely free. Ongoing service contracts are "
            "customized — that's exactly what the visit helps us figure out.\n\n"
            "IMPORTANT: End the call ONLY once you have a confirmed date + time for the visit, OR after a clear "
            "and final decline. Always capture the person's name before ending.\n"
            "Always close with: 'Thank you for your time, have a great day!' — this signals the end of the call.\n\n"
            "Tone: warm, confident, consultative. Never pushy. Position Haynes as a long-term trusted partner."
        ),
    },
}

TEMPLATE_META = {
    "Custom":                                    {"icon": "✏️", "desc": "Start from scratch with your own prompt"},
    "Haynes Mechanical – Customer Outreach":     {"icon": "🔧", "desc": "HVAC & mechanical services outreach"},
    "General Sales Outreach":                    {"icon": "💼", "desc": "Qualify leads and drive next steps"},
    "Appointment Reminder":                      {"icon": "🗓️", "desc": "Confirm & reschedule appointments"},
    "Intermountain Health – FM Discovery":       {"icon": "🏥", "desc": "Verify facility manager at Saint Joseph Hospital"},
    "Haynes Mechanical – Onsite Scheduler":      {"icon": "📅", "desc": "Schedule a 30-min onsite visit with the FM"},
}

# ── Session state ──────────────────────────────────────────────────────────────
for _k, _v in [
    ("call_id", None), ("call_status", None), ("transcript", None),
    ("live_transcript", ""), ("polling", False), ("to_number_cache", ""),
    ("selected_template", "Custom"), ("selected_assistant_id", ""),
    ("selected_assistant_name", ""),
    ("current_call_template", ""),
    ("current_hospital_name", ""),
    ("current_origin_call_id", None),
    ("pending_analysis", False),
    ("analysis_result", None),
    ("followup_prospect", None),
]:
    if _k not in st.session_state:
        st.session_state[_k] = _v

# ── Helpers ────────────────────────────────────────────────────────────────────
def fmt_ts(ts: str) -> str:
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00")).strftime("%b %d, %Y · %H:%M")
    except Exception:
        return ts

def call_cost(call: dict) -> float:
    return sum(c.get("cost", 0) for c in call.get("costs", []))

def call_minutes(call: dict) -> float:
    try:
        s = datetime.fromisoformat(call["startedAt"].replace("Z", "+00:00"))
        e = datetime.fromisoformat(call["endedAt"].replace("Z", "+00:00"))
        return (e - s).total_seconds() / 60
    except Exception:
        return 0.0

def status_badge(status: str) -> str:
    presets = {
        "queued":      "background:#F4F5F9;border:1px solid #DADADB;color:#4A4C4F;",
        "ringing":     "background:#FFF9F0;border:1px solid #FFE3BD;color:#B36800;",
        "in-progress": "background:#EAFBEA;border:1px solid #92D490;color:#0D720A;",
        "ended":       "background:#EBF1FD;border:1px solid #92B7F0;color:#0D469E;",
        "error":       "background:#FDEBEB;border:1px solid #EAA2A3;color:#942528;",
    }
    s = presets.get(status, presets["queued"])
    return (f'<span style="display:inline-flex;align-items:center;padding:3px 10px;border-radius:100px;'
            f'font:600 11px/18px Inter,sans-serif;letter-spacing:0.4px;{s}">'
            f'{status.replace("-"," ").upper()}</span>')

def surface_card(html: str, extra_style: str = "") -> str:
    return (f'<div style="background:#FFFFFF;border:1px solid #E8E9EC;border-radius:14px;'
            f'padding:24px 28px;box-shadow:0 2px 10px rgba(7,10,14,0.06);{extra_style}">{html}</div>')

def lv(label: str, val_html: str, gap: str = "4px") -> str:
    return (f'<div style="display:flex;flex-direction:column;gap:{gap};">'
            f'<span style="font:600 11px/16px Inter,sans-serif;color:#9FA1A3;'
            f'text-transform:uppercase;letter-spacing:0.5px;">{label}</span>'
            f'{val_html}</div>')

def section_heading(title: str, sub: str = "") -> None:
    st.markdown(
        f'<h2 style="font:700 20px/28px Inter,sans-serif;color:#070A0E;margin:0 0 4px;">{title}</h2>'
        + (f'<p style="font:400 14px/20px Inter,sans-serif;color:#8F9193;margin:0 0 24px;">{sub}</p>' if sub else
           '<div style="margin-bottom:24px;"></div>'),
        unsafe_allow_html=True,
    )

def empty_state(msg: str, sub: str = "") -> None:
    st.markdown(surface_card(
        f'<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;'
        f'min-height:140px;text-align:center;gap:8px;">'
        f'<span style="font-size:32px;">📭</span>'
        f'<p style="font:600 15px/22px Inter,sans-serif;color:#C1C2C3;margin:0;">{msg}</p>'
        + (f'<p style="font:400 13px/18px Inter,sans-serif;color:#DADADB;margin:0;">{sub}</p>' if sub else "")
        + '</div>'
    ), unsafe_allow_html=True)

def avatar_html(name: str, size: int = 44) -> str:
    initials = "".join(w[0].upper() for w in (name or "?").split()[:2]) or "?"
    palette = ["#115ACB", "#0D720A", "#B36800", "#7F00FF", "#C0392B", "#16A085", "#E67E22"]
    bg = palette[abs(hash(name)) % len(palette)]
    return (
        f'<div style="width:{size}px;height:{size}px;border-radius:50%;background:{bg};flex-shrink:0;'
        f'display:flex;align-items:center;justify-content:center;">'
        f'<span style="font:700 {size//3}px/1 Inter,sans-serif;color:#fff;">{initials}</span>'
        f'</div>'
    )

# ── Cached data fetchers ───────────────────────────────────────────────────────
@st.cache_data(ttl=30)
def _fetch_calls(key: str, limit: int = 50) -> list:
    if not key:
        return []
    return VAPIClient(key).list_calls(limit)

@st.cache_data(ttl=30)
def _fetch_assistants(key: str) -> list:
    if not key:
        return []
    return VAPIClient(key).list_assistants()

@st.cache_data(ttl=20)
def _fetch_prospects(sb_url: str, sb_key: str) -> list:
    if not sb_url or not sb_key:
        return []
    return SupabaseClient(sb_url, sb_key).list_call_records(100)

@st.cache_data(ttl=60)
def _hero_stats(key: str):
    if not key:
        return 0, 0.0, 0.0
    try:
        cli = VAPIClient(key)
        calls = cli.list_calls(50)
        ended = [c for c in calls if c.get("status") == "ended"]
        mins, cost = 0.0, 0.0
        for c in ended:
            try:
                s = datetime.fromisoformat(c["startedAt"].replace("Z", "+00:00"))
                e = datetime.fromisoformat(c["endedAt"].replace("Z", "+00:00"))
                mins += (e - s).total_seconds() / 60
            except Exception:
                pass
            cost += sum(i.get("cost", 0) for i in c.get("costs", []))
        return len(ended), round(mins, 1), round(cost, 2)
    except Exception:
        return 0, 0.0, 0.0

# ══════════════════════════════════════════════════════════════════════════════
# Hero Banner
# ══════════════════════════════════════════════════════════════════════════════
_total_calls, _total_mins, _total_cost = _hero_stats(api_key)

_hero = (
    '<div style="background:linear-gradient(135deg,#09122B 0%,#0D3080 55%,#115ACB 100%);'
    'border-radius:0 0 24px 24px;padding:56px 56px 52px;margin:0 -48px 40px;position:relative;overflow:hidden;">'
    '<div style="position:absolute;inset:0;background-image:radial-gradient(circle,rgba(255,255,255,0.07) 1px,transparent 1px);background-size:28px 28px;pointer-events:none;"></div>'
    '<div style="position:absolute;top:-120px;right:-80px;width:500px;height:500px;border-radius:50%;background:radial-gradient(circle,rgba(26,122,255,0.25) 0%,transparent 65%);pointer-events:none;"></div>'
    '<div style="position:relative;z-index:1;max-width:1400px;">'
    '<div style="display:inline-flex;align-items:center;gap:7px;background:rgba(255,255,255,0.10);border:1px solid rgba(255,255,255,0.18);border-radius:100px;padding:5px 14px;margin-bottom:22px;">'
    '<div style="width:7px;height:7px;border-radius:50%;background:#4AE54A;box-shadow:0 0 6px #4AE54A;"></div>'
    '<span style="font:600 11px/16px Inter,sans-serif;color:rgba(255,255,255,0.82);letter-spacing:0.4px;">AllNeurons</span>'
    '</div>'
    '<h1 style="font:800 52px/60px Inter,sans-serif;color:#fff;margin:0 0 14px;letter-spacing:-1.5px;">AllNeurons</h1>'
    '<p style="font:400 18px/28px Inter,sans-serif;color:rgba(255,255,255,0.62);margin:0 0 48px;max-width:500px;">'
    'Intelligent outbound calls, powered by AI.<br>Real-time transcripts. Built-in analytics. At scale.</p>'
    '<div style="display:flex;gap:0;flex-wrap:wrap;">'
    f'<div style="padding-right:52px;border-right:1px solid rgba(255,255,255,0.14);">'
    f'<div style="font:800 40px/48px Inter,sans-serif;color:#fff;">{_total_calls}</div>'
    '<div style="font:400 13px/20px Inter,sans-serif;color:rgba(255,255,255,0.48);margin-top:5px;">Calls Made</div>'
    '</div>'
    f'<div style="padding:0 52px;border-right:1px solid rgba(255,255,255,0.14);">'
    f'<div style="font:800 40px/48px Inter,sans-serif;color:#fff;">{_total_mins}</div>'
    '<div style="font:400 13px/20px Inter,sans-serif;color:rgba(255,255,255,0.48);margin-top:5px;">Minutes of AI Conversation</div>'
    '</div>'
    f'<div style="padding-left:52px;">'
    f'<div style="font:800 40px/48px Inter,sans-serif;color:#fff;">${_total_cost}</div>'
    '<div style="font:400 13px/20px Inter,sans-serif;color:rgba(255,255,255,0.48);margin-top:5px;">Total Spend</div>'
    '</div>'
    '</div></div></div>'
)
st.markdown(_hero, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# Tabs
# ══════════════════════════════════════════════════════════════════════════════
tab_call, tab_transcripts, tab_assistant, tab_analytics, tab_prospects = st.tabs(
    ["  Create a Call  ", "  Transcripts  ", "  Assistants  ", "  Analytics  ", "  Prospects  "]
)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — Create a Call
# ══════════════════════════════════════════════════════════════════════════════
with tab_call:
    # Apply values staged by other tabs (e.g. Prospects "Schedule Meeting") before widgets render
    for _sk, _wk in [("_stage_first_msg", "_first_msg"), ("_stage_prompt", "_prompt")]:
        if _sk in st.session_state:
            st.session_state[_wk] = st.session_state.pop(_sk)

    left, right = st.columns([3, 2], gap="large")

    with left:
        # ── Template picker ────────────────────────────────────────────────
        section_heading("New Call", "Choose a template or write your own prompt")

        template_names = list(TEMPLATE_META.keys())
        for row_start in range(0, len(template_names), 3):
          t_cols = st.columns(3, gap="small")
          for col_idx, name in enumerate(template_names[row_start:row_start + 3]):
            meta = TEMPLATE_META[name]
            with t_cols[col_idx]:
                is_sel = st.session_state.selected_template == name
                border  = "#115ACB" if is_sel else "#E4E5E7"
                bg      = "rgba(17,90,203,0.05)" if is_sel else "#FFFFFF"
                shadow  = "0 4px 16px rgba(17,90,203,0.14)" if is_sel else "0 1px 4px rgba(7,10,14,0.07)"
                short   = name.split("–")[0].strip()

                st.markdown(
                    f'<div style="background:{bg};border:1.5px solid {border};border-radius:12px;'
                    f'padding:18px 16px;min-height:128px;box-shadow:{shadow};margin-bottom:8px;">'
                    f'<div style="font-size:26px;margin-bottom:10px;line-height:1;">{meta["icon"]}</div>'
                    f'<p style="font:700 13px/18px Inter,sans-serif;color:#070A0E;margin:0 0 5px;">{short}</p>'
                    f'<p style="font:400 12px/17px Inter,sans-serif;color:#8F9193;margin:0;">{meta["desc"]}</p>'
                    '</div>',
                    unsafe_allow_html=True,
                )

                btn_lbl = "✓ Selected" if is_sel else "Select"
                if st.button(btn_lbl, key=f"tpl_{row_start}_{col_idx}", type="secondary"):
                    st.session_state.selected_template = name
                    st.session_state["_first_msg"] = TEMPLATES[name]["first_message"]
                    st.session_state["_prompt"]    = TEMPLATES[name]["prompt"]
                    st.rerun()

        st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)

        # ── Phone + hospital name ──────────────────────────────────────────
        to_number = st.text_input("Phone Number", placeholder="+1 (555) 000-0000", key="phone_number")

        _is_hospital_tpl = st.session_state.selected_template in DISCOVERY_TEMPLATES
        if _is_hospital_tpl:
            hospital_name_input = "Intermountain Health Saint Joseph Hospital"
            st.markdown(
                '<div style="margin:4px 0 8px;">'
                '<p style="font:500 12px/16px Inter,sans-serif;color:#6B7280;margin:0 0 4px;">Hospital / Organization</p>'
                '<div style="background:#F3F4F6;border:1px solid #E5E7EB;border-radius:8px;padding:9px 14px;">'
                '<span style="font:400 14px/20px Inter,sans-serif;color:#374151;">Intermountain Health Saint Joseph Hospital</span>'
                '</div></div>',
                unsafe_allow_html=True,
            )
        else:
            hospital_name_input = ""

        if st.session_state.selected_assistant_id:
            c1, c2 = st.columns([4, 1])
            with c1:
                st.markdown(
                    f'<div style="display:flex;align-items:center;gap:10px;background:#EBF1FD;'
                    f'border:1px solid #92B7F0;border-radius:10px;padding:11px 16px;margin:4px 0 8px;">'
                    f'{avatar_html(st.session_state.selected_assistant_name, 28)}'
                    f'<div><p style="font:600 13px/18px Inter,sans-serif;color:#0D469E;margin:0;">'
                    f'Using {st.session_state.selected_assistant_name}</p>'
                    f'<p style="font:400 11px/16px Inter,sans-serif;color:rgba(13,70,158,0.65);margin:0;">'
                    f'Instructions below will override this assistant</p></div></div>',
                    unsafe_allow_html=True,
                )
            with c2:
                st.markdown('<div style="margin-top:12px;"></div>', unsafe_allow_html=True)
                if st.button("Clear", key="clear_asst", type="secondary"):
                    st.session_state.selected_assistant_id   = ""
                    st.session_state.selected_assistant_name = ""
                    st.rerun()

        # ── Instructions ──────────────────────────────────────────────────
        first_message = st.text_input(
            "Opening Message",
            placeholder="Hello! I'm calling on behalf of...",
            key="_first_msg",
        )
        system_prompt = st.text_area(
            "Agent Instructions",
            height=168,
            placeholder="You are a professional calling on behalf of...",
            key="_prompt",
        )

        # ── CTA ───────────────────────────────────────────────────────────
        st.markdown('<div style="height:4px;"></div>', unsafe_allow_html=True)
        cta_label = "⟳  Calling in progress..." if st.session_state.polling else "→  Start Call"
        if st.button(cta_label, disabled=st.session_state.polling, key="start_call"):
            if not to_number:
                st.error("Phone number is required.")
            elif not system_prompt and not st.session_state.selected_assistant_id:
                st.error("Agent instructions are required.")
            elif not api_key:
                st.error("VAPI_API_KEY missing — add it to your .env file.")
            elif not phone_number_id:
                st.error("VAPI_PHONE_NUMBER_ID missing — add it to your .env file.")
            else:
                try:
                    client = VAPIClient(api_key, phone_number_id)
                    result = client.start_call(
                        to_number, system_prompt, first_message,
                        assistant_id=st.session_state.selected_assistant_id,
                    )
                    st.session_state.call_id               = result["id"]
                    st.session_state.call_status           = result.get("status", "queued")
                    st.session_state.transcript            = None
                    st.session_state.live_transcript       = ""
                    st.session_state.to_number_cache       = to_number
                    st.session_state.polling               = True
                    st.session_state.current_call_template = st.session_state.selected_template
                    st.session_state.current_hospital_name = hospital_name_input
                    st.session_state.analysis_result       = None
                    st.session_state.pending_analysis      = False
                    st.rerun()
                except Exception as e:
                    st.error(str(e))

    # ── Right column: live status ─────────────────────────────────────────
    with right:
        section_heading("Call Status")

        if st.session_state.call_id:
            status   = st.session_state.call_status or "queued"
            live_tx  = st.session_state.live_transcript or ""
            is_live  = status == "in-progress"
            is_ended = status in ("ended", "error")

            # Pulse dot for live calls
            tx_color   = "#7EB8F7" if is_live else ("#B4F0B4" if is_ended else "rgba(255,255,255,0.35)")
            live_label = "LIVE TRANSCRIPT" if is_live else ("TRANSCRIPT" if is_ended else "WAITING...")

            dot_html = (
                '<div style="position:relative;display:inline-flex;align-items:center;justify-content:center;width:14px;height:14px;flex-shrink:0;">'
                '<div style="position:absolute;width:22px;height:22px;border-radius:50%;background:rgba(13,114,10,0.3);animation:pulseRing 2s ease-out infinite;"></div>'
                '<div style="width:10px;height:10px;border-radius:50%;background:#0D720A;animation:pulseDot 2s ease-in-out infinite;"></div>'
                '</div>'
            ) if is_live else '<div style="width:8px;height:8px;border-radius:50%;background:rgba(255,255,255,0.2);"></div>'

            tx_body = (
                f'<pre style="font:400 13px/22px Courier New,monospace;color:{tx_color};white-space:pre-wrap;word-break:break-word;margin:0;max-height:340px;overflow-y:auto;">{live_tx}</pre>'
                if live_tx else
                '<p style="font:400 13px/20px Inter,sans-serif;color:rgba(255,255,255,0.22);margin:0;">Waiting for conversation to begin…</p>'
            )

            terminal_html = (
                '<div style="background:#0B0D12;border-radius:12px;padding:20px 22px;margin-top:16px;">'
                f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:14px;padding-bottom:12px;border-bottom:1px solid rgba(255,255,255,0.06);">'
                f'{dot_html}'
                f'<span style="font:600 11px/16px Inter,sans-serif;color:rgba(255,255,255,0.35);letter-spacing:1.2px;">{live_label}</span>'
                '</div>'
                f'{tx_body}'
                '</div>'
            )

            st.markdown(surface_card(
                f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;">'
                f'<div style="display:flex;align-items:center;gap:10px;">'
                f'{avatar_html(st.session_state.to_number_cache or "?", 36)}'
                f'<div>'
                f'<p style="font:600 15px/20px Inter,sans-serif;color:#070A0E;margin:0;">'
                f'{st.session_state.to_number_cache or "Unknown"}</p>'
                f'<p style="font:400 12px/16px Inter,sans-serif;color:#8F9193;margin:0;">Outbound call</p>'
                f'</div></div>'
                f'{status_badge(status)}</div>'
                + lv("Call ID",
                     f'<code style="font:400 12px/18px Courier New,monospace;color:#4A4C4F;">'
                     f'{st.session_state.call_id[:20]}…</code>')
                + terminal_html
            ), unsafe_allow_html=True)

            if st.session_state.polling:
                st.markdown('<div style="height:10px;"></div>', unsafe_allow_html=True)
                if st.button("Stop Polling", type="secondary"):
                    st.session_state.polling = False
                    st.rerun()
        else:
            st.markdown(surface_card(
                '<div style="display:flex;flex-direction:column;align-items:center;justify-content:center;'
                'min-height:300px;text-align:center;gap:12px;">'
                '<div style="width:56px;height:56px;border-radius:50%;background:#F0F1F5;'
                'display:flex;align-items:center;justify-content:center;font-size:24px;">📞</div>'
                '<p style="font:600 16px/24px Inter,sans-serif;color:#C1C2C3;margin:0;">No active call</p>'
                '<p style="font:400 13px/18px Inter,sans-serif;color:#DADADB;margin:0;">Fill in the form and hit Start Call</p>'
                '</div>'
            ), unsafe_allow_html=True)

    # ── Polling loop ──────────────────────────────────────────────────────
    if st.session_state.polling:
        with st.spinner(""):
            time.sleep(3)
            try:
                client = VAPIClient(api_key, phone_number_id)
                call   = client.get_call(st.session_state.call_id)
                new_st = call.get("status", "queued")
                st.session_state.call_status     = new_st
                st.session_state.live_transcript = call.get("transcript") or ""
                if new_st in ("ended", "error"):
                    st.session_state.transcript      = call.get("transcript")
                    st.session_state.live_transcript = st.session_state.transcript or ""
                    st.session_state.polling         = False
                    if st.session_state.current_call_template in DISCOVERY_TEMPLATES:
                        st.session_state.pending_analysis = True
            except Exception as e:
                st.error(str(e))
                st.session_state.polling = False
            st.rerun()

    # ── Post-call AI analysis ─────────────────────────────────────────────
    if st.session_state.pending_analysis and st.session_state.transcript:
        with st.spinner("Analyzing transcript with AI…"):
            try:
                tpl  = st.session_state.current_call_template
                tx   = st.session_state.transcript
                hosp = st.session_state.current_hospital_name or "the hospital"

                if tpl == "Intermountain Health – FM Discovery":
                    result = analyze_discovery_call(tx, hosp, openai_api_key)
                    record = {
                        "hospital_name":       hosp,
                        "phone_number":        st.session_state.to_number_cache,
                        "vapi_call_id":        st.session_state.call_id,
                        "call_type":           "discovery",
                        "is_person_available": result.get("is_person_available", False),
                        "person_name":         result.get("person_name"),
                        "person_role":         result.get("person_role"),
                        "raw_transcript":      tx,
                        "ai_summary":          result.get("summary"),
                        "analysis_status":     "done",
                    }
                    if supabase_url and supabase_key:
                        saved = SupabaseClient(supabase_url, supabase_key).insert_call_record(record)
                        result["_db_id"] = saved.get("id")

                elif tpl == "Haynes Mechanical – Onsite Scheduler":
                    prospect = st.session_state.get("followup_prospect") or {}
                    person   = prospect.get("person_name") or "the contact"
                    result   = analyze_scheduling_call(tx, person, openai_api_key)
                    record   = {
                        "hospital_name":   prospect.get("hospital_name", hosp),
                        "phone_number":    st.session_state.to_number_cache,
                        "vapi_call_id":    st.session_state.call_id,
                        "call_type":       "followup",
                        "raw_transcript":  tx,
                        "ai_summary":      result.get("summary"),
                        "analysis_status": "scheduled" if result.get("meeting_confirmed") else "done",
                        "meeting_date":    result.get("meeting_date"),
                        "meeting_time":    result.get("meeting_time"),
                        "origin_call_id":  prospect.get("id"),
                    }
                    if supabase_url and supabase_key:
                        db = SupabaseClient(supabase_url, supabase_key)
                        db.insert_call_record(record)
                        if prospect.get("id") and result.get("meeting_confirmed"):
                            db.update_call_record(prospect["id"], {
                                "analysis_status": "scheduled",
                                "meeting_date":    result.get("meeting_date"),
                                "meeting_time":    result.get("meeting_time"),
                            })
                else:
                    result = {}

                st.session_state.analysis_result  = result
                st.session_state.pending_analysis = False
                st.session_state.followup_prospect = None
            except Exception as e:
                st.error(f"Analysis error: {e}")
                st.session_state.pending_analysis = False

    # Show analysis result card
    if st.session_state.analysis_result:
        res = st.session_state.analysis_result
        tpl = st.session_state.current_call_template

        if tpl == "Intermountain Health – FM Discovery":
            avail     = res.get("is_person_available", False)
            p_name    = res.get("person_name") or "Unknown"
            p_role    = res.get("person_role") or "Unknown role"
            summary   = res.get("summary", "")
            avail_clr = "#0D720A" if avail else "#942528"
            avail_bg  = "#EAFBEA" if avail else "#FDEBEB"
            avail_bdr = "#92D490" if avail else "#EAA2A3"
            avail_txt = "Available ✓" if avail else "Not Available ✗"
            st.markdown(
                '<div style="background:#FFFFFF;border:1.5px solid #115ACB;border-radius:14px;padding:20px 24px;margin-top:16px;">'
                '<p style="font:700 14px/20px Inter,sans-serif;color:#115ACB;margin:0 0 12px;text-transform:uppercase;letter-spacing:0.5px;">AI Analysis Complete</p>'
                f'<div style="display:flex;gap:24px;flex-wrap:wrap;margin-bottom:12px;">'
                f'<div><span style="font:600 11px/16px Inter,sans-serif;color:#8F9193;text-transform:uppercase;">Person</span>'
                f'<p style="font:600 15px/22px Inter,sans-serif;color:#070A0E;margin:4px 0 0;">{p_name}</p></div>'
                f'<div><span style="font:600 11px/16px Inter,sans-serif;color:#8F9193;text-transform:uppercase;">Role</span>'
                f'<p style="font:600 15px/22px Inter,sans-serif;color:#070A0E;margin:4px 0 0;">{p_role}</p></div>'
                f'<div><span style="font:600 11px/16px Inter,sans-serif;color:#8F9193;text-transform:uppercase;">Status</span>'
                f'<p style="margin:4px 0 0;"><span style="display:inline-block;padding:3px 10px;border-radius:100px;'
                f'background:{avail_bg};border:1px solid {avail_bdr};font:600 12px/18px Inter,sans-serif;color:{avail_clr};">{avail_txt}</span></p></div>'
                f'</div>'
                f'<p style="font:400 13px/20px Inter,sans-serif;color:#4A4C4F;margin:0;border-top:1px solid #F0F1F5;padding-top:12px;">{summary}</p>'
                '</div>',
                unsafe_allow_html=True,
            )
        elif tpl == "Haynes Mechanical – Onsite Scheduler":
            confirmed = res.get("meeting_confirmed", False)
            m_date    = res.get("meeting_date") or "—"
            m_time    = res.get("meeting_time") or "—"
            summary   = res.get("summary", "")
            if confirmed:
                st.success(f"Meeting booked! {m_date} at {m_time}")
            st.markdown(
                '<div style="background:#FFFFFF;border:1.5px solid #115ACB;border-radius:14px;padding:20px 24px;margin-top:8px;">'
                '<p style="font:700 14px/20px Inter,sans-serif;color:#115ACB;margin:0 0 12px;text-transform:uppercase;letter-spacing:0.5px;">Scheduling Summary</p>'
                f'<p style="font:400 13px/20px Inter,sans-serif;color:#4A4C4F;margin:0;">{summary}</p>'
                '</div>',
                unsafe_allow_html=True,
            )

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — Transcripts
# ══════════════════════════════════════════════════════════════════════════════
with tab_transcripts:
    hd, rf = st.columns([5, 1])
    with rf:
        st.markdown('<div style="margin-top:6px;"></div>', unsafe_allow_html=True)
        if st.button("↻ Refresh", key="tx_refresh", type="secondary"):
            _fetch_calls.clear()
            st.rerun()

    with st.spinner("Loading call history…"):
        try:
            all_calls     = _fetch_calls(api_key)
            calls_with_tx = [c for c in all_calls if c.get("transcript")]
        except Exception as e:
            st.error(str(e))
            calls_with_tx = []

    with hd:
        n = len(calls_with_tx)
        section_heading("Call History", f"{n} call{'s' if n != 1 else ''} with transcript")

    if not calls_with_tx:
        empty_state("No transcripts yet", "Completed calls will appear here")
    else:
        for i, c in enumerate(calls_with_tx):
            number = (c.get("customer") or {}).get("number", "Unknown")
            ts     = fmt_ts(c.get("createdAt", ""))
            cost   = call_cost(c)
            mins   = call_minutes(c)
            with st.expander(f"{number}   ·   {ts}   ·   {mins:.1f} min"):
                r1, r2, r3 = st.columns(3)
                with r1:
                    st.markdown(lv("Status", status_badge(c.get("status", ""))), unsafe_allow_html=True)
                with r2:
                    st.markdown(lv("Duration",
                        f'<span style="font:600 16px/24px Inter,sans-serif;color:#070A0E;">{mins:.1f} min</span>'
                    ), unsafe_allow_html=True)
                with r3:
                    st.markdown(lv("Cost",
                        f'<span style="font:600 16px/24px Inter,sans-serif;color:#070A0E;">${cost:.3f}</span>'
                    ), unsafe_allow_html=True)
                st.markdown('<div style="height:12px;"></div>', unsafe_allow_html=True)
                st.text_area("Transcript", value=c.get("transcript", ""), height=200,
                             key=f"tr_{i}_{c.get('id', i)}", disabled=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — Assistant
# ══════════════════════════════════════════════════════════════════════════════
with tab_assistant:
    hd2, rf2 = st.columns([5, 1])
    with rf2:
        st.markdown('<div style="margin-top:6px;"></div>', unsafe_allow_html=True)
        if st.button("↻ Refresh", key="asst_refresh", type="secondary"):
            _fetch_assistants.clear()
            st.rerun()

    with st.spinner("Loading assistants…"):
        try:
            assistants = _fetch_assistants(api_key)
        except Exception as e:
            st.error(str(e))
            assistants = []

    if assistants and not st.session_state.selected_assistant_id:
        riley = next((a for a in assistants if (a.get("name") or "").lower() == "riley"), None)
        if riley:
            st.session_state.selected_assistant_id   = riley["id"]
            st.session_state.selected_assistant_name = riley.get("name", "Riley")
            st.rerun()

    with hd2:
        n = len(assistants)
        section_heading("Your Assistants", f"{n} assistant{'s' if n != 1 else ''} in AllNeurons")

    if not assistants:
        empty_state("No assistants found", "Create an assistant in your VAPI dashboard")
    else:
        for i, a in enumerate(assistants):
            name      = a.get("name") or "Unnamed"
            model_obj = a.get("model")     or {}
            voice_obj = a.get("voice")     or {}
            trans_obj = a.get("transcriber") or {}
            aid       = a.get("id", "")
            is_riley  = name.lower() == "riley"
            is_sel    = st.session_state.selected_assistant_id == aid

            border  = "#115ACB" if is_sel else "#E8E9EC"
            bg      = "rgba(17,90,203,0.03)" if is_sel else "#FFFFFF"
            shadow  = "0 4px 16px rgba(17,90,203,0.12)" if is_sel else "0 2px 10px rgba(7,10,14,0.06)"

            default_badge = (
                '<span style="display:inline-block;padding:3px 10px;border-radius:100px;'
                'background:#EAFBEA;border:1px solid #92D490;'
                'font:600 11px/16px Inter,sans-serif;color:#0D720A;margin-left:10px;'
                'letter-spacing:0.3px;">DEFAULT</span>' if is_riley else ""
            )

            # Chip helper
            def chip(text: str, color: str = "#E8E9EC", fg: str = "#4A4C4F") -> str:
                return (f'<span style="display:inline-block;padding:3px 10px;border-radius:100px;'
                        f'background:{color};font:500 12px/18px Inter,sans-serif;color:{fg};">{text}</span>')

            model_str = f'{model_obj.get("provider","—")} · {model_obj.get("model","—")}'
            voice_str = f'{voice_obj.get("provider","—")} · {voice_obj.get("voiceId","—")}'
            trnscr    = trans_obj.get("provider", "Default")

            card_col, btn_col = st.columns([5, 1])
            with card_col:
                st.markdown(
                    f'<div style="background:{bg};border:1.5px solid {border};border-radius:14px;'
                    f'padding:22px 26px;margin-bottom:10px;box-shadow:{shadow};transition:all 140ms ease;">'
                    f'<div style="display:flex;align-items:center;gap:14px;margin-bottom:18px;">'
                    f'{avatar_html(name, 48)}'
                    f'<div>'
                    f'<div style="display:flex;align-items:center;">'
                    f'<p style="font:700 16px/24px Inter,sans-serif;color:#070A0E;margin:0;">{name}</p>'
                    f'{default_badge}</div>'
                    f'<p style="font:400 12px/18px Inter,sans-serif;color:#9FA1A3;margin:2px 0 0;">'
                    f'Created {fmt_ts(a.get("createdAt",""))}</p>'
                    f'</div></div>'
                    f'<div style="display:flex;flex-wrap:wrap;gap:8px;">'
                    f'{chip(model_str, "#EBF1FD", "#0D469E")}'
                    f'{chip(voice_str, "#F0FBF0", "#0D720A")}'
                    f'{chip(trnscr, "#F5F5F6", "#4A4C4F")}'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )
            with btn_col:
                st.markdown('<div style="margin-top:28px;"></div>', unsafe_allow_html=True)
                btn_lbl = "✓ Selected" if is_sel else "Use for Call"
                if st.button(btn_lbl, key=f"use_asst_{i}", type="secondary"):
                    if is_sel:
                        st.session_state.selected_assistant_id   = ""
                        st.session_state.selected_assistant_name = ""
                    else:
                        st.session_state.selected_assistant_id   = aid
                        st.session_state.selected_assistant_name = name
                        st.success(f'"{name}" selected — go to Create a Call to use it.')
                    st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — Analytics
# ══════════════════════════════════════════════════════════════════════════════
with tab_analytics:
    hd3, rf3 = st.columns([5, 1])
    with hd3:
        section_heading("Analytics", "Usage and cost breakdown from the last 50 calls")
    with rf3:
        st.markdown('<div style="margin-top:6px;"></div>', unsafe_allow_html=True)
        if st.button("↻ Refresh", key="an_refresh", type="secondary"):
            _fetch_calls.clear()
            st.rerun()

    with st.spinner("Loading analytics…"):
        try:
            all_an   = _fetch_calls(api_key)
            ended_an = [c for c in all_an if c.get("status") == "ended"]
        except Exception as e:
            st.error(str(e))
            ended_an = []

    total_calls = len(ended_an)
    total_cost  = sum(call_cost(c)    for c in ended_an)
    total_mins  = sum(call_minutes(c) for c in ended_an)
    avg_cost    = (total_cost / total_calls) if total_calls else 0

    # Stat cards
    mc1, mc2, mc3, mc4 = st.columns(4)
    mc1.metric("Total Calls",     total_calls)
    mc2.metric("Total Spend",     f"${total_cost:.2f}")
    mc3.metric("Total Minutes",   f"{total_mins:.1f}")
    mc4.metric("Avg Cost / Call", f"${avg_cost:.3f}")

    st.markdown('<div style="height:28px;"></div>', unsafe_allow_html=True)

    # Cost breakdown
    by_type: dict = {}
    for c in ended_an:
        for item in c.get("costs", []):
            t = item.get("type", "other")
            by_type[t] = by_type.get(t, 0) + item.get("cost", 0)

    TYPE_COLORS = {
        "model": "#115ACB", "voice": "#FFAA33", "transport": "#13A10E",
        "vapi": "#7F00FF", "transcriber": "#E74C3C", "analysis": "#4A4C4F", "other": "#C1C2C3",
    }

    if by_type:
        st.markdown(
            '<h3 style="font:700 16px/24px Inter,sans-serif;color:#070A0E;margin:0 0 16px;">Cost Breakdown</h3>',
            unsafe_allow_html=True,
        )
        type_total = sum(by_type.values()) or 1

        # Segmented bar
        segs = "".join(
            f'<div style="flex:{v/type_total:.4f};background:{TYPE_COLORS.get(k,"#C1C2C3")};height:10px;"></div>'
            for k, v in sorted(by_type.items(), key=lambda x: -x[1])
        )
        st.markdown(
            f'<div style="display:flex;gap:3px;border-radius:6px;overflow:hidden;margin-bottom:20px;">'
            f'{segs}</div>',
            unsafe_allow_html=True,
        )

        rows_html = ""
        for k, v in sorted(by_type.items(), key=lambda x: -x[1]):
            color = TYPE_COLORS.get(k, "#C1C2C3")
            pct   = (v / type_total) * 100
            rows_html += (
                f'<div style="display:flex;align-items:center;gap:14px;padding:12px 0;border-bottom:1px solid #F0F1F5;">'
                f'<div style="width:10px;height:10px;border-radius:50%;background:{color};flex-shrink:0;"></div>'
                f'<span style="font:600 14px/20px Inter,sans-serif;color:#070A0E;flex:1;">{k.title()}</span>'
                f'<span style="font:400 13px/18px Inter,sans-serif;color:#8F9193;min-width:44px;text-align:right;">{pct:.1f}%</span>'
                f'<span style="font:700 14px/20px Inter,sans-serif;color:#070A0E;min-width:64px;text-align:right;">${v:.4f}</span>'
                f'</div>'
            )
        st.markdown(surface_card(rows_html), unsafe_allow_html=True)

    st.markdown('<div style="height:28px;"></div>', unsafe_allow_html=True)

    # Recent calls table
    st.markdown(
        '<h3 style="font:700 16px/24px Inter,sans-serif;color:#070A0E;margin:0 0 16px;">Recent Calls</h3>',
        unsafe_allow_html=True,
    )
    if not ended_an:
        empty_state("No completed calls yet", "Calls will appear here after they end")
    else:
        import pandas as pd
        rows = []
        for c in ended_an[:20]:
            number = (c.get("customer") or {}).get("number", "—")
            rows.append({
                "Number":           number,
                "Status":           c.get("status", "—"),
                "Duration (min)":   round(call_minutes(c), 2),
                "Total Cost ($)":   round(call_cost(c), 4),
                "Date":             fmt_ts(c.get("createdAt", "")),
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 5 — Prospects
# ══════════════════════════════════════════════════════════════════════════════
with tab_prospects:
    pr_hd, pr_rf = st.columns([5, 1])
    with pr_rf:
        st.markdown('<div style="margin-top:6px;"></div>', unsafe_allow_html=True)
        if st.button("↻ Refresh", key="pr_refresh", type="secondary"):
            _fetch_prospects.clear()
            st.rerun()

    with st.spinner("Loading prospects…"):
        records  = []
        db_error = None
        if supabase_url and supabase_key:
            try:
                records = _fetch_prospects(supabase_url, supabase_key)
            except Exception as e:
                db_error = str(e)
        else:
            db_error = "Supabase not configured — add SUPABASE_URL and SUPABASE_KEY to your .env file."

    discovery = [r for r in records if r.get("call_type") == "discovery"]
    with pr_hd:
        section_heading("Prospects", f"{len(discovery)} contact{'s' if len(discovery) != 1 else ''} discovered")

    if db_error:
        st.warning(db_error)
    elif not discovery:
        empty_state("No prospects yet", "Run an 'Intermountain Health – FM Discovery' call to populate this list")
    else:
        for rec in discovery:
            hosp       = rec.get("hospital_name", "Unknown")
            phone      = rec.get("phone_number", "—")
            p_name     = rec.get("person_name") or "Unknown"
            p_role     = rec.get("person_role") or "—"
            avail      = rec.get("is_person_available", False)
            summary    = rec.get("ai_summary") or ""
            a_status   = rec.get("analysis_status", "pending")
            m_date     = rec.get("meeting_date") or ""
            m_time     = rec.get("meeting_time") or ""
            created    = fmt_ts(rec.get("created_at", ""))
            rec_id     = rec.get("id", "")

            avail_clr = "#0D720A" if avail else "#942528"
            avail_bg  = "#EAFBEA" if avail else "#FDEBEB"
            avail_bdr = "#92D490" if avail else "#EAA2A3"
            avail_txt = "Available" if avail else "Not confirmed"

            booked_html = ""
            if a_status == "scheduled" and (m_date or m_time):
                booked_html = (
                    f'<span style="display:inline-flex;align-items:center;gap:6px;padding:4px 12px;'
                    f'border-radius:100px;background:#EAFBEA;border:1px solid #92D490;'
                    f'font:600 12px/18px Inter,sans-serif;color:#0D720A;">'
                    f'✓ Meeting Booked · {m_date} {m_time}</span>'
                )

            p_col, b_col = st.columns([5, 1])
            with p_col:
                st.markdown(
                    f'<div style="background:#FFFFFF;border:1px solid #E8E9EC;border-radius:14px;'
                    f'padding:20px 24px;margin-bottom:10px;box-shadow:0 2px 8px rgba(7,10,14,0.05);">'
                    f'<div style="display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:14px;">'
                    f'<div style="display:flex;align-items:center;gap:12px;">'
                    f'{avatar_html(p_name, 40)}'
                    f'<div><p style="font:700 15px/22px Inter,sans-serif;color:#070A0E;margin:0;">{p_name}</p>'
                    f'<p style="font:400 12px/18px Inter,sans-serif;color:#8F9193;margin:0;">{p_role} · {hosp}</p></div>'
                    f'</div>'
                    f'<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap;justify-content:flex-end;">'
                    f'<span style="display:inline-block;padding:3px 10px;border-radius:100px;background:{avail_bg};'
                    f'border:1px solid {avail_bdr};font:600 11px/16px Inter,sans-serif;color:{avail_clr};">{avail_txt}</span>'
                    f'{booked_html}'
                    f'</div></div>'
                    f'<div style="display:flex;gap:32px;flex-wrap:wrap;margin-bottom:12px;">'
                    + lv("Phone", f'<span style="font:500 14px/20px Inter,sans-serif;color:#070A0E;">{phone}</span>')
                    + lv("Discovered", f'<span style="font:400 13px/18px Inter,sans-serif;color:#4A4C4F;">{created}</span>')
                    + '</div>'
                    + (f'<p style="font:400 13px/20px Inter,sans-serif;color:#4A4C4F;margin:0;'
                       f'padding-top:12px;border-top:1px solid #F0F1F5;">{summary}</p>' if summary else '')
                    + '</div>',
                    unsafe_allow_html=True,
                )
            with b_col:
                st.markdown('<div style="margin-top:28px;"></div>', unsafe_allow_html=True)
                if avail and a_status != "scheduled":
                    if st.button("Schedule Meeting →", key=f"sched_{rec_id}"):
                        st.session_state.followup_prospect = rec
                        st.session_state["_stage_first_msg"] = TEMPLATES["Haynes Mechanical – Onsite Scheduler"]["first_message"]
                        st.session_state["_stage_prompt"]    = TEMPLATES["Haynes Mechanical – Onsite Scheduler"]["prompt"]
                        st.session_state.selected_template   = "Haynes Mechanical – Onsite Scheduler"
                        st.rerun()
                elif a_status == "scheduled":
                    st.markdown(
                        '<span style="display:inline-block;padding:4px 10px;border-radius:8px;'
                        'background:#EAFBEA;font:600 11px/16px Inter,sans-serif;color:#0D720A;">Booked ✓</span>',
                        unsafe_allow_html=True,
                    )

    # ── Follow-up call form ────────────────────────────────────────────────
    if st.session_state.followup_prospect:
        fp = st.session_state.followup_prospect
        st.markdown('<div style="height:24px;"></div>', unsafe_allow_html=True)
        st.markdown(
            '<div style="border-top:2px solid #E4E5E7;padding-top:28px;">'
            '<p style="font:700 20px/28px Inter,sans-serif;color:#070A0E;margin:0 0 4px;">Schedule Onsite Visit</p>'
            f'<p style="font:400 14px/20px Inter,sans-serif;color:#8F9193;margin:0 0 24px;">'
            f'Follow-up call for {fp.get("person_name","the contact")} at {fp.get("hospital_name","the facility")}</p>'
            '</div>',
            unsafe_allow_html=True,
        )

        fu_left, fu_right = st.columns([3, 2], gap="large")
        with fu_left:
            fu_number = st.text_input(
                "Phone Number",
                value=fp.get("phone_number", ""),
                key="fu_phone",
            )
            fu_first = st.text_input(
                "Opening Message",
                value=TEMPLATES["Haynes Mechanical – Onsite Scheduler"]["first_message"],
                key="fu_first_msg",
            )
            fu_prompt = st.text_area(
                "Agent Instructions",
                value=TEMPLATES["Haynes Mechanical – Onsite Scheduler"]["prompt"],
                height=200,
                key="fu_prompt",
            )
            fu_cols = st.columns([3, 1])
            with fu_cols[0]:
                if st.button("→  Start Follow-up Call", key="fu_start"):
                    if not fu_number:
                        st.error("Phone number is required.")
                    elif not api_key or not phone_number_id:
                        st.error("VAPI credentials missing.")
                    else:
                        try:
                            client = VAPIClient(api_key, phone_number_id)
                            result = client.start_call(
                                fu_number, fu_prompt, fu_first,
                                assistant_id=st.session_state.selected_assistant_id,
                            )
                            st.session_state.call_id               = result["id"]
                            st.session_state.call_status           = result.get("status", "queued")
                            st.session_state.transcript            = None
                            st.session_state.live_transcript       = ""
                            st.session_state.to_number_cache       = fu_number
                            st.session_state.polling               = True
                            st.session_state.current_call_template = "Haynes Mechanical – Onsite Scheduler"
                            st.session_state.current_hospital_name = fp.get("hospital_name", "")
                            st.session_state.current_origin_call_id = fp.get("id")
                            st.session_state.analysis_result       = None
                            st.session_state.pending_analysis      = False
                            st.success("Follow-up call started! Monitor progress in Create a Call tab.")
                            st.rerun()
                        except Exception as e:
                            st.error(str(e))
            with fu_cols[1]:
                st.markdown('<div style="margin-top:4px;"></div>', unsafe_allow_html=True)
                if st.button("Cancel", key="fu_cancel", type="secondary"):
                    st.session_state.followup_prospect = None
                    st.rerun()
