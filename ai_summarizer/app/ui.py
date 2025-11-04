import streamlit as st
import requests

st.set_page_config(page_title="AI Content Summarizer", page_icon="🧠")

st.title("🧠 AI Content Summarizer")
st.markdown("Enter a **URL** or paste any **text** to get a quick summary using your FastAPI + Hugging Face backend.")

# User inputs
url = st.text_input("Enter article URL (optional):")
text = st.text_area("Or paste your text here:", height=200)

if st.button("Summarize"):
    if not url and not text:
        st.warning("Please enter a URL or text to summarize.")
    else:
        with st.spinner("Summarizing... ⏳"):
            try:
                response = requests.post(
                    "http://127.0.0.1:8000/summarize",  # your FastAPI endpoint
                    json={"url": url if url else None, "text": text if text else None},
                    timeout=60
                )
                if response.status_code == 200:
                    data = response.json()
                    if "summary" in data:
                        st.success("✅ Summary generated!")
                        st.write(data["summary"])
                    elif "error" in data:
                        st.error(f"⚠️ {data['error']}")
                    else:
                        st.error(f"Unexpected response: {data}")
                else:
                    st.error(f"❌ API error: {response.status_code}")
            except Exception as e:
                st.error(f"Error calling API: {e}")
