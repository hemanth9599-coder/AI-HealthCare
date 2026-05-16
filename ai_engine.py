import google.generativeai as genai
import re

# 🔴 PASTE YOUR GEMINI API KEY HERE
genai.configure(api_key="AIzaSyAOjZTx2iv0aeklOaXXtWfjQWOUOUumkxM")

# ---- auto-select a working Gemini model ----
def get_working_model():
    try:
        for m in genai.list_models():
            if "generateContent" in m.supported_generation_methods:
                return genai.GenerativeModel(m.name)
    except Exception as e:
        print("MODEL LIST ERROR:", e)
    return None

model = get_working_model()

# ---- OTC medicines to highlight ----
MEDICINES = [
    "paracetamol", "ibuprofen", "ors", "cetirizine",
    "cough syrup", "antacid", "aspirin"
]

# ---- format output (bold medicines + emergency + remedies) ----
def format_response(text):

    # 🔹 bold medicine names
    for med in MEDICINES:
        pattern = re.compile(rf"\b({med})\b", re.IGNORECASE)
        text = pattern.sub(r"<b>\1</b>", text)

    # 🔹 emergency detection
    emergency_words = [
        "chest pain","breathing difficulty","unconscious",
        "stroke","severe bleeding","heart attack"
    ]

    if any(w in text.lower() for w in emergency_words):
        text += "<br><br><span style='color:red;font-weight:bold'>🚨 Seek immediate medical attention.</span>"

    # 🔹 add home remedies section
    text += """
<br><br><b>🏡 Recommended Home Remedies:</b>
<ul>
<li>Drink plenty of fluids</li>
<li>Get enough rest</li>
<li>Eat light nutritious food</li>
<li>Monitor symptoms</li>
</ul>
"""

    # convert newlines to HTML
    text = text.replace("\n", "<br>")

    return text


def get_ai_answer(user_message):

    if model is None:
        return "AI model not available. Check API key."

    try:
        prompt=f"""
You are a healthcare assistant chatbot.

Rules:
- Answer only in short bullet points
- Mention common OTC medicines if useful (no dosage)
- Provide safe advice only
- Warn for serious symptoms

User question:
{user_message}
"""

        response = model.generate_content(prompt)

        if hasattr(response, "text") and response.text:
            return format_response(response.text.strip())
        else:
            return "AI returned empty response."

    except Exception as e:
        print("GEMINI ERROR:", e)
        return "Gemini error: " + str(e)