import streamlit as st
import time

# Set up page config MUST BE THE FIRST STREAMLIT COMMAND
st.set_page_config(page_title="NSA Clinic & AI Doctor", page_icon="🤍", layout="centered")

# --- CUSTOM CSS FOR STYLING ---
st.markdown("""
<style>
/* 1. Background Image and Color for the whole app */
.stApp {
    background-image: url("https://images.unsplash.com/photo-1538108149393-fbbd81895907?q=80&w=2628&auto=format&fit=crop"); /* Light Blue Hospital Image */
    background-color: rgba(220, 240, 255, 0.85); /* Semi-transparent Light Blue Overlay */
    background-blend-mode: overlay;
    background-size: cover;
    background-attachment: fixed;
}

/* Base text color to ensure very strong readability on light blue */
/* Using a very dark slate gray that is almost black, but softer on the eyes */
html, body, [class*="css"], p {
    color: #111827 !important; 
    font-weight: 500;
}

/* Headers and subheaders (Dark Navy Blue for high contrast) */
h1, h2, h3, h4, h5, h6 {
    color: #0b4f6c !important; 
}

/* Container styling to make inputs pop against background */
.stMarkdown, .stTextInput, .stSelectbox, .stNumberInput, .stTextArea {
    background-color: transparent !important;
}

/* Specifically force input labels / questions to be solid black as requested */
label[data-testid="stWidgetLabel"] p {
    color: #000000 !important;
    font-weight: 600;
}

/* Formatted inputs */
.stTextInput>div>div>input, .stSelectbox>div>div>div, .stNumberInput>div>div>input, .stTextArea>div>div>textarea {
    background-color: #ffffff !important;
    color: #000000 !important; 
    border: 1px solid #90cdf4;
    border-radius: 8px;
    box-shadow: inset 0 1px 3px rgba(0,0,0,0.05);
}

/* Info and Warning boxes text adjustment */
.stAlert p {
    color: #111827 !important;
}

/* Sidebar styling for light theme */
[data-testid="stSidebar"] {
    background-color: rgba(255, 255, 255, 0.95) !important;
    border-right: 1px solid #e2e8f0;
}

/* The Big, Bold, Colorful Title + Logo Container */
.nsa-header {
    text-align: center;
    padding: 30px;
    background: linear-gradient(135deg, rgba(255,255,255,0.95) 0%, rgba(235,248,255,0.95) 100%);
    border-radius: 15px;
    box-shadow: 0 4px 20px rgba(11, 79, 108, 0.15);
    margin-bottom: 30px;
    border-top: 5px solid #ff4b4b;
    border-bottom: 1px solid #e2e8f0;
}

.nsa-logo-container {
    display: flex;
    justify-content: center;
    margin-bottom: 5px;
}

.nsa-title-main {
    font-size: 55px;
    font-weight: 900;
    font-family: 'Arial Black', sans-serif;
    background: -webkit-linear-gradient(45deg, #0b4f6c, #01baef, #20bf55);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    letter-spacing: 3px;
    text-shadow: 2px 2px 5px rgba(0,0,0,0.1);
}

.nsa-subtitle {
    color: #ff4b4b !important;
    font-size: 18px;
    font-weight: bold;
    letter-spacing: 2px;
    margin-top: 5px;
}

/* Chat bubble styling */
[data-testid="stChatMessage"] {
    background-color: rgba(255, 255, 255, 0.95);
    border-radius: 10px;
    padding: 15px;
    border: 1px solid #90cdf4;
    box-shadow: 0 2px 5px rgba(0,0,0,0.05);
}
</style>
""", unsafe_allow_html=True)


def check_interactions(medications, age_group, language, conditions, allergies):
    """
    Simulated backend function for LLM API call.
    """
    time.sleep(1.5) # Simulating API latency
    
    meds_list = [m.strip().lower() for m in medications.split(',')]
    
    if "aspirin" in meds_list and "ibuprofen" in meds_list:
        if language == "Hindi":
            return "⚠️ **चेतावनी**: एस्पिरिन और इबुप्रोफेन को एक साथ लेने से पेट में ब्लीडिंग का भारी खतरा हो सकता है। कृपया NSA क्लिनिक के डॉक्टर से तुरंत सलाह लें।"
        return "⚠️ **WARNING**: Taking Aspirin and Ibuprofen together can severely increase the risk of stomach bleeding. Please consult an NSA Clinic doctor immediately."
    
    if "diabetes" in conditions.lower() and "insulin" in meds_list:
         return "ℹ️ **NOTE**: Since you have Diabetes and are taking Insulin, closely monitor your blood sugar levels as other medications may affect it."
         
    if language == "Hindi":
        return "✅ कोई गंभीर इंटरैक्शन नहीं पाया गया। दी गई जानकारी के अनुसार ये दवाएं सुरक्षित लगती हैं।"
    return "✅ No severe interactions found. These medications appear safe to take together based on the provided list."

