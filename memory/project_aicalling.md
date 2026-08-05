---
name: project-aicalling
description: AI Calling Agent SaaS platform built with Streamlit + VAPI
metadata:
  type: project
---

A Streamlit SaaS app for AI-powered outbound phone calls via VAPI.

**Why:** User wanted a branded calling platform with transcript review and cost analytics.

**Stack:** Python, Streamlit, VAPI REST API, python-dotenv, pandas, Inter font (allNeurons design system)

**Files:**
- `app.py` — main Streamlit UI
- `vapi_client.py` — VAPI API wrapper
- `requirements.txt` — streamlit, requests, python-dotenv, pandas
- `.env` — VAPI_API_KEY, VAPI_PHONE_NUMBER_ID

**Navigation:** `st.tabs()` with 4 tabs: Create a Call / Transcripts / Assistant / Analytics (sidebar removed)

**Key decisions:**
- `assistantOverrides` used to inject per-call system prompt on top of saved VAPI assistant (Riley default)
- Transcripts and analytics fetched live from VAPI GET /call — no local cache
- Polling loop (3s interval) fetches full call object each cycle for live transcript
- Sidebar hidden via CSS `display:none`; nav replaced with tab bar (blue underline active state)
- allNeurons design system: #FAFAFA page bg, #115ACB brand blue, Inter font

**How to apply:** User is building toward a multi-tenant SaaS; keep design system consistent and fetch all data from VAPI rather than local storage.
