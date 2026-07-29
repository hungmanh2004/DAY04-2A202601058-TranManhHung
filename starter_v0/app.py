"""
AI Agent News Digest — Chat UI (ChatGPT-style)
Chạy: streamlit run app.py
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).parent
from env_loader import load_lab_env
load_lab_env(ROOT)

from chat import run_model_tool_loop, write_transcript, safe_slug
from providers import make_provider
from tools import load_tool_declarations, to_openai_tools
from versioning import build_artifact_version, artifact_version_dict

ARTIFACTS_DIR = ROOT / "artifacts"
TRANSCRIPTS_DIR = ROOT / "transcripts"

PROVIDER = "openai"
VERSION  = "v3"

# ── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI News Digest",
    page_icon="📰",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

*, html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

.stApp {
  background: #111827;
  background-image: radial-gradient(ellipse 80% 50% at 50% -5%,
    rgba(99,102,241,0.12) 0%, transparent 60%);
}

/* Hide chrome */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="collapsedControl"] { display: none; }
.block-container { padding-top: 0 !important; padding-bottom: 80px !important; }

/* ── Top bar ── */
.topbar {
  position: sticky; top: 0; z-index: 100;
  background: rgba(17,24,39,0.92);
  backdrop-filter: blur(16px);
  border-bottom: 1px solid rgba(255,255,255,0.07);
  padding: 14px 0; text-align: center;
  margin-bottom: 0;
}
.topbar-title {
  font-size: 1rem; font-weight: 600; color: #e2e8f0;
  display: flex; align-items: center; justify-content: center; gap: 8px;
}
.topbar-sub { font-size: 0.75rem; color: #4b5563; margin-top: 2px; }

/* ── Conversation wrapper ── */
.convo { max-width: 760px; margin: 0 auto; padding: 24px 0 120px; }

/* ── Welcome state ── */
.welcome {
  text-align: center; padding: 60px 20px 40px;
}
.welcome h2 {
  font-size: 2rem; font-weight: 700;
  background: linear-gradient(135deg, #e2e8f0, #a5b4fc);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  margin-bottom: 10px;
}
.welcome p { color: #6b7280; font-size: 0.95rem; line-height: 1.6; }

/* ── Topic chips ── */
.chip-grid {
  display: grid; grid-template-columns: repeat(2, 1fr);
  gap: 10px; max-width: 520px; margin: 28px auto 0;
}
.stButton > button {
  background: rgba(255,255,255,0.04) !important;
  border: 1px solid rgba(255,255,255,0.10) !important;
  border-radius: 12px !important;
  color: #9ca3af !important;
  font-size: 0.85rem !important;
  font-weight: 500 !important;
  padding: 12px 16px !important;
  text-align: left !important;
  transition: all 0.18s !important;
  width: 100% !important;
}
.stButton > button:hover {
  background: rgba(99,102,241,0.12) !important;
  border-color: rgba(99,102,241,0.4) !important;
  color: #c4b5fd !important;
}

/* ── User message ── */
.msg-user-wrap {
  display: flex; justify-content: flex-end;
  margin: 20px 0 6px;
}
.msg-user {
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  color: #fff; border-radius: 20px 20px 4px 20px;
  padding: 13px 18px; max-width: 78%;
  font-size: 0.92rem; line-height: 1.55;
  box-shadow: 0 4px 20px rgba(99,102,241,0.3);
}

/* ── Agent message ── */
.msg-agent-wrap {
  display: flex; align-items: flex-start; gap: 12px;
  margin: 6px 0 20px;
}
.agent-avatar {
  width: 34px; height: 34px; border-radius: 50%; flex-shrink: 0;
  background: linear-gradient(135deg, #6366f1, #8b5cf6);
  display: flex; align-items: center; justify-content: center;
  font-size: 0.9rem; box-shadow: 0 2px 8px rgba(99,102,241,0.35);
}
.msg-agent {
  background: rgba(255,255,255,0.05);
  border: 1px solid rgba(255,255,255,0.09);
  border-radius: 4px 20px 20px 20px;
  padding: 16px 20px; max-width: 85%;
  color: #d1d5db; font-size: 0.92rem; line-height: 1.7;
}
.msg-agent h1, .msg-agent h2, .msg-agent h3 {
  color: #f1f5f9 !important; margin-top: 14px !important;
}
.msg-agent a { color: #818cf8; }
.msg-agent strong { color: #e2e8f0; }
.msg-agent hr { border-color: rgba(255,255,255,0.08) !important; }
.msg-agent ul, .msg-agent ol { padding-left: 20px; }
.msg-agent li { margin-bottom: 6px; }

/* ── News card inside agent bubble ── */
.news-card {
  background: rgba(255,255,255,0.04);
  border: 1px solid rgba(255,255,255,0.09);
  border-left: 3px solid #6366f1;
  border-radius: 10px; padding: 14px 16px;
  margin: 10px 0; transition: background 0.15s;
}
.news-card:hover { background: rgba(255,255,255,0.07); }
.nc-source {
  font-size: 0.7rem; font-weight: 600; text-transform: uppercase;
  letter-spacing: 0.06em; color: #818cf8; margin-bottom: 5px;
}
.nc-title { font-size: 0.95rem; font-weight: 600; color: #e2e8f0; margin-bottom: 6px; }
.nc-title a { color: inherit; text-decoration: none; }
.nc-title a:hover { color: #a5b4fc; }
.nc-summary { font-size: 0.83rem; color: #9ca3af; line-height: 1.6; }
.nc-link { font-size: 0.78rem; color: #6366f1; margin-top: 8px; }
.nc-link a { color: inherit; }

/* ── Clarify box ── */
.clarify-wrap {
  display: flex; align-items: flex-start; gap: 12px;
  margin: 6px 0 20px;
}
.clarify-box {
  background: rgba(245,158,11,0.10);
  border: 1px solid rgba(245,158,11,0.28);
  border-radius: 4px 20px 20px 20px;
  padding: 14px 18px; color: #fcd34d;
  font-size: 0.9rem; line-height: 1.6; max-width: 85%;
}

/* ── Typing indicator ── */
.typing-dots {
  display: flex; gap: 5px; align-items: center; padding: 4px 0;
}
.typing-dots span {
  width: 7px; height: 7px; border-radius: 50%;
  background: #6366f1; animation: bounce 1.2s infinite;
}
.typing-dots span:nth-child(2) { animation-delay: 0.2s; }
.typing-dots span:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce {
  0%, 80%, 100% { transform: translateY(0); opacity: 0.4; }
  40% { transform: translateY(-6px); opacity: 1; }
}

/* ── Bottom input bar ── */
.input-bar-outer {
  position: fixed; bottom: 0; left: 0; right: 0; z-index: 200;
  background: rgba(17,24,39,0.96);
  backdrop-filter: blur(20px);
  border-top: 1px solid rgba(255,255,255,0.07);
  padding: 14px 16px 20px;
}
.input-inner { max-width: 760px; margin: 0 auto; }

/* Override input inside form */
div[data-testid="stForm"] .stTextInput > div > div > input {
  background: rgba(255,255,255,0.06) !important;
  border: 1.5px solid rgba(255,255,255,0.12) !important;
  border-radius: 14px !important;
  color: #e2e8f0 !important;
  font-size: 0.93rem !important;
  padding: 14px 18px !important;
  caret-color: #a5b4fc;
  transition: border-color 0.2s !important;
}
div[data-testid="stForm"] .stTextInput > div > div > input:focus {
  border-color: rgba(99,102,241,0.5) !important;
  box-shadow: 0 0 0 3px rgba(99,102,241,0.12) !important;
}

/* Submit button */
div[data-testid="stForm"] .stFormSubmitButton > button {
  background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
  border: none !important; border-radius: 12px !important;
  color: #fff !important; font-weight: 600 !important;
  font-size: 0.9rem !important; padding: 14px 22px !important;
  box-shadow: 0 4px 15px rgba(99,102,241,0.4) !important;
  transition: all 0.2s !important;
  height: 100% !important;
}
div[data-testid="stForm"] .stFormSubmitButton > button:hover {
  box-shadow: 0 6px 22px rgba(99,102,241,0.6) !important;
}

/* Download button */
[data-testid="stDownloadButton"] > button {
  background: rgba(255,255,255,0.06) !important;
  border: 1px solid rgba(255,255,255,0.12) !important;
  border-radius: 10px !important;
  color: #9ca3af !important; font-size: 0.8rem !important;
}
</style>
""", unsafe_allow_html=True)

