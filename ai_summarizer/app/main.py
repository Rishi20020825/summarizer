from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import os


app = FastAPI()


load_dotenv()
HF_API_KEY = os.getenv("HF_API_KEY")

class SummaryRequest(BaseModel):
    url: str | None = None
    text: str | None = None

@app.get("/")
def home():
    return {"message": "Welcome to the AI Summarizer App!"}

@app.post("/summarize")
def summarize(request: SummaryRequest):
    if not request.url and not request.text:
        raise HTTPException(status_code=400, detail="Either 'url' or 'text' must be provided.")

    # Fetch or use text
    if request.text:
        content = request.text
    else:
        try:
            res = requests.get(request.url, timeout=10)
            soup = BeautifulSoup(res.text, "html.parser")
            content = " ".join([p.get_text() for p in soup.find_all("p")])
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to fetch URL: {e}")

    # Hugging Face API
    try:
        headers = {"Authorization": f"Bearer {HF_API_KEY}"}
        payload = {"inputs": content[:3000]}  # limit text length
        response = requests.post(
            "https://router.huggingface.co/hf-inference/models/sshleifer/distilbart-cnn-12-6",

            headers=headers,
            json=payload,
        )

        data = response.json()
        print("DEBUG Response:", data)  # 👈 see real response in terminal

        # Check if summary exists
        if isinstance(data, list) and "summary_text" in data[0]:
            return {"summary": data[0]["summary_text"]}
        elif "error" in data:
            raise HTTPException(status_code=500, detail=f"HuggingFace error: {data['error']}")
        else:
            raise HTTPException(status_code=500, detail=f"Unexpected response: {data}")

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to summarize: {e}")
