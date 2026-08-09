import streamlit as st
import datetime
import io
import textwrap
from fpdf import FPDF

# Import backend modules
import db
import utils

# Page Configuration
st.set_page_config(page_title="AI Resume Analyzer", page_icon="🎯", layout="wide")


def render_theme_css(theme):
    if theme == "Dark":
        return """
        <style>
        body {
            background: #0f172a;
            color: #e2e8f0;
        }
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #111827, #1f2937);
            color: #f8fafc;
        }
        .stButton>button, .stDownloadButton>button {
            border-radius: 999px !important;
            background: linear-gradient(90deg, #6366f1, #2563eb) !important;
            color: #ffffff !important;
            border: none !important;
            box-shadow: 0 12px 30px rgba(59, 130, 246, 0.22);
        }
        .badge-tech { background-color: #1e293b; color: #93c5fd; padding: 6px 12px; border-radius: 999px; font-weight: 700; display: inline-block; margin: 4px 4px 4px 0; border: 1px solid #60a5fa; }
        .badge-soft { background-color: #111827; color: #d8b4fe; padding: 6px 12px; border-radius: 999px; font-weight: 700; display: inline-block; margin: 4px 4px 4px 0; border: 1px solid #c4b5fd; }
        .badge-missing { background-color: #7f1d1d; color: #fee2e2; padding: 6px 12px; border-radius: 999px; font-weight: 700; display: inline-block; margin: 4px 4px 4px 0; border: 1px solid #fca5a5; }
        .section-box { background: #111827; border: 1px solid rgba(148, 163, 184, 0.18); border-radius: 24px; padding: 24px; margin-bottom: 24px; box-shadow: 0 20px 50px rgba(15, 23, 42, 0.20); }
        .section-box-title { font-size: 20px; font-weight: 700; margin-bottom: 14px; color: #f8fafc; }
        .section-box-text { color: #cbd5e1; line-height: 1.75; }
        .hero-banner { background: linear-gradient(135deg, #4f46e5 0%, #1e3a8a 100%); border-radius: 28px; padding: 32px; color: #ffffff; margin-bottom: 28px; box-shadow: 0 30px 65px rgba(59, 130, 246, 0.20); }
        .hero-banner h1 { margin: 0 0 10px 0; font-size: 2.6rem; line-height: 1.05; }
        .hero-banner p { margin: 0; color: rgba(255,255,255,0.92); font-size: 1.05rem; }
        .metric-card { background: #1e293b; border-radius: 20px; padding: 22px; border: 1px solid #334155; box-shadow: 0 18px 35px rgba(15, 23, 42, 0.18); }
        .metric-card-title { color: #f8fafc; font-weight: 700; margin-bottom: 10px; }
        .metric-card-value { font-size: 2rem; font-weight: 800; color: #93c5fd; }
        .metric-card-subtitle { color: #cbd5e1; margin-top: 8px; }
        .custom-sidebar-title { color: #f8fafc; font-size: 1.2rem; font-weight: 700; margin-bottom: 0.5rem; }
        .custom-sidebar-caption { color: #cbd5e1; font-size: 0.95rem; }
        .report-pill { display: inline-block; padding: 8px 14px; border-radius: 999px; background: #0ea5e9; color: #ffffff; font-weight: 700; margin-top: 10px; }
        </style>
        """
    return """
    <style>
    body {
        background: linear-gradient(180deg, #eef2ff 0%, #ffffff 100%);
    }
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e293b, #273449);
        color: #f8fafc;
    }
    .stButton>button, .stDownloadButton>button {
        border-radius: 999px !important;
        background: linear-gradient(90deg, #4f46e5, #3b82f6) !important;
        color: #ffffff !important;
        border: none !important;
        box-shadow: 0 12px 30px rgba(59, 130, 246, 0.22);
    }
    .badge-tech { background-color: #dbeafe; color: #1d4ed8; padding: 6px 12px; border-radius: 999px; font-weight: 700; display: inline-block; margin: 4px 4px 4px 0; border: 1px solid #bfdbfe; }
    .badge-soft { background-color: #ede9fe; color: #7c3aed; padding: 6px 12px; border-radius: 999px; font-weight: 700; display: inline-block; margin: 4px 4px 4px 0; border: 1px solid #ddd6fe; }
    .badge-missing { background-color: #fee2e2; color: #b91c1c; padding: 6px 12px; border-radius: 999px; font-weight: 700; display: inline-block; margin: 4px 4px 4px 0; border: 1px solid #fecaca; }
    .section-box { background: #ffffff; border: 1px solid rgba(148, 163, 184, 0.16); border-radius: 24px; padding: 24px; margin-bottom: 24px; box-shadow: 0 20px 50px rgba(15, 23, 42, 0.08); }
    .section-box-title { font-size: 20px; font-weight: 700; margin-bottom: 14px; color: #0f172a; }
    .section-box-text { color: #334155; line-height: 1.75; }
    .hero-banner { background: linear-gradient(135deg, #4f46e5 0%, #2563eb 100%); border-radius: 28px; padding: 32px; color: #ffffff; margin-bottom: 28px; box-shadow: 0 30px 65px rgba(59, 130, 246, 0.16); }
    .hero-banner h1 { margin: 0 0 10px 0; font-size: 2.6rem; line-height: 1.05; }
    .hero-banner p { margin: 0; color: rgba(255,255,255,0.92); font-size: 1.05rem; }
    .metric-card { background: #eef2ff; border-radius: 20px; padding: 22px; border: 1px solid #c7d2fe; box-shadow: 0 18px 35px rgba(59, 130, 246, 0.08); }
    .metric-card-title { color: #1e293b; font-weight: 700; margin-bottom: 10px; }
    .metric-card-value { font-size: 2rem; font-weight: 800; color: #1d4ed8; }
    .metric-card-subtitle { color: #475569; margin-top: 8px; }
    .custom-sidebar-title { color: #f8fafc; font-size: 1.2rem; font-weight: 700; margin-bottom: 0.5rem; }
    .custom-sidebar-caption { color: #cbd5e1; font-size: 0.95rem; }
    .report-pill { display: inline-block; padding: 8px 14px; border-radius: 999px; background: #e0f2fe; color: #0369a1; font-weight: 700; margin-top: 10px; }
    </style>
    """