# ── Session state ────────────────────────────────────────────────────────────
def _init():
    for k, v in {
        "messages": [],     # [{"role": "user"|"agent", "text": str, "items": list}]
        "running": False,
    }.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init()

QUICK_PROMPTS = [
    ("🤖 Tin AI hôm nay", "Tổng hợp tin tức AI và LLM nổi bật nhất hôm nay"),
    ("💻 Công nghệ tuần này", "Tin công nghệ nổi bật nhất trong tuần này"),
    ("🚀 Khởi nghiệp & đầu tư", "Tin tức startup và đầu tư công nghệ mới nhất"),
    ("🔬 Khoa học & nghiên cứu", "Tin tức khoa học và nghiên cứu nổi bật hôm nay"),
]

# ── Helpers ──────────────────────────────────────────────────────────────────
def extract_items(tool_events: list) -> list[dict]:
    items = []
    seen_urls: set[str] = set()
    for ev in tool_events:
        res = ev.get("result", {})
        if not isinstance(res, dict):
            continue
        for it in res.get("items", []):
            if isinstance(it, dict):
                url = it.get("url", "")
                if url and url in seen_urls:
                    continue
                if url:
                    seen_urls.add(url)
                if it.get("title") or url:
                    items.append(it)
    return items

def extract_digest(tool_events: list) -> str:
    for ev in reversed(tool_events):
        res = ev.get("result", {})
        if not isinstance(res, dict):
            continue
        for key in ("text", "markdown", "output", "digest", "summary"):
            val = res.get(key, "")
            if val and len(str(val)) > 80:
                return str(val)
    return ""

