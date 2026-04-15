import streamlit as st
import requests
import json
import base64

# --- CONFIG & STYLING ---
API = "http://localhost:8000"

st.set_page_config(
    page_title="Ultra Doc Intelligence",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Premium Look
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main Background */
    .stApp {
        background: radial-gradient(circle at top right, #1a1c2c, #0d0e1a);
        color: #e0e0e0;
    }
    
    /* Card/Glassmorphism */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
    }
    
    /* Header Styling */
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
    }
    
    /* Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%);
        color: white;
        border: none;
        padding: 10px 24px;
        border-radius: 8px;
        font-weight: 600;
        transition: transform 0.2s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        color: white;
    }
    
    /* Input Fields */
    .stTextInput>div>div>input {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        color: white !important;
        border-radius: 8px !important;
    }
    
    /* Hide Default Headers */
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

# --- UI LOGIC ---

# Header Section
col_head, col_status = st.columns([3, 1])
with col_head:
    st.markdown('<h1 class="main-header">🚚 Ultra Doc Intelligence</h1>', unsafe_allow_html=True)
    st.markdown('<p style="color: #888;">AI-Powered Logistics Document Assistant</p>', unsafe_allow_html=True)

with col_status:
    try:
        requests.get(API, timeout=1)
        st.markdown('<p style="text-align: right; color: #4facfe;">● System Online</p>', unsafe_allow_html=True)
    except:
        st.markdown('<p style="text-align: right; color: #ff4b4b;">● System Offline</p>', unsafe_allow_html=True)

# Upload Area
st.markdown('<div class="glass-card">', unsafe_allow_html=True)
uploaded_file = st.file_uploader("Drop your Rate Confirmation, BOL, or Invoice here", type=["pdf", "docx", "txt"])

if uploaded_file:
    with st.spinner("Processing document..."):
        try:
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            response = requests.post(f"{API}/upload", files=files)
            if response.status_code == 200:
                st.toast("Document indexed successfully!", icon="✅")
            else:
                st.error(f"Upload failed: {response.text}")
        except Exception as e:
            st.error(f"Error connecting to backend: {e}")
st.markdown('</div>', unsafe_allow_html=True)

# Main Dashboard Layout
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.markdown("### 📄 Extraction & Insights")
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    
    if st.button("Run Structured Extraction"):
        with st.spinner("Extracting shipment data..."):
            try:
                res = requests.post(f"{API}/extract").json()
                if "error" in res:
                    st.warning(res["error"])
                else:
                    # Display extraction in a clean grid
                    data_cols = st.columns(2)
                    # Define order for better UX
                    display_order = [
                        "Shipment_id", "carrier_name", "mode", "equipment_type",
                        "shipper", "consignee", "pickup_datetime", "delivery_datetime",
                        "rate", "currency", "weight"
                    ]
                    
                    idx = 0
                    for key in display_order:
                        if key in res:
                            with data_cols[idx % 2]:
                                st.markdown(f"**{key.replace('_', ' ').title()}:**")
                                val = res[key]
                                st.code(val if val is not None else "N/A", language=None)
                            idx += 1
                    
                    # Also show fields that might be in res but not in display_order
                    for k, v in res.items():
                        if k not in display_order:
                            with data_cols[idx % 2]:
                                st.markdown(f"**{k.replace('_', ' ').title()}:**")
                                st.code(v if v is not None else "N/A", language=None)
                            idx += 1

                    st.markdown("---")
                    # Provide Raw JSON download
                    json_str = json.dumps(res, indent=2)
                    st.download_button(
                        label="📥 Download Extraction JSON",
                        data=json_str,
                        file_name="shipment_extraction.json",
                        mime="application/json"
                    )
                    
                    with st.expander("View Raw JSON"):
                        st.json(res)

            except Exception as e:
                st.error(f"Extraction failed: {e}")
    else:
        st.info("Upload a document and click extract to see structured results.")
    
    st.markdown('</div>', unsafe_allow_html=True)

with col2:
    st.markdown("### 💬 Document Assistant")
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    
    # Simple Chat Input
    query = st.text_input("Ask a question (e.g., 'What is the detention rate?')", key="query_input")
    
    if st.button("Ask Assistant") or (query and st.session_state.get('last_query') != query):
        if query:
            st.session_state['last_query'] = query
            with st.spinner("Analyzing document..."):
                try:
                    res = requests.post(f"{API}/ask", json={"question": query}).json()
                    
                    # Answer
                    st.markdown("#### Answer")
                    st.markdown(f"*{res['answer']}*")
                    
                    # Confidence Score with Color-coding
                    conf = res.get('confidence', 0)
                    color = "#ff4b4b" if conf < 0.3 else "#ffa500" if conf < 0.7 else "#00f2fe"
                    st.markdown(f"**Confidence Score:**")
                    st.progress(conf)
                    st.markdown(f"<span style='color: {color}; font-weight: bold;'>{int(conf*100)}% Match</span>", unsafe_allow_html=True)
                    
                    # Sources
                    with st.expander("Supporting Sources"):
                        for s in res.get("sources", []):
                            st.markdown(f"---")
                            st.markdown(f"> {s.strip()[:500]}...")
                            
                except Exception as e:
                    st.error(f"Request failed: {e}")
        else:
            st.warning("Please enter a question.")
    
    st.markdown('</div>', unsafe_allow_html=True)











# import streamlit as st
# import requests

# API = "http://127.0.0.1:8000"

# st.title("🚚 Ultra Doc Intelligence (TMS AI)")

# file = st.file_uploader("Upload Document")

# if file:
#     files = {"file": file}
#     res = requests.post(f"{API}/upload", files=files)
#     st.success("Uploaded successfully!")

# q = st.text_input("Ask question")

# if st.button("Ask"):
#     res = requests.post(f"{API}/ask", json={"question": q}).json()

#     st.write("### Answer")
#     st.write(res.get("answer"))

#     st.write("### Confidence")
#     st.write(res.get("confidence"))

#     st.write("### Sources")
#     for s in res.get("sources", []):
#         st.write(s["text"][:300])


# if st.button("Extract"):
#     res = requests.post(f"{API}/extract").json()
#     st.json(res)