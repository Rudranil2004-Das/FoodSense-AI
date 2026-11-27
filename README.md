# 🥗 NutriLens

**AI-powered calorie estimation from food photos.** Upload a picture of your meal and NutriLens uses Google Gemini's vision capabilities to identify each item, estimate portions and calories, and give short health notes.

Built with **Python, Streamlit, and the Google Gemini API (`google-genai` SDK)**.

---

## ✨ Features

- 📷 Upload a meal photo (JPG, JPEG, PNG)
- 🍽️ Automatic detection of food items with estimated portions
- 🔥 Calories per item and total calories
- 💡 Short, practical health notes
- ✍️ Optional text note to improve accuracy (e.g. "2 rotis, small bowl of dal")
- 🧾 Structured JSON output (Pydantic schema) rendered as a clean table
- ⚠️ Friendly error handling

## 🧰 Tech Stack

| Layer | Technology |
|-------|------------|
| UI | Streamlit |
| AI model | Gemini (`gemini-flash-lite-latest` by default) |
| SDK | `google-genai` |
| Data handling | Pydantic, Pandas, Pillow |
| Config | python-dotenv |

## 📁 Project Structure

```
gemini_health_app/
├── app.py              # Streamlit app + Gemini logic
├── requirements.txt    # Dependencies
├── .env.example        # Template for environment variables
├── .gitignore
└── README.md
```

## Live Project Images

<img width="1905" height="905" alt="image" src="https://github.com/user-attachments/assets/26e54d52-6c94-41a8-9843-9a4d40a71393" />

<img width="1917" height="888" alt="image" src="https://github.com/user-attachments/assets/6f8119dd-32fd-4b7b-b30d-2dcca13aea6a" />



## 🚀 Getting Started

### 1. Prerequisites
- Python 3.9+
- A free Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey)

### 2. Clone / open the project
```bash
cd gemini_health_app
```

### 3. Create a virtual environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Add your API key
```bash
# Windows
copy .env.example .env
# macOS / Linux
cp .env.example .env
```
Open `.env` and set:
```
GOOGLE_API_KEY=your_api_key_here
```

### 6. Run the app
```bash
streamlit run app.py
```
The app opens at `http://localhost:8501`.

## ⚙️ Configuration

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_API_KEY` | Yes | Your Gemini API key (`GEMINI_API_KEY` also works) |
| `GEMINI_MODEL` | No | Model name, default `gemini-flash-lite-latest` |

## 🖼️ How It Works

1. The uploaded image is read as bytes and sent to Gemini with a nutritionist system prompt.
2. Gemini returns JSON matching a Pydantic schema (`items`, `total_calories`, `health_notes`).
3. Streamlit displays the total as a metric, items in a table, and notes as a list.

## 🛠️ Troubleshooting

| Problem | Fix |
|---------|-----|
| `GOOGLE_API_KEY not found` | Make sure `.env` exists in the project folder and contains your key |
| Model not found / 404 | Set `GEMINI_MODEL=gemini-2.5-flash` in `.env` |
| `429` / quota errors | Wait a minute or check your API quota in AI Studio |
| `ModuleNotFoundError` | Activate the virtual environment and re-run `pip install -r requirements.txt` |

## ⚠️ Disclaimer

Calorie values are AI-generated **estimates** and may be inaccurate. This app is not medical or dietary advice. Consult a qualified professional for health decisions.

## 🔮 Future Improvements

- Macro breakdown (protein, carbs, fat)
- Daily calorie tracking with history
- Multiple images per meal
- Export reports as PDF/CSV

## 📄 License

MIT: free to use and modify.
