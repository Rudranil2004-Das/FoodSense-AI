
import os
import html
from typing import List
from io import BytesIO

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image
from pydantic import BaseModel, Field

# =========================================================
# 1. CONFIGURATION
# =========================================================

load_dotenv()

MODEL_NAME = os.getenv(
    "GEMINI_MODEL",
    "gemini-flash-lite-latest"
)

st.set_page_config(
    page_title="Nourish | AI Food Intelligence",
    page_icon="🍋",
    layout="wide",
    initial_sidebar_state="collapsed"
)


# =========================================================
# 2. HTML RENDERING HELPER
# =========================================================

def render_html(markup: str):
    """
    Remove Markdown-triggering indentation before
    rendering custom HTML in Streamlit.
    """
    markup = "\n".join(
        line.lstrip() for line in markup.splitlines()
    )

    st.markdown(
        markup,
        unsafe_allow_html=True
    )


# =========================================================
# 3. GEMINI BACKEND
# =========================================================

SYSTEM_PROMPT = """
You are an expert nutritionist.

Analyze the food photograph:

1. Identify every visible food item.
2. Estimate realistic portion sizes.
3. Estimate calories for each item.
4. Calculate total calories.
5. Provide 2-3 practical health notes.

If no food is visible, return an empty items list,
total_calories 0, and explain this in health_notes.

Be honest that all values are estimates.
Do not claim exact nutritional measurements.
"""


class FoodItem(BaseModel):
    name: str = Field(
        description="Food item name"
    )

    portion: str = Field(
        description="Estimated portion size"
    )

    calories: int = Field(
        description="Estimated calories in kcal"
    )


class CalorieReport(BaseModel):
    items: List[FoodItem]

    total_calories: int

    health_notes: List[str]


@st.cache_resource
def get_client():

    api_key = (
        os.getenv("GOOGLE_API_KEY")
        or os.getenv("GEMINI_API_KEY")
    )

    if not api_key:
        raise RuntimeError(
            "Gemini API key not found. "
            "Add GOOGLE_API_KEY or GEMINI_API_KEY "
            "to your .env file."
        )

    return genai.Client(api_key=api_key)


def analyze_image(
    image_bytes: bytes,
    mime_type: str,
    user_note: str
) -> CalorieReport:

    client = get_client()

    response = client.models.generate_content(

        model=MODEL_NAME,

        contents=[
            types.Part.from_bytes(
                data=image_bytes,
                mime_type=mime_type
            ),

            user_note.strip()
            or "Analyze this meal."
        ],

        config=types.GenerateContentConfig(

            system_instruction=SYSTEM_PROMPT,

            response_mime_type="application/json",

            response_schema=CalorieReport,

            temperature=0.2
        )
    )

    if response.parsed is None:
        raise ValueError(
            "Unable to generate a structured report. "
            "Please try again."
        )

    return response.parsed


# =========================================================
# 4. CUSTOM CSS
# =========================================================

