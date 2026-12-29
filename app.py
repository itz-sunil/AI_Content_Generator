import streamlit as st
import sqlite3
from google import genai

# Page configuration
st.set_page_config(
    page_title="AI Content Generator",
    page_icon="✨",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.stApp {
    background-color: #f5f7fb;
}

.main-title {
    text-align: center;
    color: #263c70;
    font-size: 38px;
    font-weight: bold;
}

.subtitle {
    text-align: center;
    color: #666;
    font-size: 17px;
    margin-bottom: 30px;
}

.stButton button {
    background-color: #405de6;
    color: white;
    border-radius: 8px;
    border: none;
    padding: 10px 20px;
}

</style>
""", unsafe_allow_html=True)

# Database connection
conn = sqlite3.connect("content_history.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS content (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT,
    prompt TEXT,
    generated_content TEXT
)
""")
conn.commit()

# API configuration
api_key = st.secrets.get("GEMINI_API_KEY", "")

if not api_key:
    st.error("Gemini API key is missing. Please configure it in Streamlit Secrets.")
    st.stop()

client = genai.Client(api_key=api_key)

# Header
st.markdown(
    '<div class="main-title">AI Content Generator</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Create quality content instantly with Artificial Intelligence</div>',
    unsafe_allow_html=True
)

# Sidebar
st.sidebar.title("AI Content Generator")
st.sidebar.write("Generate and manage your AI content.")

page = st.sidebar.radio(
    "Navigation",
    ["Generate Content", "Saved Content"]
)

# Generate Content page
if page == "Generate Content":

    st.subheader("Create Your Content")

    category = st.selectbox(
        "Choose Content Type",
        ["Social Media Post", "Email", "Blog Ideas", "Product Description"]
    )

    prompt = st.text_area(
        "Enter Your Topic or Instructions",
        placeholder="Example: Write a social media post about learning Python."
    )

    if st.button("Generate Content"):

        if prompt.strip():

            with st.spinner("Generating your content..."):

                try:
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=f"""
                        Create a {category}.
                        Follow these instructions:
                        {prompt}
                        """
                    )

                    generated_content = response.text

                    st.session_state.generated_content = generated_content
                    st.session_state.category = category
                    st.session_state.prompt = prompt

                except Exception as e:
                    st.error(f"Generation failed: {e}")

        else:
            st.warning("Please enter a topic or instructions.")

    if "generated_content" in st.session_state:

        st.subheader("Generated Content")

        st.write(st.session_state.generated_content)

        if st.button("Save Content"):

            cursor.execute(
                """INSERT INTO content
                (category, prompt, generated_content)
                VALUES (?, ?, ?)""",
                (
                    st.session_state.category,
                    st.session_state.prompt,
                    st.session_state.generated_content
                )
            )

            conn.commit()

            st.success("Content saved successfully!")

# Saved Content page
elif page == "Saved Content":

    st.subheader("Your Saved Content")

    cursor.execute(
        "SELECT * FROM content ORDER BY id DESC"
    )

    records = cursor.fetchall()

    if records:

        for record in records:

            with st.expander(f"{record[1]} - Content #{record[0]}"):

                st.write("**Prompt:**")
                st.write(record[2])

                st.write("**Generated Content:**")
                st.write(record[3])

                if st.button("Delete", key=f"delete_{record[0]}"):

                    cursor.execute(
                        "DELETE FROM content WHERE id = ?",
                        (record[0],)
                    )

                    conn.commit()

                    st.success("Content deleted!")
                    st.rerun()

    else:
        st.info("No saved content available yet.")

conn.close()
