from fastapi.middleware.cors import CORSMiddleware
import traceback
from fastapi import Request, FastAPI
from groq import Groq
import os
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles  # Fixed import

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
templates = Jinja2Templates(directory="templates")

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def form_page(request: Request):
    return templates.TemplateResponse("index.html", {
    "request": request});
    

@app.post("/generatePost/")
async def generate_post(request: Request):
  try:

    form = await request.form()

    role = form.get("role", "")
    role_other = form.get("role_other", "")
    tone = form.get("tone", "")
    purpose = form.get("purpose", "")
    highlights = form.get("highlights", "")
    gratitude = form.get("gratitude", "")
    tags = form.get("tags", "")
    resources = form.get("resources", "")
    date = form.get("date", "")
    reflection = form.get("reflection", "")
    cta = form.get("cta", "")
    hashtags = form.get("hashtags", "")
    extras = form.get("extras", "")
    insight = form.get("insight", "")

    print("Form data received:", dict(form))

    final_role = role_other if role == "others" and role_other else role

    prompt = f"""
You are a professional LinkedIn content writer.

Your task is to craft an *authentic and engaging LinkedIn post* for a professional audience, based on the inputs below.

*Instructions:*
- Start with a compelling hook — one sentence that grabs attention emotionally or intellectually.
- Follow the hook with *bullet points* that clearly break down the key points, highlights, or story.
- Keep the tone *human, relatable, and professional* — like a real person sharing their experience.
- Avoid overused phrases like “excited to share” or “thrilled to announce.”
- Use the specified tone: {tone.lower()}.
- Do *not* make up any information not explicitly provided.
- End with a soft CTA or thoughtful close, only if applicable.
- Do *not* mention that this was AI-generated.

*MAIN INPUTS:*
- Role: {final_role}
- Purpose: {purpose}
- Highlights or Announcement: {highlights}
- Tone : {tone}

*ADDITIONAL CONTEXT (include only if helpful):*
"""

    optional_fields = {
        "Key Challenges or Insights": insight,
        "People or Groups to Thank": gratitude,
        "Tagged Individuals or Companies": tags,
        "Relevant Resources or Links": resources,
        "Timeline or Key Dates": date,
        "Personal Reflection or Story": reflection,
        "Clear Call-To-Action": cta,
        "Relevant Hashtags": hashtags,
        "Any Additional Notes": extras,
    }

    for label, value in optional_fields.items():
        if value:
            prompt += f"- {label}: {value}\n"

    prompt += f"""
Guidelines:
- Write in short, skimmable paragraphs.
- Avoid overused phrases like "excited to announce" or "game-changer."
- Use a {tone.lower()} tone — professional, but human and conversational.
- Start with a strong hook and end with a natural close or soft CTA (if applicable).
- If the information provided is incomplete or vague:
  - Do NOT add fake details or assumptions.
  - Instead, either:
    a) Generate a short post using only the available details, OR
    b) Clearly respond that more context is needed to create a meaningful LinkedIn post.
"""

    print("Generated prompt:", prompt)

    # Call Groq API
    client = Groq(api_key=GROQ_API_KEY)
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=256,
        temperature=0.8
    )

    print("API response received:", response)
    linkedin_post = response.choices[0].message.content.strip()

    return templates.TemplateResponse("post_result.html", {
        "request": request,
        "linkedin_post": linkedin_post,
        "topic": purpose or highlights or final_role  # for display
    })
  except Exception as e:
        print("🚨 BACKEND ERROR 🚨")
        traceback.print_exc()
        return templates.TemplateResponse("post_result.html", {
            "request": request,
            "linkedin_post": f"❌ Error: {str(e)}",
            "topic": "Error"
        })