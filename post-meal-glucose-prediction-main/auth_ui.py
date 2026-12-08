import streamlit as st
import auth_db


def auth_css():
    st.markdown(
        """
        <style>
        /* ==========================================
           GLOBAL & STREAMLIT OVERRIDES
           ========================================== */
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800;900&display=swap');

        .stApp {
            background:
                radial-gradient(circle at 15% 15%, rgba(13, 148, 136, 0.12), transparent 40%),
                radial-gradient(circle at 85% 85%, rgba(14, 165, 233, 0.10), transparent 45%),
                #f8fafc !important;
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }

        [data-testid="stHeader"] {
            background: transparent !important;
        }

        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }

        /* Modern Elevated Card Container */
        .block-container {
            max-width: 470px !important;
            padding: 38px 32px !important;
            margin: 2rem auto !important;
            background: rgba(255, 255, 255, 0.98) !important;
            backdrop-filter: blur(16px) !important;
            border: 1px solid rgba(226, 232, 240, 0.9) !important;
            border-radius: 28px !important;
            box-shadow:
                0 25px 60px -15px rgba(15, 23, 42, 0.10),
                0 0 0 1px rgba(255, 255, 255, 0.8) !important;
        }

        /* ==========================================
           BRAND LOGO & HEADER STYLING
           ========================================== */
        .auth-logo-box {
            text-align: center;
            margin-bottom: 24px;
        }
        .auth-logo-icon {
            width: 64px;
            height: 64px;
            border-radius: 20px;
            background: linear-gradient(135deg, #0d9488 0%, #0f766e 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 2.2rem;
            margin: 0 auto 14px auto;
            box-shadow: 0 12px 24px -6px rgba(13, 148, 136, 0.35);
            animation: pulse-glow 3.5s infinite alternate ease-in-out;
        }
        @keyframes pulse-glow {
            0% { transform: scale(1); box-shadow: 0 12px 24px -6px rgba(13, 148, 136, 0.35); }
            100% { transform: scale(1.05); box-shadow: 0 18px 32px -4px rgba(13, 148, 136, 0.50); }
        }

        .brand-title {
            text-align: center;
            color: #0f172a;
            font-size: 2.1rem;
            font-weight: 900;
            letter-spacing: -0.6px;
            margin-top: 6px;
            margin-bottom: 6px;
        }

        .brand-subtitle-badge {
            display: inline-block;
            background: #f0fdfa;
            color: #0d9488;
            border: 1px solid #ccfbf1;
            padding: 4px 14px;
            border-radius: 20px;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 2px;
            text-transform: uppercase;
            margin-bottom: 8px;
        }

        .brand-description {
            text-align: center;
            color: #64748b;
            font-size: 0.9rem;
            line-height: 1.5;
            margin-top: 4px;
        }

        /* ==========================================
           FORM INPUTS & LABELS
           ========================================== */
        .stMarkdown p, label {
            color: #1e293b !important;
        }

        label {
            font-weight: 750 !important;
            font-size: 0.88rem !important;
            margin-bottom: 6px !important;
        }

        div[data-baseweb="input"] > div {
            background: #ffffff !important;
            border: 1.5px solid #cbd5e1 !important;
            border-radius: 14px !important;
            min-height: 48px !important;
            transition: all 0.2s ease !important;
            box-shadow: 0 2px 4px rgba(0,0,0,0.02) !important;
        }

        div[data-baseweb="input"] input {
            color: #0f172a !important;
            font-size: 0.95rem !important;
            font-weight: 600 !important;
            background: transparent !important;
        }

        div[data-baseweb="input"] input::placeholder {
            color: #94a3b8 !important;
            font-weight: 500 !important;
        }

        div[data-baseweb="input"] > div:focus-within {
            background: #ffffff !important;
            border-color: #0d9488 !important;
            box-shadow: 0 0 0 4px rgba(13, 148, 136, 0.14) !important;
        }

        /* Selectbox styling */
        div[data-baseweb="select"] > div {
            background: #ffffff !important;
            border: 1.5px solid #cbd5e1 !important;
            border-radius: 14px !important;
            min-height: 48px !important;
            color: #0f172a !important;
        }

        /* Checkbox styling */
        div[data-testid="stCheckbox"] label span {
            color: #475569 !important;
            font-size: 0.88rem !important;
            font-weight: 650 !important;
        }

        /* ==========================================
           BUTTON STYLING
           ========================================== */
        .btn-primary button {
            background: linear-gradient(135deg, #0f766e 0%, #0d9488 100%) !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 14px !important;
            min-height: 50px !important;
            font-weight: 800 !important;
            font-size: 0.98rem !important;
            letter-spacing: 0.3px !important;
            box-shadow: 0 10px 20px -5px rgba(13, 148, 136, 0.35) !important;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
            cursor: pointer !important;
            width: 100% !important;
        }

        .btn-primary button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 14px 25px -4px rgba(13, 148, 136, 0.45) !important;
            background: linear-gradient(135deg, #115e59 0%, #0f766e 100%) !important;
        }

        /* Secondary outline button */
        .btn-secondary button {
            background: #ffffff !important;
            color: #334155 !important;
            border: 1.5px solid #cbd5e1 !important;
            border-radius: 14px !important;
            min-height: 46px !important;
            font-weight: 750 !important;
            font-size: 0.9rem !important;
            transition: all 0.2s ease !important;
            cursor: pointer !important;
            width: 100% !important;
        }

        .btn-secondary button:hover {
            background: #f8fafc !important;
            border-color: #0d9488 !important;
            color: #0f766e !important;
            transform: translateY(-1px) !important;
        }

        /* Text Link button (e.g. Forgot Password) */
        .btn-link button {
            background: transparent !important;
            color: #0d9488 !important;
            border: none !important;
            font-weight: 750 !important;
            font-size: 0.85rem !important;
            padding: 0 !important;
            min-height: auto !important;
            text-align: right !important;
            cursor: pointer !important;
            width: auto !important;
            display: inline-block !important;
        }

        .btn-link button:hover {
            color: #0f766e !important;
            text-decoration: underline !important;
            background: transparent !important;
            transform: none !important;
            box-shadow: none !important;
        }

        /* ==========================================
           TRUST BADGES & FOOTER
           ========================================== */
        .trust-badge-container {
            display: flex;
            justify-content: center;
            gap: 16px;
            margin-top: 24px;
            padding-top: 18px;
            border-top: 1px solid #f1f5f9;
        }

        .trust-item {
            display: flex;
            align-items: center;
            gap: 6px;
            color: #64748b;
            font-size: 0.78rem;
            font-weight: 700;
        }

        /* Responsive Mobile Tweaks */
        @media (max-width: 640px) {
            .block-container { padding: 26px 20px !important; margin: 0.5rem auto !important; border-radius: 20px !important; }
            .brand-title { font-size: 1.8rem !important; }
            .trust-badge-container { flex-wrap: wrap; gap: 8px; }
        }
        </style>
        """,
        unsafe_allow_html=True
    )


