# tools/medicine_info.py
import os
import requests
import json
from typing import Optional

DATA_FALLBACK = {
    "paracetamol": {
        "use": "Fever and mild pain relief.",
        "dose": "Common adult dose: 500-1000 mg every 4-6 hours, max 4 g/day (adults).",
        "side_effects": "Rare, liver toxicity in overdose.",
        "precautions": "Avoid alcohol; check for liver disease."
    },
    "ibuprofen": {
        "use": "Pain, inflammation, fever.",
        "dose": "Common adult dose: 200-400 mg every 4-6 hours; max 1200 mg/day OTC.",
        "side_effects": "Stomach upset, increased bleeding risk, renal effects.",
        "precautions": "Avoid if history of peptic ulcer or severe heart disease unless advised by doctor."
    }
}

def _summarize_snippets(snippets):
    # naive summarizer: join top snippets, remove duplicates
    seen = set()
    parts = []
    for s in snippets:
        t = s.strip()
        if t and t not in seen:
            parts.append(t)
            seen.add(t)
    return "\n\n".join(parts[:5])

def _google_custom_search(query: str, google_api_key: str, google_cx: str):
    # Uses Google Custom Search JSON API
    # https://developers.google.com/custom-search/v1/overview
    url = "https://www.googleapis.com/customsearch/v1"
    params = {"key": google_api_key, "cx": google_cx, "q": query, "num": 3}
    resp = requests.get(url, params=params, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    snippets = []
    items = data.get("items", [])
    for it in items:
        snippet = it.get("snippet") or it.get("title")
        if snippet:
            snippets.append(snippet)
    return snippets

def _optional_openai_summarize(text: str) -> str:
    # If OPENAI_API_KEY is set, the code will call OpenAI's API to produce a concise summary.
    # NOTE: This is optional — if you don't set OPENAI_API_KEY, we skip this step.
    try:
        from openai import OpenAI
    except Exception:
        return text  # OpenAI SDK not installed
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        return text
    client = OpenAI(api_key=api_key)
    # Minimal usage of a completion — user can replace with preferred prompt/model as needed.
    prompt = f"Summarize the following medicine information into 4 short bullet points:\n\n{text}"
    try:
        resp = client.chat.completions.create(model="gpt-4o-mini", messages=[{"role":"user","content":prompt}], max_tokens=250)
        return resp.choices[0].message.content.strip()
    except Exception:
        return text

def get_medicine_info(name: str) -> str:
    name_l = name.lower().strip()
    # 1) Try Google Custom Search if env vars set
    google_key = os.environ.get("GOOGLE_API_KEY")
    google_cx = os.environ.get("GOOGLE_CX")
    if google_key and google_cx:
        try:
            snippets = _google_custom_search(f"{name_l} medication uses side effects precautions", google_key, google_cx)
            if snippets:
                text = _summarize_snippets(snippets)
                # optional OpenAI summarization if configured
                text = _optional_openai_summarize(text)
                return f"Search-based summary for **{name}**:\n\n{text}"
        except Exception as e:
            # fall through to local dataset
            pass

    # 2) Fallback to local dataset
    info = DATA_FALLBACK.get(name_l)
    if info:
        return (
            f"Local info for {name}:\n\n"
            f"Use: {info['use']}\n"
            f"Dose: {info['dose']}\n"
            f"Side effects: {info['side_effects']}\n"
            f"Precautions: {info['precautions']}"
        )

    return f"No detailed info found for '{name}'. Set GOOGLE_API_KEY + GOOGLE_CX to enable web lookup, or extend the local dataset."
