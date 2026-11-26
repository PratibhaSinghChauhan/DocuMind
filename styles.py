
import streamlit as st


def apply_custom_css():
    """Injects the complete responsive Lavender & Deep Navy SaaS theme via st.html."""
    st.html(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: #14133B;
        }

        /* 1. App background */
        .stApp {
            background-color: #F4F5FF;
        }

        /* 2. Continuous top navbar (Streamlit's own header) */
        header[data-testid="stHeader"] {
            background: #FFFFFF !important;
            border-bottom: 1px solid #DCDFFA;
            box-shadow: 0 2px 12px rgba(20, 19, 59, 0.06);
        }

        .stAppDeployButton,
        [data-testid="stMainMenu"] {
            display: none !important;
        }

        /* Navbar links: plain text, underline on the active page */
        [data-testid="stTopNavLink"] {
            background: transparent !important;
            border-radius: 0 !important;
            border-bottom: 3px solid transparent;
            padding: 0.5rem 0.9rem !important;
        }

        [data-testid="stTopNavLink"] span {
            color: #2A2959 !important;
            font-weight: 600 !important;
        }

        [data-testid="stTopNavLink"]:hover,
        [data-testid="stTopNavLink"][aria-current="page"] {
            border-bottom-color: #4F46E5;
        }

        [data-testid="stTopNavLink"][aria-current="page"] span {
            color: #4F46E5 !important;
        }

        /* Mobile menu (Streamlit sidebar) */
        section[data-testid="stSidebar"] {
            background: #FFFFFF;
        }

        [data-testid="stSidebarNavLink"] {
            border-radius: 10px !important;
            padding: 0.65rem 0.8rem !important;
            margin-bottom: 4px;
        }

        [data-testid="stSidebarNavLink"] span {
            color: #14133B !important;
            font-weight: 600 !important;
        }

        [data-testid="stSidebarNavLink"][aria-current="page"] {
            background: #E4E1FF !important;
        }

        [data-testid="stSidebarNavLink"][aria-current="page"] span {
            color: #4F46E5 !important;
        }

        /* 3. Buttons */
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button {
            background-color: #4F46E5 !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.55rem 1.2rem !important;
            font-weight: 600 !important;
        }

        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button:hover {
            background-color: #3D35C7 !important;
        }

        .stButton > button[kind="primary"] p,
        .stFormSubmitButton > button p {
            color: #FFFFFF !important;
        }

        .stButton > button[kind="secondary"] {
            background-color: #FFFFFF !important;
            color: #14133B !important;
            border: 1px solid #DCDFFA !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
        }

        .stButton > button[kind="secondary"] p {
            color: #14133B !important;
        }

        /* 4. Typography & Cards */
        h1, h2, h3, h4, h5, h6 {
            color: #14133B !important;
            font-weight: 700 !important;
        }

        .stMarkdown p, .stMarkdown li {
            color: #1E1D4B !important;
        }

        code {
            background-color: #EAE8FF !important;
            color: #3E32C9 !important;
            padding: 2px 6px !important;
            border-radius: 6px !important;
            font-weight: 600 !important;
        }

        [class*="st-key-hero"] {
            background: linear-gradient(115deg, #FFFFFF 0%, #EEF0FF 55%, #DEDBFF 100%);
            border: 1px solid #DCDFFA;
            border-radius: 20px;
            padding: clamp(20px, 4vw, 48px);
            margin-bottom: 28px;
        }

        .hero-title {
            font-size: clamp(44px, 7vw, 72px);
            font-weight: 800;
            color: #14133B;
            line-height: 1.05;
            letter-spacing: -1.5px;
            margin-bottom: 14px;
        }

        .hero-title span {
            color: #4F46E5;
        }

        .hero-heading {
            font-size: clamp(21px, 2.6vw, 30px);
            font-weight: 700;
            color: #14133B;
            line-height: 1.25;
            margin-bottom: 14px;
        }

        .hero-subtitle {
            font-size: clamp(15px, 1.6vw, 17px);
            color: #363566;
            line-height: 1.6;
            max-width: 460px;
            margin-bottom: 10px;
        }

        .saas-card {
            background-color: #FFFFFF;
            padding: 22px;
            border-radius: 16px;
            border: 1px solid #E0E2FA;
            box-shadow: 0 4px 16px rgba(20, 19, 59, 0.05);
            margin-bottom: 16px;
        }

        .saas-card h3, .saas-card h4 {
            color: #14133B !important;
            margin-top: 0;
            margin-bottom: 8px;
        }

        .saas-card p {
            color: #2A2959 !important;
            font-size: 15px;
            line-height: 1.6;
            margin-bottom: 0;
        }

        /* 5. Metric Boxes & Chat Bubbles */
        .stat-box {
            background-color: #FFFFFF;
            border: 1px solid #DCDFFA;
            border-radius: 12px;
            padding: 12px 14px;
            text-align: center;
            margin-bottom: 8px;
        }

        .stat-label {
            font-size: 12px;
            font-weight: 600;
            text-transform: uppercase;
            color: #4A497A !important;
        }

        .stat-value {
            font-size: 20px;
            font-weight: 800;
            color: #14133B !important;
            margin-top: 4px;
        }

        .chat-row-user {
            display: flex;
            justify-content: flex-end;
            margin-bottom: 16px;
        }

        .chat-bubble-user {
            background-color: #4F46E5;
            color: #FFFFFF !important;
            padding: 14px 18px;
            border-radius: 18px 18px 4px 18px;
            max-width: 75%;
            font-size: 15px;
            line-height: 1.5;
            box-shadow: 0 2px 8px rgba(79, 70, 229, 0.2);
        }

        .chat-row-ai {
            display: flex;
            justify-content: flex-start;
            margin-bottom: 18px;
        }

        .chat-bubble-ai {
            background-color: #FFFFFF;
            color: #111033 !important;
            padding: 18px 22px;
            border-radius: 18px 18px 18px 4px;
            max-width: 85%;
            border: 1px solid #DCDFFA;
            box-shadow: 0 4px 14px rgba(20, 19, 59, 0.05);
            font-size: 15.5px;
            line-height: 1.65;
        }

        .citation-bar {
            margin-top: 12px;
            padding-top: 10px;
            border-top: 1px solid #EAEBFD;
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            align-items: center;
        }

        .citation-label {
            font-size: 12.5px;
            font-weight: 700;
            color: #3B396B !important;
            margin-right: 4px;
        }

        .citation-pill {
            background-color: #EEF0FF;
            color: #3E32C9 !important;
            border: 1px solid #D1D5FF;
            font-size: 12px;
            font-weight: 600;
            padding: 3px 10px;
            border-radius: 12px;
        }

        .pipeline-step {
            background-color: #FFFFFF;
            border-left: 5px solid #4F46E5;
            border: 1px solid #E0E2FA;
            border-left-width: 5px;
            border-radius: 12px;
            padding: 18px 22px;
            margin-bottom: 12px;
        }

        .pipeline-number {
            font-size: 12px;
            font-weight: 700;
            color: #4F46E5 !important;
            text-transform: uppercase;
        }

        /* 6. File Uploader & Inputs */
        [data-testid="stFileUploader"] {
            background-color: #FFFFFF !important;
            border: 1.5px dashed #7C74E8 !important;
            border-radius: 14px !important;
            padding: 14px !important;
        }

        [data-testid="stFileUploaderDropzone"] {
            background-color: #F4F5FF !important;
            border: 1px solid #DCDFFA !important;
            border-radius: 10px !important;
        }

        [data-testid="stFileUploaderDropzone"] * {
            color: #14133B !important;
        }

        [data-testid="stAlert"] {
            background-color: #EEF0FF !important;
            border: 1px solid #C7CBF5 !important;
            border-radius: 10px !important;
        }

        [data-testid="stAlert"] * {
            color: #14133B !important;
        }

        .stTextInput input {
            background-color: #FFFFFF !important;
            color: #14133B !important;
            border: 1.5px solid #C7CBF5 !important;
            border-radius: 10px !important;
        }

        /* Markdown answer bubble */
        [class*="st-key-ai_"] {
            background-color: #FFFFFF;
            border: 1px solid #DCDFFA;
            border-radius: 18px 18px 18px 4px;
            padding: 18px 22px;
            margin-bottom: 18px;
            box-shadow: 0 4px 14px rgba(20, 19, 59, 0.05);
        }

        /* 7. Page width */
        [data-testid="stMainBlockContainer"] {
            max-width: 1200px !important;
            padding: 5.5rem 2.5rem 3rem !important;
        }

        @media (max-width: 899px) {
            [data-testid="stMainBlockContainer"] {
                padding: 4.5rem 1rem 2rem !important;
            }

            [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap !important;
            }

            [data-testid="stColumn"] {
                width: 100% !important;
                flex: 1 1 100% !important;
                min-width: 100% !important;
            }

            .chat-bubble-user {
                max-width: 92%;
            }
        }
        </style>
        """
    )