from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import streamlit as st

from chat import (
    run_model_tool_loop,
    trim_history,
    write_transcript,
    safe_slug,
    now_iso,
)
from tools import load_tool_declarations, to_openai_tools
from providers import make_provider


ROOT = Path(__file__).parent


def json_text(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


def timestamp_id(prefix: str) -> str:
    return datetime.now().strftime(prefix + "_%Y%m%dT%H%M%S%f")


def main() -> None:
    st.set_page_config(page_title="Research Agent Demo", layout="wide")

    st.sidebar.title("Demo settings")
    provider_name = st.sidebar.selectbox("Provider", options=["openrouter", "openai", "anthropic", "gemini"], index=0)
    version = st.sidebar.text_input("Artifact version", value="v3")
    system_prompt_path = st.sidebar.text_input("System prompt path", value=str(ROOT / "artifacts" / "system_prompt.md"))
    tools_path = st.sidebar.text_input("Tools YAML path", value=str(ROOT / "artifacts" / "tools.yaml"))
    max_tool_rounds = st.sidebar.slider("Max tool rounds", 1, 8, 4)
    history_window = st.sidebar.slider("History window", 0, 10, 5)

    st.title("Research Agent — Live Demo (Step 5)")
    st.markdown("Use this UI to interact with the agent, exercise tool calls, and save transcripts.")

    # Load artifacts
    try:
        system_prompt = Path(system_prompt_path).read_text(encoding="utf-8")
    except Exception as exc:
        st.error(f"Could not load system prompt: {exc}")
        return

    try:
        tool_declarations = load_tool_declarations(Path(tools_path))
        openai_tools = to_openai_tools(tool_declarations)
    except Exception as exc:
        st.error(f"Could not load tools: {exc}")
        return

    try:
        provider = make_provider(provider_name)
    except Exception as exc:
        st.error(f"Could not initialize provider: {exc}")
        return

    # Session state
    if "history" not in st.session_state:
        st.session_state.history = []
    if "transcript" not in st.session_state:
        st.session_state.transcript = {
            "created_at": now_iso(),
            "turns": [],
        }

    cols = st.columns([3, 2])
    with cols[0]:
        user_input = st.text_area("You", height=120)
        if st.button("Send"):
            if not user_input.strip():
                st.warning("Please enter a message")
            else:
                messages = [
                    {"role": "system", "content": system_prompt},
                    *trim_history(st.session_state.history, history_window),
                    {"role": "user", "content": user_input},
                ]

                turn_record = {
                    "started_at": now_iso(),
                    "user": user_input,
                    "status": "started",
                }

                try:
                    result = run_model_tool_loop(
                        provider=provider,
                        messages=messages,
                        tools=openai_tools,
                        model=getattr(provider, "default_model", None),
                        max_tool_rounds=max_tool_rounds,
                    )
                    turn_record.update(result)
                    assistant_text = result.get("assistant_text", "")
                    st.session_state.history.append({"role": "user", "content": user_input})
                    st.session_state.history.append({"role": "assistant", "content": assistant_text})
                    st.success("Assistant responded — see transcript and rounds below.")
                except Exception as exc:
                    turn_record.update({"status": "provider_error", "error": str(exc)})
                    st.error(f"Provider error: {exc}")

                turn_record["ended_at"] = now_iso()
                st.session_state.transcript.setdefault("turns", []).append(turn_record)

                # Save transcript file
                transcript_dir = ROOT / "transcripts"
                transcript_dir.mkdir(parents=True, exist_ok=True)
                transcript_id = safe_slug(f"{version}_{provider_name}_{timestamp_id('run')}")
                transcript_path = transcript_dir / f"{transcript_id}.transcript.json"
                write_transcript(transcript_path, st.session_state.transcript)
                st.info(f"Transcript saved: {transcript_path}")

    with cols[1]:
        st.subheader("Transcript")
        st.json(st.session_state.transcript)

    st.subheader("Rounds & Tool Events")
    if st.session_state.transcript.get("turns"):
        for i, turn in enumerate(reversed(st.session_state.transcript.get("turns", [])), start=1):
            with st.expander(f"Turn {len(st.session_state.transcript['turns']) - i + 1} — status: {turn.get('status')}"):
                st.write("User:")
                st.write(turn.get("user"))
                st.write("Assistant:")
                st.write(turn.get("assistant_text"))
                st.write("Rounds:")
                for r in turn.get("rounds", []):
                    st.markdown(f"**Round {r.get('round')}**: {r.get('assistant_text')}")
                    st.json(r.get("tool_results", []))
                st.write("Tool events summary:")
                st.json(turn.get("tool_events", []))


if __name__ == "__main__":
    main()