def get_selected_theme():
    if st.session_state.get('logged_in'):
        return st.session_state.get('theme_choice', st.session_state.get('user_info', {}).get('theme', 'Light'))
    return 'Light'

selected_theme = get_selected_theme()
st.markdown(render_theme_css(selected_theme), unsafe_allow_html=True)


def create_download_report(analysis, job_description):
    lines = [
        "AI Resume Analyzer Report",
        "-------------------------",
        f"Timestamp: {datetime.datetime.now().isoformat()}",
        "",
        "Job Description Keywords:",
        ", ".join(analysis['keywords']),
        "",
        "Overall ATS Score:",
        f"{analysis['overall_score']}%",
        "",
        "Score Breakdown:",
        f"- Skills: {analysis['score_breakdown']['skills']}%",
        f"- Keywords: {analysis['score_breakdown']['keywords']}%",
        f"- Completeness: {analysis['score_breakdown']['completeness']}%",
        "",
        "Resume Summary:",
        analysis['summary'],
        "",
        "Technical Skills Found:",
        ", ".join(analysis['resume_tech']) if analysis['resume_tech'] else "None",
        "",
        "Soft Skills Found:",
        ", ".join(analysis['resume_soft']) if analysis['resume_soft'] else "None",
        "",
        "Missing Keywords:",
        ", ".join(analysis['missing_tech'] + analysis['missing_soft']) if analysis['missing_tech'] or analysis['missing_soft'] else "None",
        "",
        "Recommendations:",
    ]
    if analysis['recommendations']:
        lines.extend([f"- {rec}" for rec in analysis['recommendations']])
    else:
        lines.append("- None")
    lines.append("")
    lines.append("Job Description Provided:")
    lines.append(job_description)
    return "\n".join(lines)


def sanitize_text(text):
    return text.encode('latin-1', 'replace').decode('latin-1')


