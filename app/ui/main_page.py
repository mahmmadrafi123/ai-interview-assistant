import streamlit as st
import json
import re
import html

from app.ui.tab_monitor import tab_monitor
from app.database.db_setup import create_tables
from app.repositories.interview_repository import (
    save_user,
    get_all_users,
    save_session,
    save_question,
    save_answer,
    get_user_sessions,
    get_session_details,
)
from app.services.ai_service import (
    generate_technical_questions,
    generate_hr_questions,
    generate_coding_questions,
    evaluate_answer,
    generate_performance_analysis,
    generate_practice_questions,
    evaluate_practice_answer,
)


def clean_json_response(raw):
    """Remove common Markdown fences before parsing an AI JSON response."""
    clean = str(raw).strip()
    clean = re.sub(r"^\s*```(?:json)?\s*", "", clean, flags=re.IGNORECASE)
    clean = re.sub(r"\s*```\s*$", "", clean)

    # Escape invalid backslashes without changing valid JSON escape sequences.
    clean = re.sub(
        r'\\(?!["\\/bfnrt]|u[0-9a-fA-F]{4})',
        r"\\\\",
        clean,
    )
    return clean.strip()


def main():
    st.set_page_config(
        page_title="AI Interview Assistant",
        page_icon="🎯",
        layout="wide",
    )

    create_tables()

    # Initialise session-state keys safely.
    defaults = {
        "practice_questions": [],
        "practice_evaluations": {},
        "practice_answers": {},
        "practice_current_q": 0,
        "practice_active": False,
        "practice_completed": False,
        "practice_round_id": 0,
        "mock_questions": [],
        "mock_answers": [],
        "mock_scores": [],
        "mock_feedback": [],
        "current_q": 0,
        "interview_active": False,
        "tab_switched": False,
        "interview_id": 0,
        "final_scores": [],
        "final_questions": [],
        "final_answers": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

    st.markdown(
        """
        <style>
        /* PREMIUM NAVY + BLUE + TEAL THEME */
        :root {
            --bg: #0b1220;
            --panel: #121e30;
            --panel-2: #18283d;
            --border: #2a3b53;
            --white: #f8fafc;
            --muted: #b6c3d5;
            --blue: #4f8cff;
            --teal: #20c7b5;
        }

        html, body, [class*="css"] {
            color-scheme: dark;
        }

        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background: var(--bg) !important;
            color: var(--white) !important;
        }

        [data-testid="stHeader"] {
            background: rgba(11,18,32,.96) !important;
        }

        [data-testid="stMainBlockContainer"] {
            max-width: 1500px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp h4,
        .stApp [data-testid="stMarkdownContainer"] h1,
        .stApp [data-testid="stMarkdownContainer"] h2,
        .stApp [data-testid="stMarkdownContainer"] h3,
        .stApp [data-testid="stMarkdownContainer"] h4 {
            color: #f8fafc !important;
            font-weight: 750;
            letter-spacing: -.02em;
        }

        .stApp p,
        .stApp li,
        .stApp [data-testid="stMarkdownContainer"] p,
        .stApp [data-testid="stCaptionContainer"] p {
            color: #c4cfdd !important;
        }

        .stApp [data-testid="stWidgetLabel"] p,
        .stApp label,
        .stApp [data-testid="stCheckbox"] label {
            color: #e2eaf5 !important;
            font-weight: 600;
        }

        .stApp hr {
            border-color: #2b3b52 !important;
        }

        /* SIDEBAR */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #070e1b 0%, #101d30 100%) !important;
            border-right: 1px solid #263951;
        }

        [data-testid="stSidebar"] > div:first-child {
            background: transparent !important;
        }

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: #e7eef8 !important;
        }

        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
            color: #aebdd0 !important;
        }

        /* INPUTS */
        .stApp [data-testid="stTextInput"] input,
        .stApp [data-testid="stTextArea"] textarea,
        .stApp [data-testid="stNumberInput"] input,
        .stApp [data-testid="stDateInput"] input,
        [data-testid="stSidebar"] input,
        [data-testid="stSidebar"] textarea {
            background: #17263a !important;
            color: #f8fafc !important;
            border: 1px solid #3a506d !important;
            border-radius: 10px !important;
            -webkit-text-fill-color: #f8fafc !important;
            caret-color: #ffffff !important;
        }

        .stApp input::placeholder,
        .stApp textarea::placeholder {
            color: #9aabc0 !important;
            -webkit-text-fill-color: #9aabc0 !important;
            opacity: 1 !important;
        }

        .stApp [data-baseweb="select"] > div,
        [data-testid="stSidebar"] [data-baseweb="select"] > div {
            background: #17263a !important;
            border: 1px solid #3a506d !important;
            border-radius: 10px !important;
        }

        .stApp [data-baseweb="select"] span,
        .stApp [data-baseweb="select"] input,
        .stApp [data-baseweb="select"] svg,
        [data-testid="stSidebar"] [data-baseweb="select"] span,
        [data-testid="stSidebar"] [data-baseweb="select"] svg {
            color: #f8fafc !important;
            fill: #c7d5e7 !important;
            -webkit-text-fill-color: #f8fafc !important;
        }

        [data-baseweb="popover"],
        [data-baseweb="menu"] {
            background: #17263a !important;
            border: 1px solid #3a506d !important;
        }

        [data-baseweb="popover"] [role="option"],
        [data-baseweb="menu"] [role="option"] {
            color: #f8fafc !important;
            background: #17263a !important;
        }

        [data-baseweb="popover"] [aria-selected="true"] {
            background: #263d59 !important;
        }

        /* HERO BANNER */
        .stApp .hero-card {
            position: relative;
            overflow: hidden;
            padding: 40px 42px;
            border-radius: 24px;
            background: linear-gradient(112deg, #14295a 0%, #174b83 53%, #087d78 100%);
            border: 1px solid rgba(126, 205, 255, .28);
            margin: 12px 0 27px;
            box-shadow: 0 20px 48px rgba(0,0,0,.28);
        }

        .stApp .hero-kicker {
            color: #bde9ff !important;
            font-size: 11px;
            font-weight: 850;
            letter-spacing: 1.8px;
            text-transform: uppercase;
            margin-bottom: 13px;
        }

        .stApp .hero-title {
            color: #ffffff !important;
            font-size: clamp(27px, 3vw, 37px);
            font-weight: 850;
            line-height: 1.2;
            letter-spacing: -.03em;
            margin: 0 0 12px;
        }

        .stApp .hero-copy {
            color: #e6f4ff !important;
            font-size: 15px;
            line-height: 1.7;
            margin: 0;
            max-width: 780px;
        }

        /* STAT CARDS */
        .stApp .stat-card {
            background: linear-gradient(145deg, #192a40, #142236);
            border: 1px solid #30445e;
            border-radius: 18px;
            padding: 21px;
            min-height: 126px;
            box-shadow: 0 10px 25px rgba(0,0,0,.20);
        }

        .stApp .stat-label {
            color: #b9c9dc !important;
            font-size: 10px;
            font-weight: 850;
            text-transform: uppercase;
            letter-spacing: 1.15px;
        }

        .stApp .stat-value {
            color: #ffffff !important;
            font-size: 29px;
            font-weight: 850;
            line-height: 1.2;
            margin-top: 10px;
            overflow-wrap: anywhere;
        }

        .stApp .stat-note {
            color: #b8c7d9 !important;
            font-size: 12px;
            line-height: 1.5;
            margin-top: 5px;
        }

        /* FEATURE CARDS */
        .stApp .section-heading {
            color: #f8fafc !important;
            font-size: 22px;
            font-weight: 800;
            letter-spacing: -.02em;
            margin: 30px 0 15px;
        }

        .stApp .feature-card {
            background: linear-gradient(145deg, #1a2b41, #142236);
            border: 1px solid #30445e;
            border-radius: 18px;
            padding: 23px;
            min-height: 180px;
            margin-bottom: 15px;
            box-shadow: 0 10px 25px rgba(0,0,0,.20);
            transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
        }

        .stApp .feature-card:hover {
            transform: translateY(-4px);
            border-color: #3e9fbd;
            box-shadow: 0 16px 32px rgba(0,0,0,.28);
        }

        .stApp .feature-icon {
            font-size: 28px;
            margin-bottom: 14px;
        }

        .stApp .feature-title {
            color: #f8fbff !important;
            font-size: 16px;
            font-weight: 800;
            line-height: 1.4;
            margin-bottom: 8px;
        }

        .stApp .feature-copy {
            color: #bdcadd !important;
            font-size: 13px;
            line-height: 1.65;
        }

        .stApp .tip-card {
            background: linear-gradient(110deg, #142b49, #123a43);
            border: 1px solid #285b70;
            border-left: 4px solid #20c7b5;
            border-radius: 16px;
            padding: 20px 23px;
            color: #d9e9f5 !important;
            margin-top: 10px;
            line-height: 1.75;
        }

        .stApp .tip-card strong {
            color: #ffffff !important;
        }

        /* METRICS, ALERTS, EXPANDERS, BUTTONS */
        .stApp [data-testid="stMetric"] {
            background: #17263a !important;
            border: 1px solid #30445e !important;
            padding: 16px 18px;
            border-radius: 15px;
            box-shadow: 0 8px 20px rgba(0,0,0,.16);
        }

        .stApp [data-testid="stMetricLabel"] p {
            color: #b9c9dc !important;
        }

        .stApp [data-testid="stMetricValue"] {
            color: #ffffff !important;
        }

        .stApp [data-testid="stAlert"] {
            background: #17283d !important;
            border: 1px solid #344b66 !important;
            color: #e8f0fa !important;
        }

        .stApp [data-testid="stAlert"] p,
        .stApp [data-testid="stAlert"] span {
            color: #e8f0fa !important;
        }

        .stApp [data-testid="stExpander"] {
            background: #142236 !important;
            border: 1px solid #30445e !important;
            border-radius: 13px !important;
        }

        .stApp [data-testid="stExpander"] summary,
        .stApp [data-testid="stExpander"] summary p {
            color: #f1f6fc !important;
        }

        .stApp .stButton > button {
            background: #1b2d44;
            color: #f8fafc !important;
            border: 1px solid #405773;
            border-radius: 11px;
            min-height: 43px;
            font-weight: 750;
            transition: all .15s ease;
        }

        .stApp .stButton > button[kind="primary"] {
            background: linear-gradient(110deg, #2563eb, #0d9488) !important;
            color: #ffffff !important;
            border: 0 !important;
            box-shadow: 0 6px 17px rgba(37,99,235,.25);
        }

        .stApp .stButton > button:hover {
            border-color: #38bdf8 !important;
            color: #ffffff !important;
            transform: translateY(-1px);
        }

        .stApp [data-testid="stProgressBar"] > div > div {
            background: #20c7b5 !important;
        }

        [data-testid="stSidebar"] [data-testid="stAlert"] p,
        [data-testid="stSidebar"] [data-testid="stAlert"] span {
            color: #e8fff7 !important;
        }

        /* ALERT TEXT FIX - GLOBAL ALERTS ONLY */
        [data-testid="stAlert"] *,
        [data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            opacity: 1 !important;
        }

        /* SIDEBAR INPUT FIELD */
        [data-testid="stSidebar"] div[data-baseweb="input"],
        [data-testid="stSidebar"] div[data-baseweb="input"] > div {
            background-color: #17263A !important;
            border: 1px solid #4F8CFF !important;
        }

        [data-testid="stSidebar"] div[data-baseweb="input"] input {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
            caret-color: #20C7B5 !important;
            background-color: transparent !important;
            opacity: 1 !important;
        }

        [data-testid="stSidebar"] input::placeholder {
            color: #B6C3D5 !important;
            -webkit-text-fill-color: #B6C3D5 !important;
            opacity: 1 !important;
        }

        /* CUSTOM DASHBOARD AND PROFILE MESSAGES */
        .stApp .visibility-message {
            padding: 13px 17px;
            border-radius: 10px;
            color: #FFFFFF !important;
            font-size: 15px;
            font-weight: 600;
            line-height: 1.6;
            opacity: 1 !important;
        }

        .stApp .visibility-info {
            background: #173653 !important;
            border: 1px solid #4F8CFF !important;
        }

        .stApp .visibility-success {
            background: #103B35 !important;
            border: 1px solid #20C7B5 !important;
        }

        .stApp .visibility-message * {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }

        @media (max-width: 900px) {
            .stApp .hero-card { padding: 29px 26px; }
            .stApp .feature-card { min-height: 160px; }
        }

        @media (max-width: 600px) {
            [data-testid="stMainBlockContainer"] {
                padding-left: 1rem;
                padding-right: 1rem;
            }
            .stApp .hero-card {
                padding: 24px 20px;
                border-radius: 18px;
            }
            .stApp .hero-title { font-size: 26px; }
        }
        
        /* ===== INTERVIEW APP VISIBILITY FIX ===== */

/* Name input: dark text on light background */
[data-testid="stSidebar"] input {
    background-color: #e2e8f0 !important;
    color: #0b1220 !important;
    -webkit-text-fill-color: #0b1220 !important;
    caret-color: #0b1220 !important;
}

[data-testid="stSidebar"] input:-webkit-autofill {
    -webkit-text-fill-color: #0b1220 !important;
}

/* Mock Interview and history expanders */
[data-testid="stExpander"] details summary {
    background-color: #17263d !important;
    color: #ffffff !important;
}

[data-testid="stExpander"] details summary p,
[data-testid="stExpander"] details summary span {
    color: #ffffff !important;
}

/* Score values rendered as inline code */
[data-testid="stMarkdownContainer"] code {
    background-color: #0b1220 !important;
    color: #20c7b5 !important;
    border: 1px solid #20c7b5 !important;
}

/* Progress Tracking chart */
[data-testid="stVegaLiteChart"],
[data-testid="stArrowVegaLiteChart"] {
    background-color: #0b1220 !important;
}

.vega-embed,
.vega-embed > svg {
    background-color: #0b1220 !important;
}

.vega-embed .background {
    fill: #0b1220 !important;
}

.vega-embed text {
    fill: #ffffff !important;
}

.vega-embed .role-axis-grid line {
    stroke: #334155 !important;
}

/* General metric visibility */
[data-testid="stMetricValue"],
[data-testid="stMetricLabel"] {
    color: #ffffff !important;
}


        </style>
        """,
        unsafe_allow_html=True,
    )

    st.title("🎯 AI Interview Preparation Assistant")
    st.caption(
        "Your personal workspace for interview practice, preparation and progress."
    )

    # ================================
    # SIDEBAR PROFILE SEARCH
    # ================================
    st.sidebar.markdown("---")
    search_name = st.sidebar.text_input("🔍 Enter Your Name to Load Profile")

    if search_name:
        users = get_all_users() or []
        filtered_users = [
            user for user in users
            if len(user) > 2 and search_name.lower() in str(user[1]).lower()
        ]

        if filtered_users:
            user_options = ["Select Profile"] + [
                f"{user[0]}: {user[1]} - {user[2]}"
                for user in filtered_users
            ]
            selected_user = st.sidebar.selectbox(
                "👤 Your Profiles",
                user_options,
                key="profile_search_select",
            )

            if selected_user != "Select Profile":
                uid = int(selected_user.split(":")[0])
                for user in filtered_users:
                    if user[0] == uid:
                        st.session_state["user_id"] = user[0]
                        st.session_state["user_name"] = user[1]
                        st.session_state["target_role"] = user[2]
                        st.session_state["experience"] = user[3]
                        st.session_state["skills"] = user[4]

                        st.sidebar.markdown(
                            '<div class="visibility-message visibility-success">'
                            f'✅ Loaded: {html.escape(str(user[1]))}'
                            "</div>",
                            unsafe_allow_html=True,
                        )
                        break
        else:
            st.sidebar.info("No profile found! Create one below.")

    st.sidebar.markdown("---")

    menu = st.sidebar.selectbox(
        "Select Feature",
        [
            "🏠 Home Dashboard",
            "👤 User Profile",
            "💻 Technical Questions",
            "🤝 HR Questions",
            "👨‍💻 Coding Questions",
            "📚 Practice Mode",
            "🎤 Mock Interview",
            "📊 Performance Dashboard",
            "📈 Progress Tracking",
        ],
    )

    # Strong text-visibility override, limited to the four requested sections.
    if menu in [
        "📚 Practice Mode",
        "🎤 Mock Interview",
        "📊 Performance Dashboard",
        "📈 Progress Tracking",
    ]:
        st.markdown(
            """
            <style>
            /* Markdown output: questions, answers, explanations and generated text. */
            [data-testid="stMain"] [data-testid="stMarkdownContainer"],
            [data-testid="stMain"] [data-testid="stMarkdownContainer"] *:not(svg):not(path),
            [data-testid="stMain"] [data-testid="stText"],
            [data-testid="stMain"] [data-testid="stText"] *,
            [data-testid="stMain"] [data-testid="stCaptionContainer"],
            [data-testid="stMain"] [data-testid="stCaptionContainer"] *,
            [data-testid="stMain"] [data-testid="stWidgetLabel"],
            [data-testid="stMain"] [data-testid="stWidgetLabel"] *,
            [data-testid="stMain"] label,
            [data-testid="stMain"] label * {
                color: #E8F0FA !important;
                -webkit-text-fill-color: #E8F0FA !important;
                opacity: 1 !important;
            }

            /* Titles and emphasized text. */
            [data-testid="stMain"] h1,
            [data-testid="stMain"] h2,
            [data-testid="stMain"] h3,
            [data-testid="stMain"] h4,
            [data-testid="stMain"] [data-testid="stMarkdownContainer"] strong,
            [data-testid="stMain"] [data-testid="stMarkdownContainer"] b {
                color: #FFFFFF !important;
                -webkit-text-fill-color: #FFFFFF !important;
                opacity: 1 !important;
            }

            /* Streamlit alerts: dark background and readable text. */
            [data-testid="stMain"] [data-testid="stAlert"] {
                background-color: #173653 !important;
                border: 1px solid #4F8CFF !important;
            }

            [data-testid="stMain"] [data-testid="stAlert"] * {
                background-color: transparent !important;
                color: #FFFFFF !important;
                -webkit-text-fill-color: #FFFFFF !important;
                opacity: 1 !important;
            }

            /* Expanders and their complete contents. */
            [data-testid="stMain"] [data-testid="stExpander"] summary,
            [data-testid="stMain"] [data-testid="stExpander"] summary *,
            [data-testid="stMain"] [data-testid="stExpander"] [data-testid="stMarkdownContainer"],
            [data-testid="stMain"] [data-testid="stExpander"] [data-testid="stMarkdownContainer"] *:not(svg):not(path) {
                color: #E8F0FA !important;
                -webkit-text-fill-color: #E8F0FA !important;
                opacity: 1 !important;
            }

            /* Score cards and chart labels. */
            [data-testid="stMain"] [data-testid="stMetricLabel"],
            [data-testid="stMain"] [data-testid="stMetricLabel"] *,
            [data-testid="stMain"] [data-testid="stMetricDelta"],
            [data-testid="stMain"] [data-testid="stMetricDelta"] * {
                color: #D5E2F1 !important;
                -webkit-text-fill-color: #D5E2F1 !important;
                opacity: 1 !important;
            }

            [data-testid="stMain"] [data-testid="stMetricValue"],
            [data-testid="stMain"] [data-testid="stMetricValue"] * {
                color: #FFFFFF !important;
                -webkit-text-fill-color: #FFFFFF !important;
                opacity: 1 !important;
            }

            [data-testid="stMain"] [data-testid="stButton"] button,
            [data-testid="stMain"] [data-testid="stButton"] button * {
                color: #FFFFFF !important;
                -webkit-text-fill-color: #FFFFFF !important;
                opacity: 1 !important;
            }

            [data-testid="stMain"] svg text {
                fill: #E8F0FA !important;
                opacity: 1 !important;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

    # ================================
    # HOME DASHBOARD
    # ================================
    if menu == "🏠 Home Dashboard":
        user_name = st.session_state.get("user_name", "")
        display_name = html.escape(str(user_name)) if user_name else "there"
        role_label = html.escape(
            str(st.session_state.get("target_role", "Not set"))
        )

        st.markdown(
            f"""
            <div class="hero-card">
                <div class="hero-kicker">AI-powered interview workspace</div>
                <div class="hero-title">Welcome back, {display_name} 👋</div>
                <p class="hero-copy">
                    Build confidence, strengthen your skills and get interview-ready
                    with structured practice and AI feedback.
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        stat1, stat2, stat3, stat4 = st.columns(4)

        with stat1:
            st.markdown(
                """
                <div class="stat-card">
                    <div class="stat-label">Learning modules</div>
                    <div class="stat-value">08</div>
                    <div class="stat-note">All tools in one workspace</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with stat2:
            st.markdown(
                """
                <div class="stat-card">
                    <div class="stat-label">Interview types</div>
                    <div class="stat-value">04</div>
                    <div class="stat-note">Technical, HR, Coding and Mock</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with stat3:
            st.markdown(
                """
                <div class="stat-card">
                    <div class="stat-label">Practice mode</div>
                    <div class="stat-value">24/7</div>
                    <div class="stat-note">Learn at your own pace</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with stat4:
            st.markdown(
                f"""
                <div class="stat-card">
                    <div class="stat-label">Target role</div>
                    <div class="stat-value" style="font-size:20px;">
                        {role_label}
                    </div>
                    <div class="stat-note">Your preparation goal</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            '<div class="section-heading">Choose your preparation path</div>',
            unsafe_allow_html=True,
        )

        feature_rows = [
            [
                ("💻", "Technical Questions", "Generate role-based technical questions and review sample answers."),
                ("🤝", "HR Questions", "Prepare for common HR rounds with structured sample answers."),
                ("👨‍💻", "Coding Questions", "Practise coding problems across different difficulty levels."),
                ("🎤", "Mock Interview", "Experience a timed interview with AI evaluation and feedback."),
            ],
            [
                ("📚", "Practice Mode", "Learn topic by topic with five questions, explanations and scoring."),
                ("📊", "Performance Dashboard", "Review your latest mock interview score and identify strengths."),
                ("📈", "Progress Tracking", "Track completed mock interviews and review previous results."),
                ("👤", "User Profile", "Create or load your profile and keep your target role and skills."),
            ],
        ]

        for row_items in feature_rows:
            columns = st.columns(4)
            for column, item in zip(columns, row_items):
                icon, title, description = item
                with column:
                    st.markdown(
                        f"""
                        <div class="feature-card">
                            <div class="feature-icon">{icon}</div>
                            <div class="feature-title">{title}</div>
                            <div class="feature-copy">{description}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

        st.markdown(
            """
            <div class="tip-card">
                <strong>Recommended workflow</strong><br>
                Start by creating or loading your profile, practise individual topics,
                then take a Mock Interview and review your progress.
                Use the <strong>Select Feature</strong> menu in the sidebar to open any module.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not user_name:
            st.markdown(
                '<div class="visibility-message visibility-info">'
                "Create or load your profile from the sidebar to personalise your dashboard."
                "</div>",
                unsafe_allow_html=True,
            )

    # ================================
    # USER PROFILE
    # ================================
    elif menu == "👤 User Profile":
        st.subheader("👤 Create Your Profile")
        name = st.text_input("Your Name")

        target_role = st.selectbox(
            "Target Role",
            [
                "Python Developer",
                "Java Developer",
                "Android Developer",
                "Web Developer",
                "Data Analyst",
                "DevOps Engineer",
            ],
        )

        experience = st.selectbox(
            "Experience Level",
            [
                "0-2 Years (Fresher)",
                "2-5 Years (Mid)",
                "5+ Years (Senior)",
            ],
        )

        skills = st.text_input(
            "Your Skills (comma separated)",
            "Python, SQL, Django",
        )

        if st.button("Save Profile"):
            if name.strip() and skills.strip():
                skills_list = [skill.strip() for skill in skills.split(",") if skill.strip()]
                user_id = save_user(name.strip(), target_role, experience, skills_list)

                st.success(f"✅ Profile saved! Your ID: {user_id}")
                st.session_state["user_id"] = user_id
                st.session_state["user_name"] = name.strip()
                st.session_state["target_role"] = target_role
                st.session_state["experience"] = experience
                st.session_state["skills"] = skills
            else:
                st.error("Please fill all fields!")

    # ================================
    # TECHNICAL QUESTIONS
    # ================================
    elif menu == "💻 Technical Questions":
        st.subheader("💻 Technical Question Generator")

        role = st.text_input(
            "Target Role",
            value=st.session_state.get("target_role", "Python Developer"),
        )
        experience = st.text_input(
            "Experience",
            value=st.session_state.get("experience", "0-2 Years"),
        )
        skills = st.text_input(
            "Skills",
            value=st.session_state.get("skills", "Python, SQL"),
        )

        if st.button("Generate Questions"):
            with st.spinner("Generating real interview questions..."):
                try:
                    raw = generate_technical_questions(role, experience, skills)
                    result = json.loads(clean_json_response(raw))

                    for index, question in enumerate(result["questions"], 1):
                        st.write(f"**Q{index}:** {question['question']}")
                        st.badge(question.get("difficulty", "General"))
                        with st.expander("💡 View Answer"):
                            st.write(question.get("answer", "No answer available."))
                        st.divider()
                except Exception as error:
                    st.error(f"Error: {error}")

    # ================================
    # HR QUESTIONS
    # ================================
    elif menu == "🤝 HR Questions":
        st.subheader("🤝 HR Question Generator")

        if st.button("Generate HR Questions"):
            with st.spinner("Generating HR questions..."):
                try:
                    raw = generate_hr_questions()
                    result = json.loads(clean_json_response(raw))

                    for index, question in enumerate(result["questions"], 1):
                        st.write(f"**Q{index}:** {question['question']}")
                        with st.expander("💡 View Answer"):
                            st.write(question.get("answer", "No answer available."))
                        st.divider()
                except Exception as error:
                    st.error(f"Error: {error}")

    # ================================
    # CODING QUESTIONS
    # ================================
    elif menu == "👨‍💻 Coding Questions":
        st.subheader("👨‍💻 Coding Question Generator")

        role = st.text_input(
            "Role",
            value=st.session_state.get("target_role", "Python Developer"),
        )
        difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard"])

        if st.button("Generate Coding Questions"):
            with st.spinner("Generating..."):
                try:
                    raw = generate_coding_questions(role, difficulty)
                    result = json.loads(clean_json_response(raw))

                    for index, question in enumerate(result["questions"], 1):
                        st.write(f"**Q{index}:** {question['question']}")
                        with st.expander("💡 View Answer"):
                            st.write(question.get("answer", "No answer available."))
                        st.divider()
                except Exception as error:
                    st.error(f"Error: {error}")

    # ================================
    # PRACTICE MODE
    # ================================
    elif menu == "📚 Practice Mode":
        st.subheader("📚 Topic-wise Practice Mode")
        st.write(
            "Improve your knowledge by practising questions from specific topics. "
            "No time limit!"
        )

        topic = st.selectbox(
            "Select Topic",
            [
                "Python",
                "Java",
                "SQL",
                "HTML and CSS",
                "JavaScript",
                "Object-Oriented Programming (OOP)",
                "Data Structures",
                "DBMS",
                "Operating Systems",
                "Computer Networks",
            ],
            key="practice_topic",
        )

        difficulty = st.selectbox(
            "Select Difficulty",
            ["Easy", "Medium", "Hard"],
            key="practice_difficulty",
        )

        role = st.text_input(
            "Target Role",
            value=st.session_state.get("target_role", "Fresher"),
            key="practice_role",
        )

        if st.button("🚀 Start Practice"):
            with st.spinner("AI is preparing your practice questions..."):
                try:
                    raw = generate_practice_questions(topic, difficulty, role)
                    result = json.loads(clean_json_response(raw))
                    questions = result.get("questions", [])

                    if len(questions) < 5:
                        raise ValueError(
                            "AI generated fewer than 5 questions. Please try again."
                        )

                    st.session_state["practice_questions"] = questions[:5]
                    st.session_state["practice_evaluations"] = {}
                    st.session_state["practice_answers"] = {}
                    st.session_state["practice_current_q"] = 0
                    st.session_state["practice_active"] = True
                    st.session_state["practice_completed"] = False
                    st.session_state["practice_round_id"] += 1
                    st.rerun()
                except Exception as error:
                    st.error(f"Practice generation error: {error}")

        if (
            st.session_state["practice_active"]
            and st.session_state["practice_questions"]
        ):
            current = st.session_state["practice_current_q"]
            questions = st.session_state["practice_questions"]

            if current < len(questions):
                question_data = questions[current]

                st.divider()
                st.progress((current + 1) / len(questions))
                st.info(
                    f"**Question {current + 1}/{len(questions)}:** "
                    f"{question_data['question']}"
                )

                if current not in st.session_state["practice_evaluations"]:
                    answer = st.text_area(
                        "Your Answer",
                        key=(
                            f"practice_answer_{st.session_state['practice_round_id']}_"
                            f"{current}"
                        ),
                        height=150,
                        placeholder="Type your answer here...",
                    )

                    if st.button("Submit Answer", key="practice_submit"):
                        if not answer.strip():
                            st.warning("Please enter your answer first!")
                        else:
                            with st.spinner("AI is evaluating your answer..."):
                                try:
                                    raw = evaluate_practice_answer(
                                        question_data["question"],
                                        question_data["answer"],
                                        answer,
                                        st.session_state["practice_topic"],
                                    )
                                    evaluation = json.loads(clean_json_response(raw))
                                    score = max(0.0, min(10.0, float(evaluation["score"])))
                                    evaluation["score"] = score

                                    st.session_state["practice_answers"][current] = answer
                                    st.session_state["practice_evaluations"][current] = evaluation
                                    st.rerun()
                                except Exception as error:
                                    st.error(f"Evaluation error: {error}")
                else:
                    evaluation = st.session_state["practice_evaluations"][current]
                    st.subheader("📋 Your Result")
                    st.metric("Your Score", f"{evaluation['score']:.1f}/10")

                    st.write("**Your Answer:**")
                    st.write(st.session_state["practice_answers"].get(current, ""))

                    st.success(f"**AI Feedback:** {evaluation.get('feedback', 'No feedback available.')}")

                    with st.expander("✅ View Correct Answer"):
                        st.write(evaluation.get("correct_answer", "Not provided."))

                    with st.expander("💡 Understand the Explanation"):
                        st.write(evaluation.get("explanation", "Not provided."))

                    st.info(
                        f"**How to improve:** "
                        f"{evaluation.get('improvement', 'Keep practising.')}"
                    )

                    if current < len(questions) - 1:
                        if st.button("Next Question ➡️", key="practice_next"):
                            st.session_state["practice_current_q"] += 1
                            st.rerun()
                    else:
                        if st.button("Finish Practice 🎉", key="practice_finish"):
                            st.session_state["practice_active"] = False
                            st.session_state["practice_completed"] = True
                            st.rerun()

        if st.session_state["practice_completed"]:
            evaluations = list(st.session_state["practice_evaluations"].values())

            if evaluations:
                average = sum(item["score"] for item in evaluations) / len(evaluations)
                st.divider()
                st.success("🎉 Practice Session Completed!")
                st.metric("Final Practice Score", f"{average:.1f}/10")
                st.write(f"Questions completed: {len(evaluations)}/5")
                st.subheader("📊 Practice Summary")

                for index, evaluation in enumerate(evaluations, 1):
                    with st.expander(
                        f"Question {index} — Score: {evaluation['score']:.1f}/10"
                    ):
                        st.write(
                            st.session_state["practice_questions"][index - 1]["question"]
                        )
                        st.write("Feedback:", evaluation.get("feedback", "No feedback."))

                st.info(
                    "Keep practising to improve your knowledge and interview performance!"
                )

    # ================================
    # MOCK INTERVIEW
    # ================================
    elif menu == "🎤 Mock Interview":
        st.subheader("🎤 Mock Interview Session")

        role = st.text_input(
            "Role",
            value=st.session_state.get("target_role", "Python Developer"),
            key="mock_role",
        )
        qtype = st.selectbox(
            "Question Type",
            ["Technical", "HR"],
            key="mock_qtype_select",
        )

        if st.button("Start New Interview"):
            if not st.session_state.get("user_id"):
                st.warning("Please create or load your profile first!")
                st.stop()

            with st.spinner("Preparing questions..."):
                try:
                    if qtype == "Technical":
                        raw = generate_technical_questions(
                            role,
                            "0-2 Years",
                            st.session_state.get("skills", role),
                        )
                    else:
                        raw = generate_hr_questions()

                    result = json.loads(clean_json_response(raw))
                    generated_questions = result.get("questions", [])

                    if len(generated_questions) < 5:
                        raise ValueError(
                            "AI generated fewer than 5 questions. Please start again."
                        )

                    st.session_state["mock_questions"] = [
                        item["question"] for item in generated_questions[:5]
                    ]
                    st.session_state["mock_answers"] = []
                    st.session_state["mock_scores"] = []
                    st.session_state["mock_feedback"] = []
                    st.session_state["current_q"] = 0
                    st.session_state["interview_active"] = True
                    st.session_state["interview_user_id"] = st.session_state["user_id"]
                    st.session_state["interview_id"] += 1
                    st.session_state["mock_qtype"] = qtype
                    st.session_state["tab_switched"] = False
                    st.session_state["mock_saved"] = False

                    # Clear the previous interview result when a new one starts.
                    st.session_state["final_scores"] = []
                    st.session_state["final_questions"] = []
                    st.session_state["final_answers"] = []

                    st.rerun()
                except Exception as error:
                    st.error(f"Error preparing interview: {error}")

        if (
            st.session_state.get("interview_active", False)
            and st.session_state.get("mock_questions")
        ):
            # Enforce a hard five-question limit, including stale session state.
            questions = list(st.session_state["mock_questions"][:5])
            st.session_state["mock_questions"] = questions

            # Keep any leftover state from an older run within the same five-question limit.
            st.session_state["mock_answers"] = st.session_state["mock_answers"][:5]
            st.session_state["mock_scores"] = st.session_state["mock_scores"][:5]
            st.session_state["mock_feedback"] = st.session_state["mock_feedback"][:5]

            current = min(max(int(st.session_state["current_q"]), 0), 5)
            st.session_state["current_q"] = current

            # The timer is rendered only while Questions 1 through 5 are active.
            # At question index 5, the completion branch runs and no timer is created.
            if current < 5 and current < len(questions):
                tab_event = tab_monitor(
                    key=f"tab_monitor_{st.session_state.get('interview_id', 0)}",
                    question_index=current,
                    duration=90,
                )

                if tab_event == "tab_switched":
                    st.session_state["interview_active"] = False
                    st.session_state["tab_switched"] = True
                    st.session_state["mock_questions"] = []
                    st.session_state["current_q"] = 0
                    st.session_state["final_scores"] = []
                    st.session_state["final_questions"] = []
                    st.session_state["final_answers"] = []
                    st.error(
                        "❌ Interview Cancelled! Tab switching detected. "
                        "This interview cannot be resumed."
                    )
                    st.stop()

                st.progress(current / 5)
                st.info(
                    f"**Question {current + 1}/5:** "
                    f"{questions[current]}"
                )

                answer = st.text_area(
                    "Your Answer",
                    key=f"answer_{st.session_state['interview_id']}_{current}",
                    height=150,
                )

                time_up = (
                    isinstance(tab_event, dict)
                    and tab_event.get("event") == "time_up"
                    and tab_event.get("question_index") == current
                )

                submit_clicked = st.button(
                    "Submit Answer",
                    key=f"mock_submit_{st.session_state['interview_id']}_{current}",
                )

                if time_up or submit_clicked:
                    if not answer.strip():
                        if time_up:
                            st.session_state["mock_answers"].append(
                                "No answer — Time Up!"
                            )
                            st.session_state["mock_scores"].append(0)
                            st.session_state["mock_feedback"].append(
                                "Time Up! No answer submitted."
                            )
                            st.session_state["current_q"] += 1
                            st.rerun()
                        else:
                            st.warning(
                                "⚠️ Please type your answer before submitting!"
                            )
                    else:
                        with st.spinner("Evaluating your answer..."):
                            try:
                                raw = evaluate_answer(
                                    questions[current],
                                    answer,
                                    st.session_state["mock_qtype"],
                                )
                                eval_result = json.loads(clean_json_response(raw))
                                score = max(
                                    0.0,
                                    min(10.0, float(eval_result["score"])),
                                )

                                st.session_state["mock_answers"].append(answer)
                                st.session_state["mock_scores"].append(score)
                                st.session_state["mock_feedback"].append(
                                    eval_result.get(
                                        "feedback",
                                        "No feedback available.",
                                    )
                                )
                                st.session_state["current_q"] += 1
                                st.rerun()
                            except Exception as error:
                                st.error(f"Evaluation error: {error}")

            else:
                # Completion branch: no timer component is rendered here.
                st.success("🎉 Mock Interview Complete!")
                st.session_state["interview_active"] = False

                if st.session_state["mock_scores"]:
                    average_score = (
                        sum(st.session_state["mock_scores"])
                        / len(st.session_state["mock_scores"])
                    )

                    st.metric("Average Score", f"{average_score:.1f}/10")

                    st.session_state["final_scores"] = list(
                        st.session_state["mock_scores"]
                    )
                    st.session_state["final_questions"] = list(
                        st.session_state["mock_questions"]
                    )
                    st.session_state["final_answers"] = list(
                        st.session_state["mock_answers"]
                    )

                    # Save this completed interview once.
                    if not st.session_state.get("mock_saved", False):
                        try:
                            session_id = save_session(
                                st.session_state["interview_user_id"],
                                st.session_state["mock_qtype"],
                                average_score,
                            )

                            for index, question in enumerate(
                                st.session_state["mock_questions"]
                            ):
                                question_id = save_question(
                                    session_id,
                                    question,
                                    st.session_state["mock_qtype"],
                                )
                                save_answer(
                                    question_id,
                                    st.session_state["mock_answers"][index],
                                    st.session_state["mock_scores"][index],
                                    st.session_state["mock_feedback"][index],
                                )

                            st.session_state["mock_saved"] = True
                            st.success(
                                "✅ Interview saved to Progress Tracking!"
                            )
                        except Exception as error:
                            st.error(f"Database save error: {error}")

        # ================================
        # INTERVIEW RESULT
        # ================================
        if (
            not st.session_state.get("interview_active", False)
            and not st.session_state.get("tab_switched", False)
            and st.session_state.get("mock_feedback")
            and st.session_state.get("final_scores")
        ):
            st.subheader("Interview Result")

            for index, feedback in enumerate(st.session_state["mock_feedback"]):
                with st.expander(f"Question {index + 1} - Result"):
                    if index < len(st.session_state["final_questions"]):
                        st.write(st.session_state["final_questions"][index])
                    st.write(
                        "Your Answer:",
                        st.session_state["final_answers"][index]
                        if index < len(st.session_state["final_answers"])
                        else "",
                    )
                    st.write(
                        "Score:",
                        st.session_state["final_scores"][index]
                        if index < len(st.session_state["final_scores"])
                        else 0,
                    )
                    st.write("Feedback:", feedback)

    # ================================
    # PERFORMANCE DASHBOARD
    # ================================
    elif menu == "📊 Performance Dashboard":
        st.subheader("📊 Performance Dashboard")

        if st.session_state.get("final_scores"):
            scores = st.session_state["final_scores"]
            questions = st.session_state["final_questions"]
            answers = st.session_state["final_answers"]
            average_score = sum(scores) / len(scores)

            st.metric("Overall Score", f"{average_score:.1f}/10")

            with st.spinner("Analyzing performance..."):
                try:
                    raw = generate_performance_analysis(scores, questions, answers)
                    result = json.loads(clean_json_response(raw))

                    col1, col2 = st.columns(2)

                    with col1:
                        st.success("💪 Strong Areas")
                        for area in result.get("strong_areas", []):
                            st.write(f"✅ {area}")

                    with col2:
                        st.error("📈 Weak Areas")
                        for area in result.get("weak_areas", []):
                            st.write(f"❌ {area}")

                    st.subheader("💡 Improvement Suggestions")
                    for suggestion in result.get("improvement_suggestions", []):
                        st.write(f"• {suggestion}")

                    st.info(
                        f"**Summary:** "
                        f"{result.get('summary', 'No summary available.')}"
                    )
                except Exception as error:
                    st.error(f"Error: {error}")
        else:
            st.info(
                "Complete a Mock Interview first to see your performance!"
            )

    # ================================
    # PROGRESS TRACKING
    # ================================
    elif menu == "📈 Progress Tracking":
        st.subheader("📈 Progress Tracking")
        user_id = st.session_state.get("user_id")

        if not user_id:
            st.info("Load your profile from the sidebar first.")
        else:
            st.write(f"👤 **{st.session_state.get('user_name', '')}**")
            sessions = get_user_sessions(user_id) or []

            if not sessions:
                st.info(
                    "No interview history yet. Complete a Mock Interview first."
                )
            else:
                sorted_sessions = sorted(
                    sessions,
                    key=lambda session: session[4] or "",
                )

                scores = [
                    float(session[3])
                    for session in sorted_sessions
                    if session[3] is not None
                ]

                if scores:
                    st.metric(
                        "Overall Average",
                        f"{sum(scores) / len(scores):.1f}/10",
                    )
                    st.subheader("Interview Score Progress")
                    st.line_chart({"Interview Score": scores})

                st.subheader("Previous Interview History")

                # Show newest sessions first in the history list.
                for session in reversed(sessions):
                    session_id = session[0]
                    session_type = session[2]
                    total_score = session[3]
                    created_at = session[4]

                    with st.expander(
                        f"{session_type} Interview — {created_at}"
                    ):
                        if total_score is not None:
                            st.metric(
                                "Average Score",
                                f"{float(total_score):.1f}/10",
                            )

                        details = get_session_details(session_id) or []

                        if not details:
                            st.caption("No question details were saved for this session.")

                        for index, row in enumerate(details, 1):
                            st.write(f"**Q{index}:** {row[0]}")
                            st.write("Your Answer:", row[2])
                            st.write("Score:", row[3])
                            st.write("Feedback:", row[4])
                            st.divider()


if __name__ == "__main__":
    main()
