"""Gemini Health App - estimate calories from a food photo (google-genai SDK + Streamlit)."""
import os
from typing import List

import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image
from pydantic import BaseModel, Field

load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-flash-lite-latest")

SYSTEM_PROMPT = """You are an expert nutritionist. Look at the food image and:
1. Identify every visible food item.
2. Estimate a realistic portion size and calories for each item.
3. Give the total calories.
4. Add 2-3 short, practical health notes.
If the image has no food, return an empty items list, total_calories 0,
and say so in health_notes. Be honest that values are estimates."""


class FoodItem(BaseModel):
    name: str = Field(description="Food item name")
    portion: str = Field(description="Estimated portion, e.g. '1 cup' or '2 slices'")
    calories: int = Field(description="Estimated calories (kcal) for this portion")


class CalorieReport(BaseModel):
    items: List[FoodItem]
    total_calories: int
    health_notes: List[str]


@st.cache_resource
def get_client() -> genai.Client:
    api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY not found. Add it to your .env file.")
    return genai.Client(api_key=api_key)


def analyze_image(image_bytes: bytes, mime_type: str, user_note: str) -> CalorieReport:
    client = get_client()
    contents = [
        types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
        user_note.strip() or "Analyze this meal.",
    ]
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            response_mime_type="application/json",
            response_schema=CalorieReport,
            temperature=0.2,
        ),
    )
    if response.parsed is None:
        raise ValueError("The model returned no structured result. Please try again.")
    return response.parsed


# ---------------- UI ----------------
st.set_page_config(page_title="Gemini Health App", page_icon="🥗", layout="centered")
st.title("🥗 Gemini Health App")
st.caption("Upload a photo of your meal and get an estimated calorie breakdown.")

with st.sidebar:
    st.header("About")
    st.write(f"Model: `{MODEL_NAME}`")
    st.write("Tip: use a clear, well-lit photo and mention portion sizes in the note for better estimates.")

user_note = st.text_input(
    "Optional note", placeholder="e.g. 2 rotis, small bowl of dal, no oil"
)
uploaded_file = st.file_uploader("Choose an image...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    st.image(Image.open(uploaded_file), caption="Uploaded image", width="stretch")

if st.button("Tell me the total calories", type="primary", disabled=uploaded_file is None):
    try:
        with st.spinner("Analyzing your meal..."):
            report = analyze_image(uploaded_file.getvalue(), uploaded_file.type, user_note)

        st.subheader("Result")
        st.metric("Total calories (estimate)", f"{report.total_calories} kcal")

        if report.items:
            df = pd.DataFrame([i.model_dump() for i in report.items])
            df.columns = ["Item", "Portion", "Calories (kcal)"]
            df.index = df.index + 1
            st.dataframe(df, width="stretch")

        if report.health_notes:
            st.subheader("Health notes")
            for note in report.health_notes:
                st.markdown(f"- {note}")

        st.caption("Estimates only, not medical or dietary advice.")
    except Exception as e:
        st.error(f"Something went wrong: {e}")
elif uploaded_file is None:
    st.info("Upload an image to get started.")
