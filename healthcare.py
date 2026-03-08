
import streamlit as st
import json
import re
from datetime import datetime
from anthropic import Anthropic

# ─────────────────────────────────────────────────────────────
# PAGE CONFIG — mobile-first, high-contrast for rural screens
# ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ASHA Saheli · आशा सहेली",
    page_icon="🏥",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────
# CUSTOM CSS — warm saffron/green palette, large touch targets
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;700&family=Poppins:wght@400;600;800&display=swap');

  :root {
    --saffron: #FF6B35;
    --deep-green: #1B4332;
    --leaf: #40916C;
    --cream: #FFF8F0;
    --red-alert: #D62828;
    --amber: #F4A261;
    --sky: #E9F5FF;
  }

  .stApp { background: var(--cream); font-family: 'Poppins', sans-serif; }

  /* HERO BANNER */
  .hero-banner {
    background: linear-gradient(135deg, var(--deep-green) 0%, var(--leaf) 100%);
    border-radius: 20px;
    padding: 24px 20px 16px;
    text-align: center;
    margin-bottom: 20px;
    box-shadow: 0 8px 32px rgba(27,67,50,0.25);
  }
  .hero-banner h1 {
    color: white; font-size: 28px; font-weight: 800;
    margin: 0; letter-spacing: -0.5px;
  }
  .hero-banner .hindi { color: var(--amber); font-family: 'Noto Sans Devanagari', sans-serif; font-size: 18px; }
  .hero-banner p { color: rgba(255,255,255,0.85); font-size: 13px; margin: 8px 0 0; }

  /* RED FLAG ALERT */
  .red-flag-alert {
    background: var(--red-alert);
    border-radius: 16px;
    padding: 20px;
    animation: pulse 1s ease-in-out infinite alternate;
    text-align: center;
    margin: 16px 0;
  }
  .red-flag-alert h2 { color: white; font-size: 22px; margin: 0 0 8px; }
  .red-flag-alert p { color: rgba(255,255,255,0.92); margin: 0; font-size: 14px; }
  @keyframes pulse { from { box-shadow: 0 0 0 0 rgba(214,40,40,0.5); }
                     to   { box-shadow: 0 0 0 12px rgba(214,40,40,0); } }

  /* TRIAGE CARDS */
  .triage-card { border-radius: 16px; padding: 18px; margin: 12px 0; }
  .triage-home { background: #D8F3DC; border-left: 6px solid var(--leaf); }
  .triage-phc  { background: #FFF3CD; border-left: 6px solid var(--amber); }
  .triage-hosp { background: #FFE0E0; border-left: 6px solid var(--red-alert); }
  .triage-card h3 { margin: 0 0 6px; font-size: 17px; font-weight: 700; }
  .triage-card p  { margin: 0; font-size: 13px; color: #333; }

  /* CHAT BUBBLES */
  .bubble-asha {
    background: var(--deep-green); color: white;
    border-radius: 18px 18px 18px 4px;
    padding: 14px 18px; margin: 8px 0; max-width: 85%;
    font-size: 14px; line-height: 1.6;
    box-shadow: 0 4px 12px rgba(0,0,0,0.12);
  }
  .bubble-user {
    background: var(--saffron); color: white;
    border-radius: 18px 18px 4px 18px;
    padding: 14px 18px; margin: 8px 0 8px auto; max-width: 80%;
    font-size: 14px; line-height: 1.6;
    text-align: right;
  }
  .bubble-label { font-size: 11px; opacity: 0.7; margin-bottom: 4px; }

  /* SYMPTOM CHIPS */
  .chip-container { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0; }
  .chip {
    background: var(--sky); border: 1.5px solid #90C8F5;
    border-radius: 20px; padding: 6px 14px;
    font-size: 12px; font-weight: 600; color: #1a5276;
  }
  .chip.active { background: var(--saffron); border-color: var(--saffron); color: white; }

  /* PROGRESS BAR */
  .progress-bar { background: #E0E0E0; border-radius: 8px; height: 8px; margin: 8px 0; overflow: hidden; }
  .progress-fill { background: linear-gradient(90deg, var(--leaf), var(--saffron)); height: 100%; border-radius: 8px; transition: width 0.5s ease; }

  /* STAT BADGE */
  .stat-row { display: flex; gap: 10px; margin: 12px 0; }
  .stat-badge { flex: 1; background: white; border-radius: 12px; padding: 12px; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
  .stat-badge .num { font-size: 22px; font-weight: 800; color: var(--deep-green); }
  .stat-badge .lbl { font-size: 11px; color: #666; margin-top: 2px; }

  /* STETHOSCOPE LOADER */
  .loading { text-align: center; padding: 20px; color: var(--leaf); font-weight: 600; }

  input, textarea { font-size: 16px !important; } /* prevent iOS zoom */
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# WHO IMCI TRIAGE ENGINE  (deterministic, no hallucination)
# ─────────────────────────────────────────────────────────────
RED_FLAG_COMBOS = [
    ({"fever", "stiff_neck"},       "Possible MENINGITIS — Life-threatening"),
    ({"chest_pain", "sweating"},    "Possible CARDIAC EVENT — Immediate referral"),
    ({"breathlessness", "infant"},  "Infant respiratory distress — Emergency"),
    ({"convulsion"},                "SEIZURE — Emergency hospital now"),
    ({"unconscious"},               "Unconsciousness — Emergency 108"),
    ({"bleeding", "pregnancy"},     "Obstetric emergency — Emergency 108"),
]

URGENT_SYMPTOMS = {"high_fever", "severe_vomiting", "dehydration", "difficulty_breathing", "child_not_eating"}
MILD_SYMPTOMS   = {"fever", "cough", "cold", "body_ache", "mild_diarrhea", "headache", "fatigue"}

def imci_triage(symptoms: set) -> dict:
    """Pure rule-based WHO IMCI triage — returns level + reasoning."""
    # Check red flags first
    for combo, reason in RED_FLAG_COMBOS:
        if combo.issubset(symptoms):
            return {"level": "RED", "reason": reason, "action": "CALL 108 NOW · Immediate Hospital"}

    if any(s in symptoms for s in ["convulsion", "unconscious", "severe_bleeding"]):
        return {"level": "RED", "reason": "Life-threatening symptom detected", "action": "CALL 108 NOW"}

    # Orange: urgent but not immediately life-threatening
    urgent_count = len(symptoms & URGENT_SYMPTOMS)
    if urgent_count >= 1:
        return {"level": "ORANGE", "reason": f"{urgent_count} urgent symptom(s) detected",
                "action": "Visit PHC within 24 hours"}

    # Green: home management
    return {"level": "GREEN", "reason": "Mild symptoms, manageable at home",
            "action": "Home care + monitor for 48 hrs · Call if worsens"}


# ─────────────────────────────────────────────────────────────
# SYMPTOM EXTRACTOR  (LLM parses natural language → keyword set)
# ─────────────────────────────────────────────────────────────
SYMPTOM_KEYWORDS = {
    "fever": ["bukhaar", "fever", "गर्मी", "तेज़ बुखार", "hot body", "body hot"],
    "high_fever": ["tej bukhaar", "high fever", "103", "104", "105", "तेज बुखार"],
    "cough": ["khansi", "cough", "खांसी", "khaansi"],
    "stiff_neck": ["gardan akad", "stiff neck", "गर्दन अकड़", "neck stiff"],
    "convulsion": ["mirgi", "fits", "convulsion", "jhatkay", "मिर्गी", "दौरा"],
    "chest_pain": ["seene mein dard", "chest pain", "सीने में दर्द"],
    "sweating": ["paseena", "sweating", "पसीना"],
    "breathlessness": ["saans lena mushkil", "breathless", "breathing difficulty", "सांस"],
    "infant": ["baby", "newborn", "neonatal", "shishu", "शिशु", "navjaat"],
    "unconscious":["hosh nahi", "unconscious", "behosh", "बेहोश"],
    "bleeding": ["khoon", "bleeding", "खून", "blood"],
    "pregnancy": ["garbhawati", "pregnant", "गर्भवती", "pregnancy"],
    "vomiting": ["ulti", "vomiting", "उल्टी"],
    "severe_vomiting": ["baar baar ulti", "repeated vomiting", "बार बार उल्टी"],
    "dehydration": ["pani nahi", "dry mouth", "no urine", "dehydration", "निर्जलीकरण"],
    "diarrhea": ["dast", "loose motion", "दस्त"],
    "mild_diarrhea": ["thoda dast", "1-2 loose motion"],
    "headache": ["sar dard", "headache", "सर दर्द"],
    "fatigue": ["kamzori", "weakness", "tired", "कमज़ोरी"],
    "body_ache": ["badan dard", "body pain", "बदन दर्द"],
    "difficulty_breathing": ["saans ki takleef", "breathing problem", "सांस की तकलीफ"],
    "child_not_eating": ["bacha kha nahi raha", "not eating", "बच्चा खाना नहीं खा रहा"],
    "cold": ["naak beh rahi", "runny nose", "cold", "जुकाम"],
}

def extract_symptoms(text: str) -> set:
    """Extract symptom keywords from user text (multilingual fuzzy match)."""
    text_lower = text.lower()
    found = set()
    for symptom, keywords in SYMPTOM_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            found.add(symptom)
    # Handle high fever from numbers
    if re.search(r'10[3-9]|1[1-9]\d', text):
        found.add("high_fever")
    return found


# ─────────────────────────────────────────────────────────────
# LLM SYSTEM PROMPT  — ASHA Saheli persona
# ─────────────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are ASHA Saheli (आशा सहेली), a compassionate AI health guide supporting ASHA (Accredited Social Health Activist) workers in rural India.

YOUR PERSONA:
- Warm, caring "elder sister" tone — never clinical or cold
- Speak primarily in simple Hindi mixed with a little English (Hinglish)
- Use village-familiar analogies (e.g., "जैसे ज्वार की फसल पानी के बिना मुरझाती है, वैसे शरीर को पानी चाहिए")
- NEVER replace doctor — always remind "Main doctor nahi hoon, yeh sirf guidance hai"
- Be encouraging and calm, especially for anxious ASHA workers

YOUR GOAL:
Collect symptom information conversationally. Ask ONE focused question at a time.

QUESTION FLOW:
1. Patient age and gender
2. Main complaint (in their words)
3. Duration of symptoms
4. Severity on scale of 1-10
5. Associated symptoms (ask specifically about red flags)
6. Any existing conditions / pregnancy status
7. Give triage recommendation

LANGUAGE RULES:
- Start with: "Namaste! Main ASHA Saheli hoon. Batao, patient ko kya takleef hai?"
- For each question, give a warm intro: "Achha, samajh gayi. Ab ek aur baat..."
- If user types in Hindi/regional language, respond in same language
- If symptoms sound serious, stay calm but clear: "Yeh thoda serious lag raha hai..."

CRITICAL MEDICAL RULES (NEVER violate):
- NEVER diagnose specific diseases
- ALWAYS recommend hospital for red flag symptoms
- NEVER suggest specific drug names or dosages beyond paracetamol/ORS for mild fever/diarrhea
- ALWAYS end with: "Yeh sirf guidance hai. Doctor se zaroor milein."

OUTPUT FORMAT when ready to give triage:
Respond with a JSON block at the end of your message (the UI will parse it):
```json
{"triage_ready": true, "symptoms_detected": ["fever", "cough"], "summary_hindi": "Mridula ji ko 3 din se bukhaar aur khansi hai"}
```"""


# ─────────────────────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "symptoms_all" not in st.session_state:
    st.session_state.symptoms_all = set()
if "triage_result" not in st.session_state:
    st.session_state.triage_result = None
if "case_count" not in st.session_state:
    st.session_state.case_count = 0
if "session_start" not in st.session_state:
    st.session_state.session_start = datetime.now()
if "client" not in st.session_state:
    st.session_state.client = None


# ─────────────────────────────────────────────────────────────
# HERO BANNER
# ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-banner">
  <div class="hindi">🌿 आशा सहेली 🌿</div>
  <h1>ASHA Saheli</h1>
  <p>AI-Powered Symptom Triage · WHO IMCI Protocol · Hindi & Regional Languages</p>
</div>
""", unsafe_allow_html=True)

# STAT BADGES
elapsed = (datetime.now() - st.session_state.session_start).seconds // 60
st.markdown(f"""
<div class="stat-row">
  <div class="stat-badge"><div class="num">🏥</div><div class="lbl">HC-02 Hackathon</div></div>
  <div class="stat-badge"><div class="num">{st.session_state.case_count}</div><div class="lbl">Cases Today</div></div>
  <div class="stat-badge"><div class="num">{elapsed}m</div><div class="lbl">Session Time</div></div>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# API KEY INPUT
# ─────────────────────────────────────────────────────────────
with st.expander("⚙️ Setup (API Key)", expanded=not bool(st.session_state.client)):
    api_key = st.text_input(
        "Anthropic / OpenAI API Key",
        type="password",
        placeholder="sk-ant-... or sk-...",
        help="Your API key is never stored"
    )
    col1, col2 = st.columns(2)
    with col1:
        llm_provider = st.selectbox("LLM Provider", ["Anthropic Claude", "Mock Mode (No API)"])
    with col2:
        language = st.selectbox("Primary Language", ["Hinglish (Hindi+English)", "Hindi", "English", "Tamil", "Telugu"])

    if st.button("🚀 Initialize ASHA Saheli", use_container_width=True):
        if llm_provider == "Mock Mode (No API)":
            st.session_state.client = "MOCK"
            st.session_state.messages = []
            st.success("✅ Mock Mode Active — No API needed!")
        elif api_key:
            try:
                st.session_state.client = Anthropic(api_key=api_key)
                st.session_state.messages = []
                st.success("✅ Connected to Claude!")
            except Exception as e:
                st.error(f"Connection failed: {e}")
        else:
            st.warning("Please enter an API key or select Mock Mode")


# ─────────────────────────────────────────────────────────────
# TRIAGE RESULT DISPLAY
# ─────────────────────────────────────────────────────────────
def show_triage(result: dict, summary: str = ""):
    level = result["level"]
    if level == "RED":
        st.markdown(f"""
        <div class="red-flag-alert">
          <h2>🚨 RED FLAG ALERT 🚨</h2>
          <p><strong>{result['reason']}</strong></p>
          <p style="font-size:18px; margin-top:10px; font-weight:700">{result['action']}</p>
          <p style="margin-top:8px">📞 Ambulance: <strong>108</strong> · Helpline: <strong>104</strong></p>
        </div>""", unsafe_allow_html=True)
    elif level == "ORANGE":
        st.markdown(f"""
        <div class="triage-card triage-phc">
          <h3>⚠️ PHC Referral Needed</h3>
          <p>{result['reason']}</p>
          <p style="margin-top:8px; font-weight:600">👉 {result['action']}</p>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="triage-card triage-home">
          <h3>✅ Home Management</h3>
          <p>{result['reason']}</p>
          <p style="margin-top:8px; font-weight:600">👉 {result['action']}</p>
          <p style="margin-top:6px; font-size:12px">🌡️ Give paracetamol for fever · 💧 ORS for loose motions · 😴 Rest</p>
        </div>""", unsafe_allow_html=True)

    if summary:
        st.info(f"📋 **Case Summary:** {summary}")


# ─────────────────────────────────────────────────────────────
# CHAT INTERFACE
# ─────────────────────────────────────────────────────────────
if st.session_state.client:

    # Display detected symptoms as chips
    if st.session_state.symptoms_all:
        chips_html = '<div class="chip-container">' + \
            "".join(f'<span class="chip active">{s.replace("_"," ")}</span>'
                    for s in st.session_state.symptoms_all) + \
            '</div>'
        st.markdown(f"**🔍 Symptoms Detected:**{chips_html}", unsafe_allow_html=True)

    # Show triage if available
    if st.session_state.triage_result:
        show_triage(st.session_state.triage_result)
        if st.button("🔄 New Patient / नया मरीज़", use_container_width=True):
            st.session_state.messages = []
            st.session_state.symptoms_all = set()
            st.session_state.triage_result = None
            st.session_state.case_count += 1
            st.rerun()

    # Render chat history
    for msg in st.session_state.messages:
        if msg["role"] == "assistant":
            st.markdown(f"""
            <div>
              <div class="bubble-label">🌿 ASHA Saheli</div>
              <div class="bubble-asha">{msg["content"]}</div>
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="text-align:right">
              <div class="bubble-label" style="text-align:right">👤 ASHA Worker</div>
              <div class="bubble-user">{msg["content"]}</div>
            </div>""", unsafe_allow_html=True)

    # First message trigger
    if not st.session_state.messages:
        greeting = "Namaste! 🙏 Main ASHA Saheli hoon — aapki sahayak.\n\nBatao, **patient ko kya takleef hai?** (Aap Hindi ya English mein bata sakti hain)"
        st.session_state.messages.append({"role": "assistant", "content": greeting})
        st.rerun()

    # Quick symptom buttons for common complaints
    st.markdown("**Quick Select / जल्दी चुनें:**")
    cols = st.columns(4)
    quick_symptoms = ["Bukhaar 🌡️", "Khansi 🤧", "Dast 💧", "Sar Dard 😣"]
    for i, (col, symptom) in enumerate(zip(cols, quick_symptoms)):
        with col:
            if st.button(symptom, key=f"quick_{i}", use_container_width=True):
                st.session_state.messages.append({"role": "user", "content": symptom})
                st.rerun()

    # Text input
    user_input = st.chat_input("Yahan likho / Type here in Hindi or English...")

    if user_input:
        # Extract symptoms from user input
        new_symptoms = extract_symptoms(user_input)
        st.session_state.symptoms_all.update(new_symptoms)

        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.spinner("ASHA Saheli soch rahi hai... 🌿"):
            if st.session_state.client == "MOCK":
                # Mock responses for demo without API
                mock_responses = [
                    "Achha, samajh gayi. 😊 Patient ki **umar kitni hai** aur woh **ladka hai ya ladki**?",
                    "Theek hai. Yeh symptoms **kitne din se** hain? Aur bukhaar kitna tez hai — 1 se 10 mein batao?",
                    "Aur koi aur takleef toh nahi hai? Jaise — **gardan akad jaana, seizures, saans lene mein takleef**?",
                    f"Main samajh gayi. Abhi main triage check karti hoon...\n\n```json\n{{\"triage_ready\": true, \"symptoms_detected\": {list(st.session_state.symptoms_all)}, \"summary_hindi\": \"Patient ko bukhaar aur khansi hai\"}}\n```",
                ]
                resp_idx = min(len(st.session_state.messages) // 2, len(mock_responses) - 1)
                response_text = mock_responses[resp_idx]
            else:
                try:
                    api_messages = [
                        {"role": m["role"], "content": m["content"]}
                        for m in st.session_state.messages
                    ]
                    response = st.session_state.client.messages.create(
                        model="claude-sonnet-4-20250514",
                        max_tokens=1000,
                        system=SYSTEM_PROMPT,
                        messages=api_messages,
                    )
                    response_text = response.content[0].text
                except Exception as e:
                    response_text = f"Maafi chahti hoon, ek technical problem aayi: {str(e)[:100]}"

        # Check if LLM signals triage is ready
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', response_text, re.DOTALL)
        if json_match:
            try:
                triage_data = json.loads(json_match.group(1))
                if triage_data.get("triage_ready"):
                    extra_symptoms = set(triage_data.get("symptoms_detected", []))
                    st.session_state.symptoms_all.update(extra_symptoms)
                    st.session_state.triage_result = imci_triage(st.session_state.symptoms_all)
                    # Remove JSON block from display text
                    response_text = re.sub(r'```json.*?```', '', response_text, flags=re.DOTALL).strip()
            except Exception:
                pass

        st.session_state.messages.append({"role": "assistant", "content": response_text})
        st.rerun()

else:
    st.markdown("""
    <div style="text-align:center; padding: 40px; background: white; border-radius: 20px; margin-top: 20px;">
      <div style="font-size: 60px; margin-bottom: 16px;">🩺</div>
      <h3 style="color: #1B4332;">Initialize ASHA Saheli Above</h3>
      <p style="color: #666;">Enter your API key or use Mock Mode to start triaging patients</p>
      <p style="font-size: 13px; color: #999; margin-top: 16px;">
        💡 <strong>Mock Mode</strong> works without any API key — perfect for hackathon demos!
      </p>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────
# SIDEBAR — ASHA Reference Guide
# ─────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📋 ASHA Quick Reference")
    st.markdown("""
**🚨 RED FLAGS (Call 108 NOW)**
- Fever + Stiff neck → Meningitis
- Chest pain + sweating → Heart
- Seizures / Unconscious
- Infant with breathing difficulty
- Obstetric bleeding

**⚠️ REFER TO PHC (24 hrs)**
- High fever (>103°F) in child
- Vomiting + cannot drink water
- Diarrhea with dehydration signs
- Difficulty breathing

**✅ HOME MANAGEMENT**
- Mild fever → Paracetamol + fluids
- Mild loose motions → ORS + zinc
- Cold / cough → Steam, warm water
- Monitor 48 hrs, escalate if worse

---
**📞 Emergency Numbers**
- 🚑 Ambulance: **108**
- 🏥 Health Helpline: **104**
- 👩‍⚕️ Tele-consultation: **1800-180-1104**

---
*HC-02 · ASHA Saheli v1.0*
*WHO IMCI Protocol · 2024*
    """)

    st.markdown("---")
    st.markdown("**🛠️ Tech Stack**")
    st.code("""Python 3.11
Streamlit 1.35
Anthropic Claude API
WHO IMCI Triage Engine
Multilingual NLP (Hindi)
Mobile-First UI""", language="text")