import streamlit as st
import streamlit.components.v1 as components
from google import genai

st.set_page_config(page_title="LazyList", page_icon="😴")
st.title("😴 LazyList")
st.write("The to-do list that judges you. Out loud.")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

if "tasks" not in st.session_state:
    st.session_state.tasks = []
if "speak" not in st.session_state:
    st.session_state.speak = ""

def speak(text):
    safe = text.replace('"', '').replace("\n", " ")
    components.html(f"""
    <script>
    const u = new SpeechSynthesisUtterance("{safe}");
    u.rate = 0.95; u.pitch = 0.8;
    window.parent.speechSynthesis.cancel();
    window.parent.speechSynthesis.speak(u);
    </script>
    """, height=0)

task = st.text_input("What are you avoiding?")
if st.button("Add Task") and task:
    st.session_state.tasks.append({"name": task, "shame": 0, "roast": ""})
    st.rerun()

for i, t in enumerate(st.session_state.tasks):
    st.divider()
    st.subheader(t["name"])
    st.write(f"Shame Meter: {t['shame']}/5")
    st.progress(t["shame"] / 5)
    if t["roast"]:
        st.warning(t["roast"])
    col1, col2 = st.columns(2)
    if col1.button("✅ I did it", key=f"done{i}"):
        st.session_state.tasks.pop(i)
        st.rerun()
    if col2.button("😭 Not yet", key=f"lazy{i}"):
        t["shame"] = min(5, t["shame"] + 1)
        prompt = f"Roast me in 1 funny passive-aggressive sentence for not doing: {t['name']}. Shame {t['shame']}/5, get meaner as it rises. No swearing, no emojis."
        try:
            r = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
            t["roast"] = r.text.strip()
        except Exception as e:
            t["roast"] = "Wow. Still not done?"
        st.session_state.speak = t["roast"]
        st.rerun()

if st.session_state.speak:
    speak(st.session_state.speak)
    st.session_state.speak = ""
    