def show_brand():
    st.markdown(
        """
        <div class="auth-logo-box">
            <div class="auth-logo-icon">🩸</div>
            <div class="brand-title">SmartGlucose AI</div>
            <div style="text-align:center;">
                <span class="brand-subtitle-badge">CLINICAL ML HEALTH PLATFORM</span>
            </div>
            <div class="brand-description">
                Intelligent post-meal blood glucose forecasting &amp; clinical nutrition analytics.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def login_page():
    auth_css()

    show_brand()

    st.markdown("<h3 style='margin-bottom: 4px; color: #0f172a; font-weight: 900; font-size: 1.4rem; letter-spacing:-0.3px;'>Sign In to Workspace</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 0.88rem; margin-bottom: 20px; line-height:1.5;'>Enter your registered email and password to access your workspace.</p>", unsafe_allow_html=True)

    email = st.text_input("Email Address", placeholder="name@example.com", key="login_email")
    password = st.text_input("Password", type="password", placeholder="Enter password", key="login_password")

    col_chk, col_forgot = st.columns([1, 1])
    with col_chk:
        st.checkbox("Remember me", value=True, key="chk_remember")
    with col_forgot:
        st.markdown('<div class="btn-link" style="text-align:right;">', unsafe_allow_html=True)
        if st.button("Forgot password?", key="btn_goto_forgot"):
            st.session_state.auth_page = "forgot"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    st.write("")

    st.markdown('<div class="btn-primary">', unsafe_allow_html=True)
    if st.button("Sign In to Workspace →", key="btn_do_login"):
        if not email.strip():
            st.error("Please enter your email address.")
        elif not password:
            st.error("Please enter your password.")
        else:
            success, result = auth_db.authenticate_user(email, password)
            if success:
                st.session_state.authenticated = True
                st.session_state.user_email = result["email"]
                st.session_state.user_name = result["full_name"]
                st.session_state.user_role = result["role"]
                st.toast(f"Welcome back, {result['full_name']}!", icon="✅")
                st.rerun()
            else:
                st.error("❌ Authentication Failed: Invalid email or password.")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<div style='text-align:center; color:#94a3b8; font-size:0.85rem; margin:20px 0 12px 0; font-weight:600;'>Don't have an account yet?</div>", unsafe_allow_html=True)

    st.markdown('<div class="btn-secondary">', unsafe_allow_html=True)
    if st.button("Create a New Account", key="btn_goto_register"):
        st.session_state.auth_page = "register"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(
        """
        <div class="trust-badge-container">
            <div class="trust-item">🔒 Encrypted PBKDF2</div>
            <div class="trust-item">🩸 SVR ML Engine</div>
            <div class="trust-item">🩺 Clinician Network</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def register_page():
    auth_css()

    show_brand()

    st.markdown("<h3 style='margin-bottom: 4px; color: #0f172a; font-weight: 900; font-size: 1.4rem; letter-spacing:-0.3px;'>Create Your Account</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 0.88rem; margin-bottom: 20px; line-height:1.5;'>Join SmartGlucose AI for continuous glucose prediction &amp; dietary tracking.</p>", unsafe_allow_html=True)

    name = st.text_input("Full Name", placeholder="e.g. Sarah Jenkins", key="register_name")
    email = st.text_input("Email Address", placeholder="you@example.com", key="register_email")
    
    password = st.text_input("Password", type="password", placeholder="At least 6 characters", key="register_password")
    confirm = st.text_input("Confirm Password", type="password", placeholder="Re-enter password", key="register_confirm")

    role = st.selectbox("Account Role", options=["Patient (Self-Monitoring)", "Clinician / Doctor"], key="register_role")

    st.write("")

    st.markdown('<div class="btn-primary">', unsafe_allow_html=True)
    if st.button("Create Account & Sign In →", key="btn_do_register"):
        if not name.strip():
            st.error("Please enter your full name.")
        elif not email.strip() or "@" not in email:
            st.error("Please enter a valid email address.")
        elif not password:
            st.error("Please create a password.")
        elif len(password) < 6:
            st.error("Password must be at least 6 characters long.")
        elif password != confirm:
            st.error("Passwords do not match. Please check again.")
        else:
            user_role = "patient" if "Patient" in role else "clinician"
            success, msg = auth_db.register_user(name, email, password, role=user_role)
            if success:
                authed, user_info = auth_db.authenticate_user(email, password)
                if authed:
                    st.session_state.authenticated = True
                    st.session_state.user_email = user_info["email"]
                    st.session_state.user_name = user_info["full_name"]
                    st.session_state.user_role = user_info["role"]
                    st.toast("Account created successfully! Welcome to SmartGlucose AI.", icon="🎉")
                    st.rerun()
                else:
                    st.success("Account created! Please sign in.")
                    st.session_state.auth_page = "login"
                    st.rerun()
            else:
                st.error(f"❌ Registration Failed: {msg}")
    st.markdown('</div>', unsafe_allow_html=True)

    st.write("")

    st.markdown('<div class="btn-secondary">', unsafe_allow_html=True)
    if st.button("← Back to Sign In", key="btn_reg_back_login"):
        st.session_state.auth_page = "login"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)


