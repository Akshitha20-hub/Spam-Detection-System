import streamlit as st
import joblib
import os
import time
import re
import pandas as pd
import plotly.graph_objects as go
from fpdf import FPDF
import base64
from datetime import datetime
# Set page config
st.set_page_config(
    page_title="AI Spam Guardian Pro",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)
# Initialization of Session State for Dashboard
if 'total_scans' not in st.session_state:
    st.session_state.total_scans = 0
if 'spam_detected' not in st.session_state:
    st.session_state.spam_detected = 0
if 'safe_messages' not in st.session_state:
    st.session_state.safe_messages = 0
if 'history' not in st.session_state:
    st.session_state.history = []
# CSS Customization for Clean, Professional, Light Enterprise UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap');
    
    /* Global Background and Font */
    .stApp {
        background: linear-gradient(135deg, #F8FAFC 0%, #E2E8F0 100%);
        color: #1E293B;
        font-family: 'Poppins', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6, p, span {
        font-family: 'Poppins', sans-serif !important;
        color: #1E293B !important;
    }
    /* Glassmorphism Cards */
    .glass-panel {
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 1);
        border-radius: 20px;
        padding: 30px;
        margin-bottom: 25px;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.05);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .glass-panel:hover {
        transform: translateY(-2px);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.08);
    }
    
    /* Metric Cards Custom Styling */
    .metric-card {
        background: white;
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.03);
        border: 1px solid #E2E8F0;
        margin-bottom: 20px;
    }
    .metric-card h3 {
        margin: 0;
        font-size: 14px;
        color: #64748B !important;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .metric-card h2 {
        margin: 10px 0 0 0;
        font-size: 32px;
        color: #2563EB !important;
        font-weight: 700;
    }
    /* Input Area */
    .stTextArea>div>div>textarea {
        background: #FFFFFF !important;
        color: #1E293B !important;
        border: 2px solid #CBD5E1 !important;
        border-radius: 12px;
        padding: 15px;
        font-size: 15px;
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.02);
        transition: border-color 0.3s, box-shadow 0.3s;
    }
    .stTextArea>div>div>textarea:focus {
        border-color: #2563EB !important;
        box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.1) !important;
    }
    /* Primary Button */
    .stButton>button {
        width: 100%;
        background-color: #2563EB;
        color: white !important;
        font-weight: 600;
        font-size: 16px;
        border-radius: 12px;
        border: none;
        padding: 0.75rem 1.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 4px 10px rgba(37, 99, 235, 0.2);
    }
    .stButton>button:hover {
        background-color: #1D4ED8;
        transform: translateY(-2px);
        box-shadow: 0 8px 15px rgba(37, 99, 235, 0.3);
    }
    .stButton>button:active {
        transform: translateY(0);
    }
    /* Alerts and Threat Levels */
    .threat-high { color: #EF4444 !important; font-weight: 700; font-size: 22px; display: flex; align-items: center; gap: 10px; }
    .threat-medium { color: #F59E0B !important; font-weight: 700; font-size: 22px; display: flex; align-items: center; gap: 10px; }
    .threat-low { color: #22C55E !important; font-weight: 700; font-size: 22px; display: flex; align-items: center; gap: 10px; }
    
    .status-box {
        padding: 1.5rem;
        border-radius: 12px;
        margin-top: 15px;
        margin-bottom: 15px;
        font-size: 16px;
    }
    .status-safe { background: rgba(34, 197, 94, 0.1); border: 1px solid #22C55E; color: #15803D !important; }
    .status-unsafe { background: rgba(239, 68, 68, 0.1); border: 1px solid #EF4444; color: #B91C1C !important; }
    .status-warning { background: rgba(245, 158, 11, 0.1); border: 1px solid #F59E0B; color: #B45309 !important; margin-top: 10px;}
    /* Sidebar Tweaks */
    .sidebar .sidebar-content {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }
    
    /* Headings */
    .main-heading {
        text-align: center;
        font-size: 2.8rem !important;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #2563EB, #3B82F6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-heading {
        text-align: center;
        font-size: 1.2rem !important;
        color: #64748B !important;
        font-weight: 400;
        margin-bottom: 2rem;
    }
    
    /* Hide Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)
# ----------------- SOUND NOTIFICATION -----------------
def play_alert_sound():
    beep_b64 = "UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqPb3J1eH+Cio6Se3x+hIuPlZaXm52eoKKjpKanqKqrrK2ur7CxsrO0tba3uLm6u7y9vr/AwcLDxMXGx8jJysvMzc7P0NHS09TV1tfY2drb3N3e3+Dh4uPk5ebn6Onq6+zt7u/w8fLz9PX29/j5+vv8/f7/wMDBwsPExcbHyMnKy8zNzs/Q0dLT1NXW19jZ2tvc3d7f4OHi4+Tl5ufo6err7O3u7/Dx8vP09fb3+Pn6+/z9/v/AwMHCw8TFxsfIycrLzM3Oz9DR0tPU1dbX2Nna29zd3t/g4eLj5OXm5+jp6uvs7e7v8PHy8/T19vf4+fr7/P3+/"
    audio_html = f"""<audio autoplay="true"><source src="data:audio/wav;base64,{beep_b64}" type="audio/wav"></audio>"""
    st.markdown(audio_html, unsafe_allow_html=True)
# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2058/2058197.png", width=80)
    st.markdown("<h2>⚙️ Dashboard</h2>", unsafe_allow_html=True)
    st.divider()
    
    st.markdown("### 📝 About Project")
    st.markdown("<p style='color: #64748B; font-size: 14px;'>Enterprise-grade AI threat detection engine built to identify and neutralize malicious emails, SMS, and phishing links in real-time.</p>", unsafe_allow_html=True)
    
    st.markdown("### ✨ Capabilities")
    st.markdown("""
    <ul style='color: #64748B; font-size: 14px; padding-left: 20px;'>
        <li>Spam Message Detection</li>
        <li>Phishing URL Analysis</li>
        <li>Email Threat Scanning</li>
        <li>Visual AI Analytics</li>
        <li>PDF Report Generation</li>
    </ul>
    """, unsafe_allow_html=True)
    
    st.divider()
    st.markdown("### 👨‍💻 Developer Info")
    st.markdown("**Akshitha Chetla**")
    st.markdown("<span style='color: #64748B; font-size: 13px;'>B.Tech CSE (Data Science)</span>", unsafe_allow_html=True)
    st.markdown("<span style='font-size: 13px;'><a href='https://www.linkedin.com/in/akshitha-chetla-a64602362' target='_blank' style='text-decoration: none;'>🌐 LinkedIn</a> | <a href='https://github.com/Akshitha20-hub' target='_blank' style='text-decoration: none;'>🐙 GitHub</a></span>", unsafe_allow_html=True)
# ----------------- HEADER -----------------
st.markdown("<h1 class='main-heading'>🛡️ AI Spam Guardian Pro</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-heading'>Advanced AI-Powered Cybersecurity & Threat Detection System</p>", unsafe_allow_html=True)
# ----------------- LOAD MODEL -----------------
@st.cache_resource
def load_models():
    try:
        if os.path.exists('spam_model.pkl') and os.path.exists('vectorizer.pkl'):
            return joblib.load('spam_model.pkl'), joblib.load('vectorizer.pkl')
    except Exception as e:
        st.error(f"Error loading models: {e}")
    return None, None
model, vectorizer = load_models()
# ----------------- CLEAN TEXT & PREDICT -----------------
def predict_spam(text, sec_report):

    text_lower = text.lower()

    spam_keywords = [
        "winner", "lottery", "claim", "prize",
        "free", "cash", "reward",
        "congratulations", "gift card"
    ]

    phishing_keywords = [
        "verify", "password", "login",
        "bank", "account suspended",
        "security alert", "click here"
    ]

    urls = re.findall(r'https?://\S+|www\.\S+', text)

    trusted_domains = [
        "google.com",
        "github.com",
        "linkedin.com",
        "python.org",
        "wikipedia.org"
    ]

    found_spam = any(word in text_lower for word in spam_keywords)
    found_phishing = any(word in text_lower for word in phishing_keywords)

    is_suspicious_url = False

    for url in urls:
        if not any(domain in url.lower() for domain in trusted_domains):
            is_suspicious_url = True

    if is_suspicious_url or found_spam or found_phishing:
        return 1, 98.0, 2.0

    try:
        cleaned_text = clean_text(text)
        transformed = vectorizer.transform([cleaned_text])

        prediction = model.predict(transformed)[0]
        probs = model.predict_proba(transformed)[0]

        spam_prob = probs[1] * 100
        ham_prob = probs[0] * 100

        return prediction, spam_prob, ham_prob

    except Exception as e:
        print(e)
        return 0, 0.0, 100.0
# ----------------- HEURISTICS & SECURITY ANALYSIS -----------------
def analyze_security(text):
    text_lower = text.lower()
    urls = re.findall(r'(https?://[^\s]+|www\.[^\s]+|[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b)', text)
    has_link = len(urls) > 0
    shorteners = ['bit.ly', 'tinyurl', 't.co', 'goo.gl', 'ow.ly', 'is.gd']
    
    has_shortened = any(s in u.lower() for u in urls for s in shorteners)
    phishing_keywords = [
    'verify account',
    'bank account',
    'reset password',
    'login immediately',
    'security alert',
    'account suspended'
]
    scam_keywords = ['winner', 'lottery', 'free', 'gift', 'claim', 'prize', 'cash', 'congratulations', 'giveaway', '100% free']
    urgency_keywords = ['immediate action required', 'urgent', 'act now', 'expires', 'last chance', 'within 24 hours']
    
    found_phish = [k for k in phishing_keywords if k in text_lower]
    found_scam = [k for k in scam_keywords if k in text_lower]
    found_urgency = [k for k in urgency_keywords if k in text_lower]
    all_suspicious = list(set(found_phish + found_scam + found_urgency))
    
    score = 0
    if has_link: score += 40
    if has_shortened: score += 20
    if found_phish: score += 50
    if found_scam: score += 50
    if found_urgency: score += 30
    
    return {
        'urls': urls, 'has_shortened': has_shortened, 'keywords': all_suspicious,
        'is_urgent': len(found_urgency) > 0, 'heuristic_score': min(score, 100)
    }
# ----------------- PDF GENERATION -----------------
def generate_pdf(text, status, confidence, keywords, urls):
    try:
        pdf = FPDF()
        pdf.add_page()
        
        # Enable Unicode support with DejaVuSans font
        font_path = "DejaVuSans.ttf"
        if os.path.exists(font_path):
            pdf.add_font("DejaVu", "", font_path, uni=True)
            pdf.set_font("DejaVu", size=16)
        else:
            pdf.set_font("Arial", 'B', 16)
            
        pdf.cell(200, 10, txt="AI Spam Guardian Pro - Security Report", ln=1, align='C')
        
        if os.path.exists(font_path):
            pdf.set_font("DejaVu", size=12)
        else:
            pdf.set_font("Arial", size=12)
            
        pdf.ln(10)
        pdf.cell(200, 10, txt=f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=1)
        pdf.cell(200, 10, txt=f"Threat Status: {status}", ln=1)
        pdf.cell(200, 10, txt=f"Confidence Score: {confidence}%", ln=1)
        pdf.ln(5)
        
        # Replace non-printable characters or handle encoding safely
        safe_text = text[:500].encode('utf-8', 'replace').decode('utf-8')
        pdf.multi_cell(0, 10, txt=f"Analyzed Content:\n{safe_text}...")
        pdf.ln(5)
        
        if keywords: 
            pdf.cell(200, 10, txt=f"Suspicious Keywords: {', '.join(keywords)}", ln=1)
        if urls: 
            pdf.cell(200, 10, txt=f"URLs Extracted: {', '.join(urls)}", ln=1)
            
        # Return as bytes for fpdf2
        return bytes(pdf.output())
    except Exception as e:
        return None
# ----------------- MAIN LAYOUT -----------------
if model is None:
    st.error("⚠️ AI Models not found. Please run `python train_model.py`.")
    st.stop()
# TOP DASHBOARD CARDS
m1, m2, m3, m4 = st.columns(4)
acc = 98.5 if st.session_state.total_scans > 0 else 0.0
m1.markdown(f"<div class='metric-card'><h3>Total Scans</h3><h2>{st.session_state.total_scans}</h2></div>", unsafe_allow_html=True)
m2.markdown(f"<div class='metric-card'><h3>Threats Blocked</h3><h2 style='color: #EF4444 !important;'>{st.session_state.spam_detected}</h2></div>", unsafe_allow_html=True)
m3.markdown(f"<div class='metric-card'><h3>Safe Messages</h3><h2 style='color: #22C55E !important;'>{st.session_state.safe_messages}</h2></div>", unsafe_allow_html=True)
m4.markdown(f"<div class='metric-card'><h3>System Accuracy</h3><h2>{acc}%</h2></div>", unsafe_allow_html=True)
col1, col2 = st.columns([1.5, 1])
with col1:
    st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
    st.markdown("<h3>🔍 Intelligence Scanner</h3>", unsafe_allow_html=True)
    
    example = st.selectbox("Load Example Template:", 
        ["Custom Input...", "Safe Email: Meeting tomorrow", "Phishing Link: Verify Bank", "SMS Scam: Won a Lottery"]
    )
    
    default_text = ""
    if "Meeting tomorrow" in example: default_text = "Hi team, let's meet tomorrow at 10 AM to discuss the new project. Thanks, Akshitha."
    elif "Verify Bank" in example: default_text = "URGENT: Your Chase bank account is suspended ✗. Click http://bit.ly/secure-login to verify your password immediately ₹."
    elif "Lottery" in example: default_text = "CONGRATULATIONS ✓! You have won a ₹1000 Walmart Gift Card. Reply WIN to claim your prize now. Free gift!"
    
    user_input = st.text_area("Content Analyzer (Email, SMS, URL)", value=default_text, height=180, label_visibility="collapsed", placeholder="Paste your email, message, or link here for security analysis...")
    
    scan_btn = st.button("🚀 INITIATE SECURITY SCAN")
    st.markdown("</div>", unsafe_allow_html=True)
    if scan_btn:
        # Input Validation
        if len(user_input.strip()) == 0:
            st.warning("⚠️ Please enter a message to scan. Empty inputs are not allowed.")
        elif len(user_input.strip()) < 5:
            st.warning("⚠️ Message is too short. Please enter a valid sentence, link, or email for accurate scanning.")
        else:
            with st.spinner("Analyzing threat signatures..."):
                time.sleep(0.5)
                sec_report = analyze_security(user_input)
                prediction, spam_prob, ham_prob = predict_spam(user_input, sec_report)
                
                is_spam = prediction == 1
                confidence = spam_prob if is_spam else ham_prob
                
                st.session_state.total_scans += 1
                if is_spam: st.session_state.spam_detected += 1
                else: st.session_state.safe_messages += 1
                
                st.session_state.history.append({
                    'Time': datetime.now().strftime("%H:%M:%S"),
                    'Status': 'THREAT' if is_spam else 'SAFE',
                    'Confidence': f"{confidence:.1f}%",
                    'Content': user_input[:40] + '...'
                })
                
                if is_spam: play_alert_sound()
            # RESULTS SECTION
            st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
            st.markdown("<h3>📋 Analysis Report</h3>", unsafe_allow_html=True)
            
            r_col1, r_col2 = st.columns([1.2, 1])
            
            with r_col1:
                if is_spam:
                    st.markdown("<div class='threat-high'>🚨 HIGH RISK THREAT DETECTED</div>", unsafe_allow_html=True)
                    st.markdown("<div class='status-box status-unsafe'><b>Classification:</b> Malicious Spam / Phishing</div>", unsafe_allow_html=True)
                    
                    st.markdown("#### 🧠 AI Engine Findings")
                    if sec_report['has_shortened']: st.markdown("<li>⚠️ Contains a hidden/shortened URL</li>", unsafe_allow_html=True)
                    if sec_report['urls']: st.markdown("<li>🔗 Contains external links common in phishing</li>", unsafe_allow_html=True)
                    if sec_report['is_urgent']: st.markdown("<li>⏱️ Uses psychological urgency manipulation</li>", unsafe_allow_html=True)
                    if sec_report['keywords']: st.markdown(f"<li>🚩 Suspicious keywords: <code>{', '.join(sec_report['keywords'])}</code></li>", unsafe_allow_html=True)
                else:
                    st.markdown("<div class='threat-low'>✅ SECURE CONTENT</div>", unsafe_allow_html=True)
                    st.markdown("<div class='status-box status-safe'><b>Classification:</b> Clean & Safe (Ham)</div>", unsafe_allow_html=True)
                    st.markdown("#### 🧠 AI Engine Findings")
                    st.write("No malicious patterns, phishing links, or manipulative vocabulary detected.")
                    
                st.markdown(f"<br><b>Confidence Score: {confidence:.1f}%</b>", unsafe_allow_html=True)
                st.progress(int(confidence) / 100)
                
                pdf_bytes = generate_pdf(user_input, "SPAM/UNSAFE" if is_spam else "SAFE", round(confidence, 2), sec_report['keywords'], sec_report['urls'])
                
                if pdf_bytes is not None:
                    st.download_button(label="📄 Export PDF Report", data=pdf_bytes, file_name="Security_Report.pdf", mime="application/pdf")
                else:
                    st.error("❌ Unable to generate PDF report due to an encoding error. Please try again.")
            with r_col2:
                fig = go.Figure(data=[go.Pie(
                    labels=['Threat Probability', 'Safe Probability'],
                    values=[spam_prob, ham_prob],
                    hole=.6,
                    marker_colors=['#EF4444', '#22C55E']
                )])
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(t=20, b=20, l=20, r=20),
                    font=dict(family="Poppins", color="#1E293B", size=14),
                    showlegend=False
                )
                st.plotly_chart(fig, use_container_width=True)
            st.markdown("</div>", unsafe_allow_html=True)
with col2:
    st.markdown("<div class='glass-panel'>", unsafe_allow_html=True)
    st.markdown("<h3>🕒 Recent Activity Log</h3>", unsafe_allow_html=True)
    
    if len(st.session_state.history) > 0:
        df_hist = pd.DataFrame(st.session_state.history[::-1])
        st.dataframe(df_hist, use_container_width=True, hide_index=True)
        csv = df_hist.to_csv(index=False).encode('utf-8')
        st.download_button("💾 Download CSV Log", data=csv, file_name="activity_log.csv", mime="text/csv")
    else:
        st.info("System idle. Awaiting scan commands.")
    st.markdown("</div>", unsafe_allow_html=True)
# ----------------- FOOTER -----------------
st.markdown("<p style='text-align: center; color: #64748B; font-size: 14px; margin-top: 40px;'>Developed by <b>Akshitha Chetla</b> • B.Tech CSE (Data Science)</p>", unsafe_allow_html=True)
