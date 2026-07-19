import json
import re

import httpx

from .config import cfg

GEN_SYS = (
    "You generate keyword mnemonics for nursing pharmacology. Use only the supplied "
    "drug record. Return strict JSON with keys name_cue, klass_cue, moa_cue, body, story. "
    "name_cue sounds like the drug name; klass_cue points to the drug class; moa_cue is "
    "vivid imagery for the mechanism; body is one or two sentences; story is a short, "
    "memorable scene that ties the three cues together. Do not invent facts."
)

REVIEW_SYS = (
    "You review a mnemonic against a verified drug record. Return strict JSON with keys "
    "approved (true or false), score (0 to 5), reason. Approve only when the mnemonic does "
    "not contradict the class, mechanism, or indication and is factually safe."
)


def prompt(d):
    return (f"Name: {d['name']}\nGeneric: {d.get('generic', '')}\nClass: {d['klass']}\n"
            f"Mechanism: {d['moa']}\nIndication: {d['indication']}\n"
            f"Adverse: {d.get('adverse', '')}\n")


def parse(text):
    m = re.search(r"\{.*\}", text, re.DOTALL)
    return json.loads(m.group(0)) if m else {}


def _first_word(s):
    return (s or "").split()[0] if (s or "").strip() else ""


def mock_gen(d):
    nc = d["name"][:4].upper()
    kc = _first_word(d.get("klass", "")) or "UNKNOWN"
    mc = _first_word(d.get("moa", "")) or "unknown"
    ind = (d.get("indication") or "unspecified").lower()
    if kc == "UNKNOWN" or mc == "unknown":
        body = f"{nc} is a memory hook for {d['name']} but the class or mechanism is missing."
        story = f"You stare at a {nc} crate whose label has been scratched off, unsure what {d['name']} treats."
    else:
        body = f"{nc} guards the {kc} shelf; a {mc.lower()} spark marks how {d['name']} acts."
        story = (f"You walk into the {kc} aisle and spot a glowing {nc} crate. Lift the lid and "
                 f"a {mc.lower()} bolt jumps out, reminding you that {d['name']} treats {ind}.")
    return {"name_cue": nc, "klass_cue": kc, "moa_cue": mc, "body": body, "story": story}


def mock_review(d, m):
    kw = _first_word(d.get("klass", "")).lower()
    if not kw:
        return {"approved": False, "score": 0.0,
                "reason": "no verified class to check against"}
    ok = kw in (m.get("body", "") + m.get("story", "")).lower()
    return {"approved": ok, "score": 4.5 if ok else 1.0,
            "reason": "class cue present" if ok else "class cue missing"}


def openai(sys, user):
    r = httpx.post("https://api.openai.com/v1/chat/completions",
                   headers={"Authorization": f"Bearer {cfg.openai_api_key}"},
                   json={"model": cfg.openai_model, "temperature": 0.7,
                         "messages": [{"role": "system", "content": sys},
                                      {"role": "user", "content": user}]}, timeout=60)
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def anthropic(sys, user):
    r = httpx.post("https://api.anthropic.com/v1/messages",
                   headers={"x-api-key": cfg.anthropic_api_key,
                            "anthropic-version": "2023-06-01"},
                   json={"model": cfg.anthropic_model, "max_tokens": 512, "system": sys,
                         "messages": [{"role": "user", "content": user}]}, timeout=60)
    r.raise_for_status()
    return r.json()["content"][0]["text"]


def generate(d, provider=None):
    p = provider or cfg.llm_provider
    if p == "mock":
        return mock_gen(d)
    raw = openai(GEN_SYS, prompt(d)) if p == "openai" else anthropic(GEN_SYS, prompt(d))
    return parse(raw)


def review(d, m, provider=None):
    p = provider or cfg.llm_provider
    if p == "mock":
        return mock_review(d, m)
    user = prompt(d) + "Mnemonic: " + json.dumps(m)
    raw = openai(REVIEW_SYS, user) if p == "openai" else anthropic(REVIEW_SYS, user)
    return parse(raw)
