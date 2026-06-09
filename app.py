import os
import json
import streamlit as st
from PIL import Image

# ── Project imports ──────────────────────────────────────────────────────────
from database.db import init_db
from database.models import (
    save_image, update_image_status,
    save_classification, save_features, save_output,
    get_recent_images, get_stats, get_active_model,
    create_user, authenticate_user, reset_password
)
from pipeline.validator import validate
from pipeline.preprocessor import preprocess
from pipeline.classifier import classify
from pipeline.feature_extractor import extract
from pipeline.output_generator import generate, to_json, to_csv

# ── One-time DB setup ─────────────────────────────────────────────────────────
init_db()

UPLOAD_DIR = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PIAFE-AI",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] { 
    font-family: 'Inter', sans-serif; 
}

/* Premium Animated Background */
.stApp {
    background: linear-gradient(-45deg, #0f172a, #1e1b4b, #312e81, #1e1b4b);
    background-size: 400% 400%;
    animation: gradientBG 15s ease infinite;
    color: #f8fafc;
}

@keyframes gradientBG {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

h1, h2, h3, h4, h5, h6 {
    font-family: 'Outfit', sans-serif !important;
    color: #ffffff !important;
}

p, span, div, label {
    color: #e2e8f0;
}

.main .block-container { 
    padding-top: 3rem; 
    max-width: 1200px; 
}

/* Glassmorphism Forms & Cards */
[data-testid="stForm"], .metric-card, .meta-card, .feat-card {
    background: rgba(255, 255, 255, 0.05) !important;
    backdrop-filter: blur(20px) !important;
    -webkit-backdrop-filter: blur(20px) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    border-radius: 24px !important;
    box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5) !important;
    padding: 2rem !important;
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}

[data-testid="stForm"]:hover, .metric-card:hover, .feat-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 30px 60px -15px rgba(0, 0, 0, 0.6) !important;
    border: 1px solid rgba(255, 255, 255, 0.2) !important;
}

