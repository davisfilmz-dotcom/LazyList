import streamlit as st
from google import genai

st.set_page_config(page_title="LazyList", page_icon="😴")
st.title("😴 LazyList")
st.write("The to-do list that judges you.")

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

if "tasks" not in st.session_state:
    st.session_state.tasks = []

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
        prompt = f"Roast me in 1 funny passive-aggressive sentence for not doing this task: {t['name']}. Shame level {t['shame']}/5, get meaner as it rises. No swearing."
        try:
            r = client.models.generate_content(model="gemini-3.5-flash-lite", contents=prompt)
            t["roast"] = r.text
        except Exception as e:
            t["roast"] = f"Wow. Still not done? ({e})"
        st.rerun()