def create_pdf_report(analysis, job_description):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.set_font("Arial", "B", 14)
    pdf.cell(0, 10, "AI Resume Analyzer Report", ln=True)
    pdf.set_font("Arial", size=11)
    pdf.ln(2)

    def add_section(title, content_lines):
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 8, sanitize_text(title), ln=True)
        pdf.set_font("Arial", size=10)
        for line in content_lines:
            sanitized_line = sanitize_text(line)
            wrapped_lines = textwrap.wrap(sanitized_line, width=90, break_long_words=True, break_on_hyphens=False)
            if not wrapped_lines:
                wrapped_lines = [sanitized_line]
            for wrapped_line in wrapped_lines:
                pdf.multi_cell(180, 6, wrapped_line)
        pdf.ln(2)

    add_section("Timestamp:", [datetime.datetime.now().isoformat()])
    add_section("Job Description Keywords:", [", ".join(analysis['keywords'])])
    add_section("Overall ATS Score:", [f"{analysis['overall_score']}%"])
    add_section("Score Breakdown:", [
        f"Skills: {analysis['score_breakdown']['skills']}%",
        f"Keywords: {analysis['score_breakdown']['keywords']}%",
        f"Completeness: {analysis['score_breakdown']['completeness']}%"
    ])
    add_section("Resume Summary:", [analysis['summary']])
    add_section("Technical Skills Found:", [", ".join(analysis['resume_tech']) if analysis['resume_tech'] else "None"])
    add_section("Soft Skills Found:", [", ".join(analysis['resume_soft']) if analysis['resume_soft'] else "None"])
    add_section("Missing Keywords:", [", ".join(analysis['missing_tech'] + analysis['missing_soft']) if analysis['missing_tech'] or analysis['missing_soft'] else "None"])
    add_section("Recommendations:", analysis['recommendations'] or ["None"])
    add_section("Job Description Provided:", [job_description])

    buffer = io.BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    return buffer
# Initialize Database
db.init_db()

# Track Login State
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'user_info' not in st.session_state:
    st.session_state['user_info'] = {}

# --- AUTHENTICATION FLOW ---
if not st.session_state['logged_in']:
    st.title("🔐 Welcome to AI Resume Analyzer")
    auth_tab1, auth_tab2 = st.tabs(["🔑 Login", "📝 Sign Up"])

    with auth_tab1:
        st.subheader("Login to Your Account")
        login_email = st.text_input("Email", key="l_email")
        login_password = st.text_input("Password", type="password", key="l_pass")
        if st.button("Login", type="primary"):
            user = db.login_user(login_email, login_password)
            if user:
                st.session_state['logged_in'] = True
                st.session_state['user_info'] = user
                st.rerun()
            else:
                st.error("Invalid Credentials")

    with auth_tab2:
        st.subheader("Create a New Account")
        new_name = st.text_input("Full Name")
        new_email = st.text_input("Email")
        new_password = st.text_input("Password", type="password")
        new_dob = st.date_input("Date of Birth", min_value=datetime.date(1970, 1, 1))
        new_college = st.text_input("College / University Name")
        new_job_title = st.text_input("Current Job Title")

        if st.button("Sign Up"):
            if new_name and new_email and new_password and new_college:
                if db.add_user(new_email, new_password, new_name, new_dob, new_college, new_job_title):
                    st.success("Account created successfully! Please login.")
                else:
                    st.error("An account with this email already exists.")
            else:
                st.error("Please fill in all details.")