/* Primary Buttons */
.stButton>button {
    background: linear-gradient(135deg, #6366f1 0%, #a855f7 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 14px !important;
    padding: 0.75rem 2rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.5px !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 10px 20px -10px rgba(168, 85, 247, 0.5) !important;
}

.stButton>button:hover {
    transform: translateY(-2px) scale(1.02) !important;
    box-shadow: 0 15px 25px -10px rgba(168, 85, 247, 0.7) !important;
    background: linear-gradient(135deg, #4f46e5 0%, #9333ea 100%) !important;
}

/* Inputs */
.stTextInput [data-baseweb="input"] {
    border-radius: 12px !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    background: rgba(0, 0, 0, 0.2) !important;
    transition: all 0.3s ease !important;
}
.stTextInput [data-baseweb="input"]:focus-within {
    border-color: #a855f7 !important;
    box-shadow: 0 0 0 3px rgba(168, 85, 247, 0.25) !important;
    background: rgba(0, 0, 0, 0.4) !important;
}
.stTextInput [data-baseweb="input"] input {
    color: #ffffff !important;
    background: transparent !important;
    padding: 0.75rem 1rem !important;
    -webkit-text-fill-color: #ffffff !important;
}
/* Stop browser autofill from painting inputs white/yellow */
.stTextInput input:-webkit-autofill,
.stTextInput input:-webkit-autofill:hover,
.stTextInput input:-webkit-autofill:focus,
.stTextInput input:-webkit-autofill:active {
    -webkit-text-fill-color: #ffffff !important;
    -webkit-box-shadow: 0 0 0 1000px rgba(0, 0, 0, 0.2) inset !important;
    box-shadow: 0 0 0 1000px rgba(0, 0, 0, 0.2) inset !important;
    caret-color: #ffffff !important;
    transition: background-color 9999s ease-in-out 0s !important;
}
/* Keep the password reveal (eye) button on the same dark glass background */
.stTextInput [data-baseweb="input"] button {
    background: transparent !important;
    color: #94a3b8 !important;
}
.stTextInput [data-baseweb="input"] > div {
    background: transparent !important;
    color: #94a3b8 !important;
}
div[data-testid="InputInstructions"] {
    display: none !important;
}

/* Tabs Customization */
[data-testid="stTabs"] button {
    background-color: transparent !important;
    border: none !important;
    color: #94a3b8 !important;
    font-size: 1rem !important;
    font-weight: 500 !important;
    padding: 1rem 1.5rem !important;
}
[data-testid="stTabs"] button[aria-selected="true"] {
    color: #ffffff !important;
    font-weight: 700 !important;
    border-bottom: 3px solid #a855f7 !important;
}

/* Login Logo */
.login-logo {
    text-align: center; 
    margin-bottom: 2.5rem; 
    margin-top: 5vh;
    animation: fadeInDown 0.8s cubic-bezier(0.4, 0, 0.2, 1);
}
.login-logo h2 {
    font-size: 4rem; 
    font-weight: 800; 
    background: linear-gradient(to right, #a855f7, #6366f1, #3b82f6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
    letter-spacing: -1.5px;
}
.login-logo p {
    font-size: 1.1rem; 
    color: #cbd5e1; 
    margin: 12px 0 0;
    font-weight: 300;
}

/* Dashboard Elements */
.hero {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(20px);
    border: 1px solid rgba(255, 255, 255, 0.1);
    border-radius: 24px; 
    padding: 3rem; 
    margin-bottom: 2rem; 
    box-shadow: 0 20px 40px -10px rgba(0, 0, 0, 0.4);
    text-align: center;
    position: relative;
    overflow: hidden;
}
.hero::before {
    content: ''; position: absolute; top: 0; left: -100%; width: 50%; height: 100%;
    background: linear-gradient(to right, transparent, rgba(255,255,255,0.1), transparent);
    transform: skewX(-20deg); animation: shine 6s infinite;
}
.hero h2 { font-size: 2.8rem; margin: 0 0 10px 0; color: #ffffff;}
.hero p  { font-size: 1.2rem; color: #cbd5e1; margin: 0; }

.metric-num { font-size: 3rem; font-weight: 800; color: #a855f7; font-family: 'Outfit'; }
.metric-lbl { font-size: 0.85rem; color: #94a3b8; font-weight: 600; text-transform: uppercase; letter-spacing: 0.15em; }

.meta-row { display: flex; justify-content: space-between; padding: 12px 0; border-bottom: 1px solid rgba(255,255,255,0.05); }
.meta-key { color: #94a3b8; font-weight: 500; }
.meta-val { color: #f8fafc; font-weight: 600; }

.room-badge {
    display: inline-block; 
    background: linear-gradient(135deg, #a855f7, #6366f1);
    color: #fff !important; padding: 10px 28px; border-radius: 30px;
    font-size: 1rem; font-weight: 700; letter-spacing: 0.05em;
    box-shadow: 0 10px 20px -10px rgba(168, 85, 247, 0.5);
    margin-bottom: 1rem;
}

.conf-big { font-size: 4rem; font-weight: 800; color: #ffffff; line-height: 1; margin: 8px 0; font-family: 'Outfit';}
.conf-lbl { color: #94a3b8; font-size: 0.85rem; }

.feat-title { font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.1em; color: #94a3b8; margin-bottom: 4px; }
.feat-val { color: #ffffff !important; font-size: 1.3rem; font-weight: 700;}
.feat-conf.good { color: #4ade80 !important; font-size: 0.85rem; font-weight: 600; margin-top: 4px;}
.feat-conf.warn { color: #fbbf24 !important; font-size: 0.85rem; font-weight: 600; margin-top: 4px;}
.warn-badge { background: rgba(245, 158, 11, 0.2); color: #fcd34d; border: 1px solid rgba(245, 158, 11, 0.4); font-size: 0.75rem; font-weight: 700; padding: 4px 12px; border-radius: 12px; margin-top: 8px; display: inline-block;}

.section-hdr { color: #ffffff; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 1rem; margin-bottom: 2rem; font-size: 1.4rem; font-family: 'Outfit';}
.step-done { color: #4ade80; font-weight: 600; display: flex; align-items: center; gap: 8px;}
.step-run  { color: #60a5fa; font-weight: 600; display: flex; align-items: center; gap: 8px;}
.step-err  { color: #f87171; font-weight: 600; display: flex; align-items: center; gap: 8px;}

.score-label { font-size: 0.9rem; min-width: 120px; color: #94a3b8; font-weight: 500; }
.score-label.active { color: #a855f7; font-weight: 700; }

/* Sidebar Premium styling */
[data-testid="stSidebar"] {
    background: rgba(15, 23, 42, 0.6) !important;
    backdrop-filter: blur(20px) !important;
    border-right: 1px solid rgba(255,255,255,0.05) !important;
}
/* Kill the default whitish top bars (app header + sidebar header) */
[data-testid="stHeader"],
[data-testid="stSidebarHeader"],
[data-testid="stSidebarNav"] {
    background: transparent !important;
}
[data-testid="stSidebarCollapseButton"] svg,
[data-testid="stSidebarHeader"] svg {
    color: #94a3b8 !important;
    fill: #94a3b8 !important;
}
.sidebar-brand {
    background: transparent;
    border-bottom: 1px solid rgba(255,255,255,0.05);
    padding: 2rem 1rem;
    text-align: center;
}
.sidebar-brand h3 { 
    background: linear-gradient(to right, #a855f7, #6366f1);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 1.8rem;
    margin: 0;
}
.model-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.05);
    border-radius: 16px;
    padding: 1.5rem;
    margin-top: 1.5rem;
}
.mi-label { font-size: 0.7rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.1em; color: #94a3b8; }
.mi-value { color: #ffffff; font-size: 1.1rem; font-weight: 600; margin-top: 4px;}

/* Animations */
@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-30px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes shine {
    0% { left: -100%; }
    20% { left: 200%; }
    100% { left: 200%; }
}

/* Fix Streamlit specifics */
.stMarkdown p { color: #cbd5e1; }
.stProgress > div > div > div > div { background-color: #a855f7 !important; }
div[data-baseweb="tab-list"] { gap: 10px; flex-wrap: wrap; }
div[data-baseweb="tab"] { background: transparent !important; }
div[data-testid="stTabs"] [data-baseweb="tab-list"] > div[role="presentation"],
div[data-testid="stTabs"] [data-baseweb="tab-list"] button:not([role="tab"]) { display: none !important; background: transparent !important; }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════ #
#  LOGIN GATE
# ═══════════════════════════════════════════════════════════════════════════ #

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None

if not st.session_state.authenticated:
    # Hide sidebar on login page
    st.markdown("<style>[data-testid='stSidebar']{display:none}</style>", unsafe_allow_html=True)

    col_l, col_c, col_r = st.columns([1, 1.5, 1])
    with col_c:
        st.markdown("""
        <div class="login-logo">
            <h2>PIAFE-AI</h2>
            <p>Property Image Analysis and Feature Extraction</p>
            <p style="margin-top:2px">ICT802 Capstone · Tech Adaptive · VIT</p>
        </div>
        """, unsafe_allow_html=True)

        tab_login, tab_signup, tab_forgot = st.tabs(["Sign In", "Sign Up", "Forgot Password"])
        
        with tab_login:
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter username")
                password = st.text_input("Password", type="password", placeholder="Enter password")
                submitted = st.form_submit_button("Sign In", use_container_width=True, type="primary")

                if submitted:
                    with st.spinner("Signing in... Please wait."):
                        success, user_id = authenticate_user(username, password)
                    if success:
                        st.session_state.authenticated = True
                        st.session_state.user_id = user_id
                        st.session_state.username = username
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")
                        
        with tab_signup:
            with st.form("signup_form"):
                new_username = st.text_input("Choose Username", placeholder="Enter username")
                new_password = st.text_input("Choose Password", type="password", placeholder="Enter password")
                security_answer = st.text_input("Security Answer (for password reset)", placeholder="What is your favorite pet's name?")
                submitted_up = st.form_submit_button("Sign Up", use_container_width=True, type="primary")
                
                if submitted_up:
                    if not new_username or not new_password or not security_answer:
                        st.error("Please fill all fields.")
                    else:
                        with st.spinner("Creating your account..."):
                            success, msg = create_user(new_username, new_password, security_answer)
                        if success:
                            st.success(msg + " You can now sign in.")
                        else:
                            st.error(msg)
                            
        with tab_forgot:
            with st.form("forgot_form"):
                fg_username = st.text_input("Username", placeholder="Enter username")
                fg_security_answer = st.text_input("Security Answer", placeholder="What is your favorite pet's name?")
                fg_new_password = st.text_input("New Password", type="password", placeholder="Enter new password")
                submitted_fg = st.form_submit_button("Reset Password", use_container_width=True, type="primary")
                
                if submitted_fg:
                    if not fg_username or not fg_security_answer or not fg_new_password:
                        st.error("Please fill all fields.")
                    else:
                        with st.spinner("Resetting password..."):
                            success, msg = reset_password(fg_username, fg_security_answer, fg_new_password)
                        if success:
                            st.success(msg)
                        else:
                            st.error(msg)
    st.stop()


# ═══════════════════════════════════════════════════════════════════════════ #
#  SIDEBAR (shown only after login)
# ═══════════════════════════════════════════════════════════════════════════ #

with st.sidebar:
    st.markdown("""
    <div class="sidebar-brand">
        <h3>PIAFE-AI</h3>
        <p>ICT802 Capstone · Tech Adaptive · VIT</p>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio("Navigation", ["Analyze Image", "Dashboard"], label_visibility="collapsed")
    st.divider()

    model = get_active_model()
    st.markdown(f"""
    <div class="model-card">
        <div class="mi-label">Processing Version</div>
        <div class="mi-value">{model.get('version_number','v1.0.0')}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="model-card">
        <div class="mi-label">Logged In As</div>
        <div class="mi-value">{st.session_state.username}</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    if st.button("Sign Out", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.user_id = None
        st.session_state.username = None
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════════ #
#  PAGE 1 — Analyze Image
# ═══════════════════════════════════════════════════════════════════════════ #

if "Analyze Image" in page:

    st.markdown("""
    <div class="hero">
        <h2>Property Image Analysis</h2>
        <p>Upload a property image to analyse the room type and extract visual features.</p>
    </div>
    """, unsafe_allow_html=True)

    uploaded_file = st.file_uploader(
        "Upload a property image",
        type=["jpg", "jpeg", "png", "webp", "tiff"],
        help="Minimum 50x50 pixels. JPG, PNG, WEBP, TIFF accepted.",
    )

    if not uploaded_file:
        st.info("Upload a property image above to begin analysis.")
        st.stop()

    ext = os.path.splitext(uploaded_file.name)[1]
    tmp_path = os.path.join(UPLOAD_DIR, uploaded_file.name)
    with open(tmp_path, "wb") as f:
        f.write(uploaded_file.read())

    col_img, col_meta = st.columns([1, 1])
    with col_img:
        st.image(tmp_path, caption=uploaded_file.name, use_column_width=True)

    st.divider()
    run = st.button("Run Analysis Pipeline", type="primary", use_container_width=True)

    if not run:
        st.stop()

    # ── Pipeline ──────────────────────────────────────────────────────────────
    st.markdown('<div class="section-hdr">Pipeline Progress</div>', unsafe_allow_html=True)
    prog = st.progress(0)
    log  = st.empty()

    def log_msg(msg, kind="run"):
        css = {"run": "step-run", "done": "step-done", "err": "step-err"}.get(kind, "step-run")
        log.markdown(f'<span class="{css}">{msg}</span>', unsafe_allow_html=True)

    # Stage 1
    log_msg("Stage 1: Validating image…")
    ok, msg, meta = validate(tmp_path)
    if not ok:
        log_msg(f"Validation failed: {msg}", "err")
        st.error(msg)
        st.stop()
    prog.progress(20)
    log_msg(f"Stage 1 complete — {meta['width']}x{meta['height']}px {meta['format']}", "done")

    with col_meta:
        st.markdown(f"""
        <div class="meta-card">
            <div style="font-weight:700; font-size:0.88rem; margin-bottom:8px;">Image Metadata</div>
            <div class="meta-row"><span class="meta-key">Format</span><span class="meta-val">{meta['format']}</span></div>
            <div class="meta-row"><span class="meta-key">Resolution</span><span class="meta-val">{meta['width']} x {meta['height']} px</span></div>
            <div class="meta-row"><span class="meta-key">File Size</span><span class="meta-val">{meta['file_size_kb']} KB</span></div>
            <div class="meta-row"><span class="meta-key">Colour Mode</span><span class="meta-val">{meta['mode']}</span></div>
        </div>
        """, unsafe_allow_html=True)

    # Stage 2
    log_msg("Stage 2: Pre-processing image…")
    image_id = save_image(tmp_path, meta["format"], meta["width"], meta["height"], st.session_state.user_id)
    update_image_status(image_id, "processing")
    array, pil_224 = preprocess(tmp_path)
    prog.progress(40)
    log_msg("Stage 2 complete — resized, normalised, brightness corrected.", "done")

    # Stage 3
    log_msg("Stage 3: Processing room classification…")
    with st.spinner("Processing image, this may take a moment…"):
        classification = classify(array)
        
    if classification["room_type"] == "Not a Home":
        log_msg("Stage 3 failed — Image is not a home environment.", "err")
        st.error("This image does not appear to be a home environment. Analysis aborted.")
        update_image_status(image_id, "failed")
        st.stop()

    prog.progress(65)
    log_msg(f"Stage 3 complete — {classification['room_type']} ({classification['confidence']*100:.1f}% confidence)", "done")
    save_classification(image_id, classification["room_type"], classification["confidence"], classification["all_scores"])

    # Stage 4
    log_msg("Stage 4: Extracting visual features…")
    features = extract(pil_224)
    prog.progress(85)
    log_msg("Stage 4 complete — flooring, lighting, windows, condition detected.", "done")
    save_features(image_id, features)

    # Stage 5
    log_msg("Stage 5: Generating structured output files…")
    result = generate(image_id, uploaded_file.name, classification, features)
    json_path = to_json(result, image_id)
    csv_path  = to_csv(result, image_id)
    save_output(image_id, "JSON", json_path)
    save_output(image_id, "CSV",  csv_path)
    update_image_status(image_id, "complete")
    prog.progress(100)
    log_msg("Stage 5 complete — JSON + CSV files ready for download.", "done")

    # ── Results ───────────────────────────────────────────────────────────────
    st.divider()
    st.markdown('<div class="section-hdr">Analysis Results</div>', unsafe_allow_html=True)

    room = classification["room_type"]
    conf = classification["confidence"]
    c1, c2 = st.columns([1, 1])

    with c1:
        st.markdown("#### Room Classification")
        st.markdown(
            f'<div class="room-badge">{room}</div>'
            f'<div class="conf-big">{conf*100:.1f}%</div>'
            f'<div class="conf-lbl">Classification confidence</div>',
            unsafe_allow_html=True,
        )
        if conf < 0.60:
            st.warning("Confidence below 60% — manual review recommended.")

        st.markdown("**All room scores**")
        for label, score in sorted(classification["all_scores"].items(), key=lambda x: -x[1]):
            is_top = label == room
            cls = "score-label active" if is_top else "score-label"
            st.markdown(f'<span class="{cls}">{label}</span>', unsafe_allow_html=True)
            st.progress(score, text=f"{int(score*100)}%")

    with c2:
        st.markdown("#### Visual Features")
        feat_items = [
            ("Flooring Type",      features["flooring"],  ),
            ("Lighting Quality",   features["lighting"],  ),
            ("Window Presence",    features["window"],    ),
            ("Property Condition", features["condition"], ),
        ]
        for label, feat in feat_items:
            conf_f = feat["confidence"]
            warn = conf_f < 0.70
            ccls = "feat-conf warn" if warn else "feat-conf good"
            whtml = '<div class="warn-badge">Review recommended</div>' if warn else ""
            st.markdown(
                f'<div class="feat-card">'
                f'<div class="feat-title">{label}</div>'
                f'<div class="feat-val">{feat["value"]}</div>'
                f'<div class="{ccls}">{conf_f*100:.1f}% confidence</div>'
                f'{whtml}</div>',
                unsafe_allow_html=True,
            )

    # ── Export ────────────────────────────────────────────────────────────────
    st.divider()
    st.markdown('<div class="section-hdr">Export Structured Output</div>', unsafe_allow_html=True)

    tab_json, tab_csv = st.tabs(["JSON", "CSV"])
    with tab_json:
        st.code(json.dumps(result, indent=2), language="json")
        with open(json_path, "rb") as f:
            st.download_button("Download JSON", f, file_name=f"piafe_{image_id}.json", mime="application/json")
    with tab_csv:
        import pandas as pd
        flat = {
            "image_id": result["image_id"], "file_name": result["file_name"],
            "analysed_at": result["analysed_at"], "room_type": result["room_type"],
            "room_confidence": result["room_confidence"],
            **{f"score_{k.lower().replace(' ','_')}": v for k, v in result["all_room_scores"].items()},
            "flooring_type": result["features"]["flooring_type"],
            "flooring_conf": result["features"]["flooring_conf"],
            "lighting_quality": result["features"]["lighting_quality"],
            "lighting_conf": result["features"]["lighting_conf"],
            "window_present": result["features"]["window_present"],
            "window_conf": result["features"]["window_conf"],
            "property_condition": result["features"]["property_condition"],
            "condition_conf": result["features"]["condition_conf"],
        }
        st.dataframe(pd.DataFrame([flat]), use_container_width=True)
        with open(csv_path, "rb") as f:
            st.download_button("Download CSV", f, file_name=f"piafe_{image_id}.csv", mime="text/csv")


# ═══════════════════════════════════════════════════════════════════════════ #
#  PAGE 2 — Dashboard
# ═══════════════════════════════════════════════════════════════════════════ #

elif "Dashboard" in page:
    import pandas as pd

    st.markdown("""
    <div class="hero">
        <h2>System Dashboard</h2>
        <p>Overview of all analyses completed in this session.</p>
    </div>
    """, unsafe_allow_html=True)

    stats = get_stats(st.session_state.user_id)
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f'<div class="metric-card"><div class="metric-num">{stats["total_images"]}</div><div class="metric-lbl">Images Processed</div></div>', unsafe_allow_html=True)
    with m2:
        st.markdown(f'<div class="metric-card"><div class="metric-num">{stats["avg_confidence"]}%</div><div class="metric-lbl">Avg Confidence</div></div>', unsafe_allow_html=True)
    with m3:
        st.markdown(f'<div class="metric-card"><div class="metric-num">{stats["total_outputs"]}</div><div class="metric-lbl">Output Files</div></div>', unsafe_allow_html=True)
    with m4:
        model = get_active_model()
        st.markdown(f'<div class="metric-card"><div class="metric-num" style="font-size:1.3rem">{model.get("version_number","v1.0.0")}</div><div class="metric-lbl">Version</div></div>', unsafe_allow_html=True)

    st.divider()
    col_chart, col_model = st.columns([1, 1])

    with col_chart:
        st.markdown('<div class="section-hdr">Room Type Distribution</div>', unsafe_allow_html=True)
        dist = stats.get("room_distribution", {})
        if dist:
            df_dist = pd.DataFrame(list(dist.items()), columns=["Room Type", "Count"]).sort_values("Count", ascending=False)
            st.bar_chart(df_dist.set_index("Room Type"), color="#a855f7")
        else:
            st.info("No analyses yet. Upload an image to get started.")

    with col_model:
        st.markdown('<div class="section-hdr">Processing Configuration</div>', unsafe_allow_html=True)
        m = get_active_model()
        st.markdown(f"""
        <div class="meta-card">
            <div class="meta-row"><span class="meta-key">Version</span><span class="meta-val">{m.get('version_number','v1.0.0')}</span></div>
        </div>
        """, unsafe_allow_html=True)

    st.divider()
    st.markdown('<div class="section-hdr">Recent Analyses</div>', unsafe_allow_html=True)
    rows = get_recent_images(st.session_state.user_id, 20)
    if rows:
        df = pd.DataFrame(rows)
        keep = ["image_id", "file_path", "file_format", "width", "height",
                "status", "room_type", "confidence_score",
                "flooring_type", "lighting_quality", "window_present", "property_condition"]
        df = df[[c for c in keep if c in df.columns]]
        df["file_path"] = df["file_path"].apply(os.path.basename)
        if "confidence_score" in df.columns:
            df["confidence_score"] = df["confidence_score"].apply(lambda x: f"{x*100:.1f}%" if x else "—")
        df.columns = [c.replace("_", " ").title() for c in df.columns]
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No images have been processed yet.")