def render_news_card(it: dict):
    title   = it.get("title", "Bài viết")
    url     = it.get("url", "")
    source  = it.get("source", "")
    summary = it.get("summary", "")
    src_html = f'<div class="nc-source">{source}</div>' if source else ""
    title_html = f'<a href="{url}" target="_blank">{title}</a>' if url else title
    sum_html = f'<div class="nc-summary">{summary[:240]}{"…" if len(summary) > 240 else ""}</div>' if summary else ""
    link_html = f'<div class="nc-link"><a href="{url}" target="_blank">Đọc đầy đủ →</a></div>' if url else ""
    st.markdown(f"""
<div class="news-card">
  {src_html}
  <div class="nc-title">{title_html}</div>
  {sum_html}
  {link_html}
</div>""", unsafe_allow_html=True)

def render_agent_message(msg: dict):
    text  = msg.get("text", "")
    items = msg.get("items", [])
    st.markdown('<div class="msg-agent-wrap">', unsafe_allow_html=True)
    st.markdown('<div class="agent-avatar">📰</div>', unsafe_allow_html=True)
    st.markdown('<div class="msg-agent" style="flex:1">', unsafe_allow_html=True)
    if items:
        st.markdown(f'<div style="color:#a5b4fc;font-size:0.8rem;font-weight:600;margin-bottom:12px;">🔍 Tìm thấy {len(items)} bài viết</div>', unsafe_allow_html=True)
        for it in items:
            render_news_card(it)
    if text and text.strip():
        st.markdown(text)
    st.markdown('</div></div>', unsafe_allow_html=True)

def render_clarify_message(question: str):
    st.markdown(f"""
<div class="clarify-wrap">
  <div class="agent-avatar">📰</div>
  <div class="clarify-box">🤔 <strong>Cần thêm thông tin:</strong><br>{question}</div>
</div>""", unsafe_allow_html=True)

# ── Top bar ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="topbar">
  <div class="topbar-title">📰 AI News Digest</div>
  <div class="topbar-sub">Hỏi về bất kỳ chủ đề nào — AI sẽ tìm và tổng hợp tin tức cho bạn</div>
</div>
""", unsafe_allow_html=True)

# ── Conversation ──────────────────────────────────────────────────────────────
st.markdown('<div class="convo">', unsafe_allow_html=True)

if not st.session_state.messages:
    # Welcome + quick prompts
    st.markdown("""
<div class="welcome">
  <h2>Bạn muốn đọc tin gì?</h2>
  <p>Tôi sẽ tìm kiếm, đọc các nguồn và tổng hợp bản tin<br>cho bạn trong vài giây.</p>