def forgot_password_page():
    auth_css()

    show_brand()

    st.markdown("<h3 style='margin-bottom: 4px; color: #0f172a; font-weight: 900; font-size: 1.4rem; letter-spacing:-0.3px;'>Reset Account Password</h3>", unsafe_allow_html=True)
    st.markdown("<p style='color: #64748b; font-size: 0.88rem; margin-bottom: 20px; line-height:1.5;'>Enter your registered email address and choose a new password.</p>", unsafe_allow_html=True)

    email = st.text_input("Registered Email Address", placeholder="you@example.com", key="reset_email")
    new_pwd = st.text_input("New Password", type="password", placeholder="At least 6 characters", key="reset_new_pwd")
    confirm_pwd = st.text_input("Confirm New Password", type="password", placeholder="Re-enter new password", key="reset_confirm_pwd")

    st.write("")

    st.markdown('<div class="btn-primary">', unsafe_allow_html=True)
    if st.button("Reset Password →", key="btn_do_reset"):
        if not email.strip():
            st.error("Please enter your registered email address.")
        elif not new_pwd:
            st.error("Please enter a new password.")
        elif len(new_pwd) < 6:
            st.error("New password must be at least 6 characters long.")
        elif new_pwd != confirm_pwd:
            st.error("Passwords do not match.")
        else:
            success, msg = auth_db.reset_password(email, new_pwd)
            if success:
                st.success("✅ Password updated successfully! Please sign in with your new password.")
                st.session_state.auth_page = "login"
                st.rerun()
            else:
                st.error(f"❌ Password Reset Failed: {msg}")
    st.markdown('</div>', unsafe_allow_html=True)

    st.write("")

    st.markdown('<div class="btn-secondary">', unsafe_allow_html=True)
    if st.button("← Back to Sign In", key="btn_reset_back_login"):
        st.session_state.auth_page = "login"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)


def authentication_screen():
    if "auth_page" not in st.session_state:
        st.session_state.auth_page = "login"

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if st.session_state.authenticated:
        return True

    if st.session_state.auth_page == "login":
        login_page()
    elif st.session_state.auth_page == "register":
        register_page()
    elif st.session_state.auth_page == "forgot":
        forgot_password_page()
    else:
        login_page()

    return False