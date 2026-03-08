import streamlit as st
import time

# --- MOCK DATABASE (The "Data" behind the app) ---
# In a real app, this would be an LLM API call augmented with a medical database
DRUG_DATABASE = {
    "aspirin + ibuprofen": "⚠️ **WARNING**: Taking Aspirin and Ibuprofen together severely increases the risk of stomach bleeding. This is a common cause of preventable hospitalization.",
    "metformin + insulin": "⚠️ **WARNING**: Risk of severe hypoglycemia (very low blood sugar). Close monitoring is required.",
    "paracetamol + amoxicillin": "✅ **Safe**: No known severe interactions found between these medications.",
    "atorvastatin + grapefruit": "⚠️ **WARNING**: Grapefruit juice can increase the amount of Atorvastatin in your blood, increasing the risk of side effects like muscle damage."
}

def analyze_query(query, language="English", age_group="Adults"):
    """
    Backend function: Processes the user's chat input, context, and returns an answer.
    Replace this with a call to an LLM API (e.g. Google Gemini) for real intelligence.
    """
    time.sleep(1.5) # Simulate network/API latency
    
    query_lower = query.lower()
    
    # 1. Check against our mock database
    for combination, warning in DRUG_DATABASE.items():
        drugs = combination.split(" + ")
        # If all drugs in a known combination are mentioned in the text
        if all(drug in query_lower for drug in drugs):
            if language == "Hindi":
                return f"⚠️ **चेतावनी**: {drugs[0].capitalize()} और {drugs[1].capitalize()} को एक साथ लेने से गंभीर दुष्प्रभाव हो सकते हैं। कृपया तुरंत फार्मासिस्ट से मिलें।"
            return warning
            
    # 2. General conversation handling
    if "hello" in query_lower or "hi" in query_lower:
        if language == "Hindi":
             return "नमस्ते! मैं आपका मेड-चेक सहायक हूं। कृपया मुझे बताएं कि मरीज कौन सी दवाएं ले रहा है।"
        return "Hello! I am your MedCheck Assistant. Please list the medications the patient is taking or ask any safety questions."
        
    # 3. Default fallback response
    if language == "Hindi":
         return "✅ मुझे इन दवाओं के बीच कोई स्पष्ट गंभीर इंटरैक्शन नहीं मिला। फिर भी, हमेशा अपने डॉक्टर की सलाह लें।"
    return "✅ Based on my analysis, there are no immediate severe interactions detected in your query. However, always consult your pharmacist or doctor for a definitive answer."

# --- FRONTEND (UI) ---

st.set_page_config(page_title="MedChat AI", page_icon="💬", layout="centered")

st.title("💬 MedChat Virtual Pharmacist")
st.caption("A conversational AI assistant to prevent dangerous drug interactions.")

# --- SIDEBAR: User Context & Settings ---
with st.sidebar:
    st.header("Patient Context")
    st.write("We use this data to tailor the AI's response.")
    
    age_group = st.selectbox("Age Group", ["Children (0-12)", "Teens (13-19)", "Adults (20-59)", "Elderly (60+)"], index=3)
    language = st.selectbox("Preferred Language", ["English", "Hindi", "Tamil", "Telugu", "Marathi"])
    
    st.markdown("---")
    st.info("💡 **Try asking:** 'Can I take Aspirin and Ibuprofen together for my grandfather?'")

# --- CHATBOT LOGIC ---

# 1. Initialize chat history in Streamlit session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Welcome! I am your virtual pharmacist. Please list the medications you are taking, or ask me any questions about drug safety."}
    ]

# 2. Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 3. React to user input
if prompt := st.chat_input("E.g., Are Atorvastatin and grapefruit safe together?"):
    
    # Display user's message in the chat
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    # Prepare assistant's response
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        # Call the backend function with a loading spinner
        with st.spinner("Analyzing medical data..."):
            response = analyze_query(prompt, language, age_group)
        
        # Simulate a streaming effect (typing letter by letter)
        for chunk in response.split(" "):
            full_response += chunk + " "
            time.sleep(0.05)
            # Add a blinking cursor
            message_placeholder.markdown(full_response + "▌")
        
        # Remove cursor and show final response
        message_placeholder.markdown(full_response)
        
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": full_response})