# --- MAIN DASHBOARD (LOGGED IN) ---
else:
    st.sidebar.markdown(f'<div class="custom-sidebar-title">👋 Hi, {st.session_state["user_info"]["name"]}</div>', unsafe_allow_html=True)
    st.sidebar.markdown(f'<div class="custom-sidebar-caption">🏫 {st.session_state["user_info"]["college"]}</div>', unsafe_allow_html=True)
    navigation = st.sidebar.radio("Navigation", ["📊 Dashboard", "🧾 History", "⚙️ Settings"])

    if st.sidebar.button("Logout"):
        st.session_state['logged_in'] = False
        st.session_state['user_info'] = {}
        st.rerun()

    if navigation == "📊 Dashboard":
        st.markdown('<div class="hero-banner"><h1>🎯 AI Resume Analyzer & ATS Score Engine</h1><p>Upload your resume and job description to get visual ATS feedback, keyword match insights, and a polished PDF report.</p></div>', unsafe_allow_html=True)
        st.markdown("---")
        card_col1, card_col2, card_col3 = st.columns(3)
        card_col1.markdown('<div class="metric-card"><div class="metric-card-title">Upload Resume</div><div class="metric-card-value">PDF / DOCX</div><div class="metric-card-subtitle">Parse your resume instantly with robust extraction.</div></div>', unsafe_allow_html=True)
        card_col2.markdown('<div class="metric-card"><div class="metric-card-title">ATS Match</div><div class="metric-card-value">Keyword Score</div><div class="metric-card-subtitle">See how your resume matches the job description.</div></div>', unsafe_allow_html=True)
        card_col3.markdown('<div class="metric-card"><div class="metric-card-title">Insights</div><div class="metric-card-value">Smart Gaps</div><div class="metric-card-subtitle">Get recommendations for missing skills and phrasing.</div></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-box"><div class="section-box-title">How to use</div><div class="section-box-text">Paste your job description, upload your resume, and review the clean card-based analysis. The system highlights missing keywords, resume structure gaps, and generates a PDF report you can share.</div></div>', unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            job_description = st.text_area("Paste Job Description:", height=220, placeholder="Paste job description here...")
        with col2:
            uploaded_file = st.file_uploader("Upload Resume:", type=["pdf", "docx"])

        st.markdown("---")

        if uploaded_file and job_description.strip():
            resume_text = utils.extract_text_from_file(uploaded_file)
            if not resume_text:
                st.error("Unable to parse this file. DOCX support requires python-docx.")
            else:
                analysis = utils.analyze_resume(resume_text, job_description)
                db.save_analysis(st.session_state['user_info']['email'], job_description, analysis)

                st.markdown('<div class="section-box">', unsafe_allow_html=True)
                st.markdown('<div class="section-box-title">📌 Resume Summary</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="section-box-text">{analysis["summary"]}</div>', unsafe_allow_html=True)
                pdf_buffer = create_pdf_report(analysis, job_description)
                st.download_button("📄 Download Analysis Report (PDF)", pdf_buffer, file_name="resume_analysis.pdf", mime="application/pdf")
                st.markdown('</div>', unsafe_allow_html=True)

                t1, t2, t3 = st.tabs(["🔍 Identified Skills", "📊 ATS Score Match", "💡 Suggestions & Gaps"])

                with t1:
                    st.markdown('<div class="section-box">', unsafe_allow_html=True)
                    st.markdown('<div class="section-box-title">💻 Technical Skills Found</div>', unsafe_allow_html=True)
                    if analysis['resume_tech']:
                        st.markdown('<div class="section-box-text">' + ' '.join([f'<span class="badge-tech">{skill}</span>' for skill in analysis['resume_tech']]) + '</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="section-box-text">No technical skills detected in the resume.</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                    st.markdown('<div class="section-box">', unsafe_allow_html=True)
                    st.markdown('<div class="section-box-title">🧠 Soft Skills Found</div>', unsafe_allow_html=True)
                    if analysis['resume_soft']:
                        st.markdown('<div class="section-box-text">' + ' '.join([f'<span class="badge-soft">{skill}</span>' for skill in analysis['resume_soft']]) + '</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="section-box-text">No soft skills detected in the resume.</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                    if analysis['missing_tech'] or analysis['missing_soft']:
                        st.markdown('<div class="section-box">', unsafe_allow_html=True)
                        st.markdown('<div class="section-box-title">🧾 Keywords the Job Wants</div>', unsafe_allow_html=True)
                        if analysis['missing_tech']:
                            st.markdown('<div class="section-box-text">Missing technical terms: ' + ', '.join(analysis['missing_tech']) + '</div>', unsafe_allow_html=True)
                        if analysis['missing_soft']:
                            st.markdown('<div class="section-box-text">Missing soft skills: ' + ', '.join(analysis['missing_soft']) + '</div>', unsafe_allow_html=True)
                        st.markdown('</div>', unsafe_allow_html=True)

                with t2:
                    st.markdown('<div class="section-box">', unsafe_allow_html=True)
                    st.markdown('<div class="section-box-title">📊 Overall ATS Score</div>', unsafe_allow_html=True)
                    st.metric("Overall ATS Score", f"{analysis['overall_score']}%")
                    st.progress(analysis['overall_score'] / 100)
                    st.markdown('<div class="section-box-text">Score is based on skills matching, job keyword coverage, and resume completeness.</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                    score_cols = st.columns(3)
                    score_cols[0].metric("Skills", f"{analysis['score_breakdown']['skills']}%")
                    score_cols[1].metric("Keywords", f"{analysis['score_breakdown']['keywords']}%")
                    score_cols[2].metric("Completeness", f"{analysis['score_breakdown']['completeness']}%")

                    st.markdown('<div class="section-box">', unsafe_allow_html=True)
                    st.markdown('<div class="section-box-title">🔎 Keywords Matched</div>', unsafe_allow_html=True)
                    if analysis['keywords_matched']:
                        st.markdown('<div class="section-box-text">' + ', '.join(analysis['keywords_matched']) + '</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="section-box-text">No top keywords from the job description were found in the resume.</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                with t3:
                    st.markdown('<div class="section-box">', unsafe_allow_html=True)
                    st.markdown('<div class="section-box-title">🚨 Suggestions & Gaps</div>', unsafe_allow_html=True)
                    if analysis['recommendations']:
                        for rec in analysis['recommendations']:
                            st.markdown(f"- {rec}")
                    else:
                        st.markdown('<div class="section-box-text">Your resume is strong and aligns well with the job description.</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                    st.markdown('<div class="section-box">', unsafe_allow_html=True)
                    st.markdown('<div class="section-box-title">📌 Job Keywords</div>', unsafe_allow_html=True)
                    st.markdown('<div class="section-box-text">' + ', '.join(analysis['keywords']) + '</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

    elif navigation == "🧾 History":
        st.title("📚 Analysis History")
        st.markdown("---")
        history = db.get_user_history(st.session_state['user_info']['email'])
        if not history:
            st.info("No past analysis results found yet.")
        else:
            for record in history:
                st.markdown('<div class="section-box">', unsafe_allow_html=True)
                st.markdown(f'<div class="section-box-title">{record["timestamp"]} &mdash; {record["result"].get("overall_score", "N/A")}%</div>', unsafe_allow_html=True)
                st.markdown(f'<div class="section-box-text"><strong>Job Keywords:</strong> {", ".join(record["result"].get("keywords", []))}</div>', unsafe_allow_html=True)
                missing = record["result"].get("missing_tech", []) + record["result"].get("missing_soft", [])
                if missing:
                    st.markdown(f'<div class="section-box-text"><strong>Missing Keywords:</strong> {", ".join(missing)}</div>', unsafe_allow_html=True)
                st.markdown('</div>', unsafe_allow_html=True)

    elif navigation == "⚙️ Settings":
        st.title("⚙️ Account Settings")
        st.markdown("---")
        u = st.session_state['user_info']

        profile_col1, profile_col2 = st.columns([2, 1])
        with profile_col1:
            st.subheader("Profile Details")
            updated_name = st.text_input("Full Name", value=u.get('name', ''))
            updated_college = st.text_input("College / University", value=u.get('college', ''))
            updated_job_title = st.text_input("Current Job Title", value=u.get('job_title', ''))
            updated_dob = st.date_input("Date of Birth", value=datetime.datetime.strptime(u.get('dob', '1970-01-01'), "%Y-%m-%d").date() if u.get('dob') else datetime.date(1970, 1, 1))
            st.write(f"**Email Address:** {u['email']}")

            if st.button("Save Profile Changes"):
                if updated_name and updated_college:
                    db.update_user(u['email'], name=updated_name, college=updated_college, job_title=updated_job_title, dob=updated_dob)
                    st.success("Profile updated.")
                    st.session_state['user_info'].update({
                        'name': updated_name,
                        'college': updated_college,
                        'job_title': updated_job_title,
                        'dob': updated_dob.strftime('%Y-%m-%d')
                    })
                else:
                    st.error("Please provide both name and college details.")

        with profile_col2:
            st.subheader("Preferences")
            theme_choice = st.selectbox("Theme", ["Light", "Dark"], index=0 if u.get('theme', 'Light') == 'Light' else 1)
            default_upload = st.selectbox("Default Resume Type", ["PDF", "DOCX"], index=0 if u.get('default_upload', 'PDF') == 'PDF' else 1)
            save_history = st.checkbox("Save analysis history", value=bool(u.get('save_history', 1)))
            report_format = st.selectbox("Preferred report format", ["PDF", "Text"], index=0 if u.get('report_format', 'PDF') == 'PDF' else 1)

            if st.button("Save Preferences"):
                db.update_user(u['email'], theme=theme_choice, default_upload=default_upload, save_history=int(save_history), report_format=report_format)
                st.session_state['user_info'].update({
                    'theme': theme_choice,
                    'default_upload': default_upload,
                    'save_history': int(save_history),
                    'report_format': report_format
                })
                st.session_state['theme_choice'] = theme_choice
                st.markdown(render_theme_css(theme_choice), unsafe_allow_html=True)
                st.success("Preferences saved.")

        st.markdown("---")
        st.subheader("Account Actions")
        st.write("Use these actions to manage your account and personal history.")
        if st.button("Clear Analysis History"):
            db.clear_user_history(u['email'])
            st.success("Analysis history cleared.")

        if st.button("Delete Account"):
            db.delete_user(u['email'])
            st.session_state['logged_in'] = False
            st.session_state['user_info'] = {}
            st.success("Your account has been deleted.")
            st.rerun()