</div>
""", unsafe_allow_html=True)
    cols = st.columns(2)
    for i, (label, prompt) in enumerate(QUICK_PROMPTS):
        with cols[i % 2]:
            if st.button(label, key=f"qp_{i}"):
                st.session_state["_pending"] = prompt
                st.rerun()
else:
    # Render full conversation
    for msg in st.session_state.messages:
        role = msg["role"]
        if role == "user":
            st.markdown(f'<div class="msg-user-wrap"><div class="msg-user">{msg["text"]}</div></div>', unsafe_allow_html=True)
        elif role == "agent":
            render_agent_message(msg)
        elif role == "clarify":
            render_clarify_message(msg["text"])

    # Quick prompts after conversation
    st.markdown('<div style="margin: 12px 0 8px; display:flex; gap:8px; flex-wrap:wrap;">', unsafe_allow_html=True)
    pc = st.columns(len(QUICK_PROMPTS))
    for i, (label, prompt) in enumerate(QUICK_PROMPTS):
        with pc[i]:
            if st.button(label, key=f"qp2_{i}"):
                st.session_state["_pending"] = prompt
                st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# ── Process pending prompt from chip ──────────────────────────────────────────
pending = st.session_state.pop("_pending", None)

# ── Fixed bottom input bar ────────────────────────────────────────────────────
st.markdown('<div class="input-bar-outer"><div class="input-inner">', unsafe_allow_html=True)
with st.form("msg_form", clear_on_submit=True):
    c1, c2 = st.columns([8, 1])
    with c1:
        user_input = st.text_input(
            "msg",
            value=pending or "",
            placeholder="Hỏi về bất kỳ chủ đề tin tức nào...",
            label_visibility="collapsed",
        )
    with c2:
        send = st.form_submit_button("➤", use_container_width=True)
st.markdown('</div></div>', unsafe_allow_html=True)

# ── Run agent on submit ────────────────────────────────────────────────────────
trigger = (send and user_input.strip()) or (pending and pending.strip())
final_query = user_input.strip() if (send and user_input.strip()) else (pending or "").strip()

if trigger and final_query:
    # Append user message
    st.session_state.messages.append({"role": "user", "text": final_query})

    with st.spinner(""):
        try:
            provider   = make_provider(PROVIDER)
            tools      = to_openai_tools(load_tool_declarations(ARTIFACTS_DIR / "tools.yaml"))
            sys_prompt = (ARTIFACTS_DIR / "system_prompt.md").read_text(encoding="utf-8")

            # Build context from conversation history (last 6 turns)
            ctx_msgs = [{"role": "system", "content": sys_prompt}]
            for m in st.session_state.messages[-12:]:
                if m["role"] == "user":
                    ctx_msgs.append({"role": "user", "content": m["text"]})
                elif m["role"] == "agent":
                    ctx_msgs.append({"role": "assistant", "content": m["text"] or "(agent used tools)"})

            result = run_model_tool_loop(
                provider=provider,
                messages=ctx_msgs,
                tools=tools,
                model=None,
                max_tool_rounds=5,
            )

            status     = result.get("status", "")
            agent_text = result.get("assistant_text", "")
            events     = result.get("tool_events", [])
            items      = extract_items(events)
            digest     = extract_digest(events)

            if status == "waiting_for_user":
                st.session_state.messages.append({"role": "clarify", "text": agent_text})
            else:
                # Prefer digest over raw agent_text if available
                display_text = digest if digest else agent_text
                st.session_state.messages.append({
                    "role": "agent",
                    "text": display_text,
                    "items": items,
                })

            # Save transcript silently
            try:
                av  = build_artifact_version(VERSION, ARTIFACTS_DIR / "system_prompt.md", ARTIFACTS_DIR / "tools.yaml")
                ts  = datetime.now().strftime("%Y%m%dT%H%M%S%f")
                tid = f"{safe_slug(VERSION)}_{safe_slug(PROVIDER)}_{ts}"
                write_transcript(
                    TRANSCRIPTS_DIR / f"{tid}.transcript.json",
                    {"transcript_id": tid, **artifact_version_dict(av),
                     "provider": PROVIDER, "turns": [{"user": final_query, **result}]},
                )
            except Exception:
                pass

        except Exception as exc:
            st.session_state.messages.append({
                "role": "agent",
                "text": f"⚠️ Lỗi: {type(exc).__name__}: {str(exc)}",
                "items": [],
            })

    st.rerun()