def get_doctor_response(query, context):
    """
    Simulated AI Doctor Chatbot response logic.
    """
    time.sleep(1)
    query_lower = query.lower()
    
    if "fever" in query_lower or "bukhaar" in query_lower:
        return f"Hello {context['name']}, as an NSA Clinic AI doctor, I recommend resting and drinking plenty of fluids. If your fever exceeds 102°F or lasts more than 3 days, please visit us physically at the clinic."
    elif "stomach" in query_lower:
        return "Stomach aches can have many causes. Please ensure you aren't combining harsh medications. Drink warm water and eat light food. If pain persists, the NSA Clinic is here to help."
    else:
         return f"Thank you for contacting NSA Clinic's AI assistant, {context['name']}. Based on your profile ({context['age_group']}), I advise you to consult our human specialists for a precise diagnosis. Is there any specific symptom you want to discuss?"

# --- FRONTEND (UI) ---

# Fully combined Red Heart, inner white Medical Cross & enclosing Teal Stethoscope tubing
st.markdown("""
<div class="nsa-header">
    <h1 class="nsa-title-main">NSA CLINIC</h1>
    <div class="nsa-subtitle">Smart AI Diagnosis & Medication Safety</div>
</div>
""", unsafe_allow_html=True)


# --- SIDEBAR: Settings ---
st.sidebar.markdown("## ⚙️ NSA Settings")
language = st.sidebar.selectbox("Language / भाषा / மொழி", 
                                ["English", "Hindi", "Tamil", "Telugu", "Marathi"])

# --- 1. PATIENT REGISTRATION ---
st.header("📝 1. Patient Registration")
st.caption("Register below to access NSA Clinic's personalized AI medical services.")

with st.container():
    col1, col2 = st.columns(2)
    with col1:
        patient_name = st.text_input("Patient Full Name", placeholder="e.g. Rahul Sharma")
        age_group = st.selectbox("Age Category", ["Children (0-12)", "Teens (13-19)", "Adults (20-59)", "Elderly (60+)"], index=3)
        gender = st.selectbox("Gender", ["Male", "Female", "Other"])

    with col2:
        weight = st.number_input("Weight (kg)", min_value=1, max_value=200, value=70)
        allergies = st.text_input("Known Allergies", placeholder="e.g. Peanuts, Dust, Penicillin")
        conditions = st.text_area("Pre-existing Medical Conditions", placeholder="e.g. Asthma, Diabetes, Hypertension", height=68)

# --- 2. MEDICATION SAFETY CHECK ---
st.markdown("---")
st.header("🔍 2. AI Medication Safety Check")
st.caption("Prevent dangerous drug combinations before taking them.")

medications_input = st.text_area("Current/Prescribed Medications", placeholder="e.g. Aspirin, Metformin, Ibuprofen", help="Separate multiple medicines with a comma.")

if st.button("Analyze Medicine Safety", use_container_width=True, type="primary"):
    if medications_input.strip():
        with st.spinner("NSA AI is cross-referencing medical databases..."):
            result = check_interactions(medications_input, age_group, language, conditions, allergies)
            st.markdown("### 📋 NSA Clinical Analysis")
            st.info(result)
    else:
        st.warning("Please enter at least one medication name for the NSA AI to check.")

# --- 3. AI DOCTOR CHATBOX ---
st.markdown("---")
st.header("💬 3. NSA Virtual Doctor")
st.caption(f"Chat directly with our AI physician. Context aware for patient: **{patient_name if patient_name else 'Guest'}**")

# Initialize chat history
if "doc_messages" not in st.session_state:
    st.session_state.doc_messages = [
        {"role": "assistant", "content": "Welcome to NSA Clinic! I am your AI Virtual Doctor. I have reviewed your registered medical profile. How are you feeling today?"}
    ]

# Display chat messages
for message in st.session_state.doc_messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input
if prompt := st.chat_input("E.g., I've had a headache since morning, what should I do?"):
    
    # Store patient context
    patient_context = {
        "name": patient_name if patient_name else "Guest",
        "age_group": age_group,
        "gender": gender,
        "weight": weight,
        "conditions": conditions,
        "allergies": allergies
    }
    
    # Add user message
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.doc_messages.append({"role": "user", "content": prompt})

    # Add assistant response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        with st.spinner("NSA Doctor is typing..."):
            response = get_doctor_response(prompt, patient_context)
        
        # Streaming effect
        for chunk in response.split(" "):
            full_response += chunk + " "
            time.sleep(0.05)
            message_placeholder.markdown(full_response + "▌")
        
        message_placeholder.markdown(full_response)
        
    st.session_state.doc_messages.append({"role": "assistant", "content": full_response})

st.markdown("---")
st.caption("© 2024 NSA Clinic India. *Disclaimer: NSA Virtual Doctor provides AI guidance. For emergencies, please visit the physical clinic or dial emergency lines immediately.*")