st.markdown("""
<style>

@import url(
'https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap'
);

:root {
    --bg: #F8F8F3;
    --white: #FFFFFF;
    --green: #183F32;
    --green2: #285E49;
    --sage: #DDE9D9;
    --lime: #D8F078;
    --text: #20342B;
    --muted: #839087;
    --border: #E8EBE4;
}

/* GLOBAL */

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: var(--bg);
    color: var(--text);
}

.block-container {
    max-width: 1180px;
    padding-top: 1.5rem;
    padding-bottom: 4rem;
}

#MainMenu, footer, header {
    visibility: hidden;
}

/* NAVBAR */

.navbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0 24px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 35px;
}

.brand {
    display: flex;
    align-items: center;
    gap: 11px;
    font-size: 22px;
    font-weight: 800;
    color: var(--green);
    letter-spacing: -1px;
}

.brand-icon {
    width: 39px;
    height: 39px;
    display: flex;
    justify-content: center;
    align-items: center;
    background: var(--green);
    border-radius: 13px;
    color: var(--lime);
    font-size: 21px;
}

.nav-right {
    color: var(--muted);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

/* HERO */

.hero {
    background: var(--green);
    border-radius: 27px;
    min-height: 275px;
    padding: 43px 45px;
    position: relative;
    overflow: hidden;
    margin-bottom: 35px;
}

.hero:after {
    content: "✳";
    position: absolute;
    right: 65px;
    top: -80px;
    font-size: 340px;
    color: rgba(255,255,255,0.045);
    transform: rotate(-15deg);
}

.hero-label {
    color: var(--lime);
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 19px;
}

.hero h1 {
    color: #FFFFFF !important;
    font-family: 'Playfair Display', serif;
    font-size: clamp(34px, 5vw, 52px) !important;
    line-height: 1.12;
    font-weight: 600 !important;
    max-width: 650px;
    margin: 0;
}

.hero h1 span {
    color: var(--lime);
    font-style: italic;
}

.hero p {
    color: #C5D7CC;
    font-size: 14px;
    line-height: 1.8;
    max-width: 480px;
    margin-top: 16px;
}

.hero-tag {
    position: absolute;
    bottom: 35px;
    right: 38px;
    background: var(--lime);
    color: var(--green);
    padding: 12px 18px;
    border-radius: 30px;
    font-size: 11px;
    font-weight: 800;
    z-index: 2;
}

/* SECTION HEADINGS */

.eyebrow {
    color: #829087;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 8px;
}

.section-title {
    font-family: 'Playfair Display', serif;
    font-size: 29px;
    font-weight: 600;
    color: var(--green);
    margin-bottom: 7px;
}

.section-description {
    color: var(--muted);
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 20px;
}

/* UPLOAD PANEL */

.upload-panel {
    background: white;
    border: 1px solid var(--border);
    border-radius: 21px;
    padding: 25px;
    min-height: 190px;
}

.upload-icon {
    width: 58px;
    height: 58px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #EDF4E9;
    border-radius: 18px;
    font-size: 27px;
    margin-bottom: 17px;
}

.upload-heading {
    color: var(--green);
    font-size: 19px;
    font-weight: 800;
    margin-bottom: 6px;
}

.upload-sub {
    color: var(--muted);
    font-size: 12px;
    line-height: 1.7;
}

/* HOW IT WORKS */

.info-panel {
    background: #EAF0E5;
    border-radius: 21px;
    padding: 27px;
    min-height: 280px;
}

.info-title {
    color: var(--green);
    font-family: 'Playfair Display', serif;
    font-size: 23px;
    margin-bottom: 23px;
}

.step {
    display: flex;
    gap: 15px;
    margin-bottom: 20px;
}

.step-number {
    background: var(--green);
    color: var(--lime);
    min-width: 32px;
    height: 32px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 11px;
    font-size: 12px;
    font-weight: 800;
}

.step-content b {
    color: var(--green);
    font-size: 13px;
}

.step-content p {
    color: #738175;
    font-size: 11px;
    margin-top: 4px;
}

/* INPUTS */

[data-testid="stFileUploader"] {
    background: #F9FAF6;
    border: 1px dashed #B5C7B4;
    border-radius: 15px;
    padding: 12px;
}

[data-testid="stFileUploader"] section {
    border: none;
}

.stTextInput input {
    border: 1px solid var(--border);
    border-radius: 11px;
    background: #FAFBF8;
    min-height: 45px;
}

.stButton > button {
    background: var(--green);
    color: white;
    border: none;
    border-radius: 12px;
    min-height: 49px;
    font-weight: 700;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #2C654D;
    color: var(--lime);
    border: none;
}

.stButton > button:disabled {
    background: #A5B5A8;
    color: white;
}

.stDownloadButton > button {
    background: var(--lime);
    color: var(--green);
    border: none;
    border-radius: 11px;
    font-weight: 800;
}

/* RESULTS */

.result-hero {
    background: var(--green);
    border-radius: 23px;
    padding: 29px;
    color: white;
    min-height: 185px;
}

.result-label {
    font-size: 10px;
    letter-spacing: 2px;
    color: #B8D3BF;
    font-weight: 800;
}

.result-number {
    font-size: 58px;
    font-weight: 800;
    color: var(--lime);
    letter-spacing: -3px;
    margin: 9px 0 0;
}

.result-unit {
    color: #C7D7CB;
    font-size: 13px;
}

.result-side {
    background: #EAF0E5;
    border-radius: 23px;
    padding: 27px;
    min-height: 185px;
}

.result-side h3 {
    font-family: 'Playfair Display', serif;
    color: var(--green);
    font-size: 24px;
}

.result-side p {
    color: #728076;
    font-size: 13px;
    line-height: 1.8;
}

/* FOOD ROWS */

.food-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: white;
    border: 1px solid var(--border);
    border-radius: 15px;
    padding: 17px 20px;
    margin-bottom: 10px;
}

.food-name {
    color: var(--green);
    font-size: 14px;
    font-weight: 800;
}

.food-portion {
    color: #929D94;
    font-size: 11px;
    margin-top: 5px;
}

.food-calories {
    color: var(--green);
    font-size: 19px;
    font-weight: 800;
    text-align: right;
}

.food-unit {
    color: var(--muted);
    font-size: 10px;
    text-align: right;
}

/* HEALTH INSIGHTS */

.insight {
    background: #EDF3E9;
    border-radius: 14px;
    padding: 18px 20px;
    margin-bottom: 11px;
    color: #3D604C;
    font-size: 13px;
    line-height: 1.7;
}

.insight-label {
    color: #63826A;
    font-size: 10px;
    letter-spacing: 1px;
    font-weight: 800;
    margin-bottom: 7px;
}

/* FOOTER */

.footer {
    border-top: 1px solid var(--border);
    padding-top: 25px;
    margin-top: 55px;
    text-align: center;
    color: #98A399;
    font-size: 11px;
}

/* MOBILE */

@media(max-width: 700px) {

    .hero {
        padding: 28px;
    }

    .hero-tag {
        position: static;
        display: inline-block;
        margin-top: 15px;
    }

    .hero:after {
        right: -100px;
    }

    .navbar {
        margin-bottom: 22px;
    }

    .result-number {
        font-size: 46px;
    }

    .nav-right {
        font-size: 9px;
    }
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# 5. NAVBAR
# =========================================================

render_html("""
<div class="navbar">

    <div class="brand">
        <div class="brand-icon">✳</div>
        NOURISH.
    </div>

    <div class="nav-right">
        AI FOOD INTELLIGENCE &nbsp; · &nbsp; GEMINI VISION
    </div>

</div>
""")


# =========================================================
# 6. HERO SECTION
# =========================================================

render_html("""
<div class="hero">

    <div class="hero-label">
        YOUR PERSONAL AI NUTRITION COMPANION
    </div>

    <h1>
        Eat better.<br>
        Feel <span>better.</span>
    </h1>

    <p>
        Discover what's on your plate. Turn a simple food
        photograph into an intelligent calorie breakdown
        and practical nutrition insights.
    </p>

    <div class="hero-tag">
        ✦ POWERED BY GEMINI AI
    </div>

</div>
""")


# =========================================================
# 7. UPLOAD SECTION
# =========================================================

render_html("""
<div class="eyebrow">01 — GET STARTED</div>

<div class="section-title">
    What's on your plate?
</div>

<div class="section-description">
    Upload your meal and let AI do the nutritional analysis.
</div>
""")

upload_col, guide_col = st.columns(
    [1.2, 0.8],
    gap="large"
)


# LEFT: UPLOAD

with upload_col:

    render_html("""
    <div class="upload-panel">

        <div class="upload-icon">📷</div>

        <div class="upload-heading">
            Your meal, your insights.
        </div>

        <div class="upload-sub">
            Upload a clear photo of your breakfast,
            lunch, dinner or snack. We'll identify
            the visible food items and estimate their calories.
        </div>

    </div>
    """)

    uploaded_file = st.file_uploader(
        "Choose your food photograph",
        type=["jpg", "jpeg", "png"],
        label_visibility="collapsed"
    )

    user_note = st.text_input(
        "Meal details (optional)",
        placeholder="e.g. 2 rotis, one bowl of dal, homemade..."
    )

    if uploaded_file:

        image = Image.open(
            BytesIO(uploaded_file.getvalue())
        )

        st.image(
            image,
            caption="YOUR SELECTED MEAL",
            use_container_width=True
        )

    analyze_button = st.button(
        "✳  Analyse My Meal",
        disabled=uploaded_file is None,
        use_container_width=True
    )


# RIGHT: INSTRUCTIONS

with guide_col:

    render_html("""
    <div class="info-panel">

        <div class="info-title">
            A little insight<br>
            goes a long way.
        </div>

        <div class="step">

            <div class="step-number">01</div>

            <div class="step-content">
                <b>Upload your meal</b>
                <p>Choose a clear food photograph.</p>
            </div>

        </div>

        <div class="step">

            <div class="step-number">02</div>

            <div class="step-content">
                <b>Let AI recognise it</b>
                <p>Gemini identifies food and portions.</p>
            </div>

        </div>

        <div class="step">

            <div class="step-number">03</div>

            <div class="step-content">
                <b>Understand your food</b>
                <p>Explore calories and health insights.</p>
            </div>

        </div>

    </div>
    """)


# =========================================================
# 8. IMAGE ANALYSIS
# =========================================================

if analyze_button and uploaded_file:

    try:

        with st.spinner(
            "✳ Analysing your meal with Gemini..."
        ):

            report = analyze_image(
                uploaded_file.getvalue(),
                uploaded_file.type,
                user_note
            )

            st.session_state["report"] = report

    except Exception as error:

        st.error(
            f"Analysis failed: {error}"
        )


# =========================================================
# 9. RESULTS SECTION
# =========================================================

if "report" in st.session_state:

    report = st.session_state["report"]

    st.markdown("---")

    render_html("""
    <div class="eyebrow">02 — YOUR ANALYSIS</div>

    <div class="section-title">
        Your plate, decoded.
    </div>

    <div class="section-description">
        Here's what our AI nutrition assistant discovered.
    </div>
    """)

    if not report.items:

        st.warning(
            "No food items were identified. "
            "Try uploading another photograph."
        )

    else:

        total = max(
            0,
            report.total_calories
        )

        item_count = len(report.items)

        # -----------------------------------------
        # CALORIE SUMMARY
        # -----------------------------------------

        total_col, summary_col = st.columns(
            [1, 1],
            gap="medium"
        )

        with total_col:

            render_html(f"""
            <div class="result-hero">

                <div class="result-label">
                    ESTIMATED TOTAL ENERGY
                </div>

                <div class="result-number">
                    {total:,}
                </div>

                <div class="result-unit">
                    KILOCALORIES · KCAL
                </div>

            </div>
            """)

        with summary_col:

            render_html(f"""
            <div class="result-side">

                <div class="eyebrow">
                    MEAL OVERVIEW
                </div>

                <h3>
                    {item_count} food items identified
                </h3>

                <p>
                    Your meal has been analysed using
                    Gemini's visual intelligence.
                    Explore the individual food items
                    and their estimated energy values below.
                </p>

            </div>
            """)

        # -----------------------------------------
        # FOOD BREAKDOWN
        # -----------------------------------------

        render_html("""
        <br>

        <div class="eyebrow">
            03 — FOOD BREAKDOWN
        </div>

        <div class="section-title">
            Inside your meal.
        </div>
        """)

        max_calories = max(
            [
                max(0, item.calories)
                for item in report.items
            ] + [1]
        )

        for item in report.items:

            name = html.escape(item.name)
            portion = html.escape(item.portion)

            calories = max(
                0,
                item.calories
            )

            render_html(f"""
            <div class="food-row">

                <div>

                    <div class="food-name">
                        {name}
                    </div>

                    <div class="food-portion">
                        PORTION · {portion}
                    </div>

                </div>

                <div>

                    <div class="food-calories">
                        {calories:,}
                    </div>

                    <div class="food-unit">
                        KCAL
                    </div>

                </div>

            </div>
            """)

            percentage = max(
                0,
                min(
                    100,
                    round(
                        calories / max_calories * 100
                    )
                )
            )

            render_html(f"""
            <div style="
                height:5px;
                background:#E7EDE4;
                border-radius:10px;
                margin:-5px 5px 13px;
                overflow:hidden;
            ">

                <div style="
                    width:{percentage}%;
                    height:5px;
                    background:#709B72;
                    border-radius:10px;
                "></div>

            </div>
            """)

        # -----------------------------------------
        # DETAILED TABLE
        # -----------------------------------------

        df = pd.DataFrame([
            {
                "Food": item.name,
                "Portion": item.portion,
                "Calories (kcal)": item.calories
            }
            for item in report.items
        ])

        with st.expander(
            "View detailed food report"
        ):

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        # -----------------------------------------
        # HEALTH INSIGHTS
        # -----------------------------------------

        render_html("""
        <br>

        <div class="eyebrow">
            04 — SMART INSIGHTS
        </div>

        <div class="section-title">
            A healthier perspective.
        </div>

        <div class="section-description">
            A few practical observations about your meal.
        </div>
        """)

        if report.health_notes:

            for index, note in enumerate(
                report.health_notes,
                1
            ):

                safe_note = html.escape(note)

                render_html(f"""
                <div class="insight">

                    <div class="insight-label">
                        ✳ NUTRITION INSIGHT {index:02d}
                    </div>

                    {safe_note}

                </div>
                """)

        # -----------------------------------------
        # DOWNLOAD REPORT
        # -----------------------------------------

        csv = df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "↓  Download Nutrition Report",
            data=csv,
            file_name="nourish_nutrition_report.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.caption(
            "Note: Image-based calorie values are estimates. "
            "Hidden ingredients, oils and cooking methods can affect "
            "actual calorie content. Not a substitute for professional "
            "dietary advice."
        )


# =========================================================
# 10. FOOTER
# =========================================================

render_html("""
<div class="footer">

    <div style="
        font-size:17px;
        font-weight:800;
        color:#183F32;
        margin-bottom:8px;
    ">
        NOURISH. ✳
    </div>

    Eat mindfully. Live beautifully.

    <br><br>

    Built with Python · Streamlit · Google Gemini

</div>
""")
