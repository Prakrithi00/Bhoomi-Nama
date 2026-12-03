import streamlit as st
import pandas as pd
from datetime import date
from PIL import Image
from io import BytesIO
import base64
from streamlit_folium import st_folium
import folium

# Page configuration
st.set_page_config(page_title="Bhoominaama", layout="centered")

# Gradient background style
st.markdown("""
    <style>
    body {
        background: linear-gradient(to bottom right, #a8e6cf, #dcedc1);
    }
    .stApp {
        background: linear-gradient(to bottom right, #a8e6cf, #dcedc1);
    }
    </style>
""", unsafe_allow_html=True)

# Initialize login state
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

def login():
    st.title("👤 Login to Bhoominaama")

    with st.form("login_form"):
        dname = st.text_input("Display Name")
        email = st.text_input("Email")
        language = st.selectbox("Language Spoken", ["English", "Hindi", "Telugu", "Tamil", "Kannada", "Other"])
        state = st.text_input("State (e.g., Maharashtra, Kerala)")
        login_button = st.form_submit_button("Login")

        if login_button:
            if not dname.strip() or not email.strip() or not state.strip():
                st.error("All fields must be filled out.")
            else:
                st.session_state.logged_in = True
                st.session_state.user_info = {
                    "Display Name": dname.strip(),
                    "Email": email.strip(),
                    "Language": language.strip(),
                    "State": state.strip()
                }

# Login page
if not st.session_state.logged_in:
    login()

# Main app
else:
    user = st.session_state.user_info
    st.title(f"🌱 Bhoominaama - Welcome, {user['Display Name']}")

    if "data" not in st.session_state:
        st.session_state.data = []

    st.subheader("📍 Select Plant Location on Map")
    m = folium.Map(location=[20.5937, 78.9629], zoom_start=4)
    marker = folium.LatLngPopup()
    m.add_child(marker)
    map_data = st_folium(m, height=350, width=700)

    st.subheader("📝 Enter Plant Information")
    with st.form("plant_form"):
        plant_name = st.text_input("Plant Name")
        date_planted = st.date_input("Date Planted", date.today())
        health_status = st.selectbox("Health Status", ["Good", "Average", "Poor"])
        notes = st.text_area("Notes")
        image_file = st.file_uploader("Upload Plant Image", type=["jpg", "jpeg", "png"])
        audio_file = st.file_uploader("Upload Audio", type=["mp3", "wav", "ogg"])
        video_file = st.file_uploader("Upload Video", type=["mp4", "mov", "avi"])

        submitted = st.form_submit_button("Save Entry")

        if submitted:
            lat, lon = None, None
            if map_data and map_data.get("last_clicked"):
                lat = map_data["last_clicked"]["lat"]
                lon = map_data["last_clicked"]["lng"]

            if not lat or not lon:
                st.error("Please select a location on the map.")
            elif not plant_name:
                st.error("Plant name is required.")
            else:
                img_data = ""
                if image_file:
                    image = Image.open(image_file)
                    buffered = BytesIO()
                    image.save(buffered, format="PNG")
                    img_data = base64.b64encode(buffered.getvalue()).decode()

                audio_data = ""
                audio_type = ""
                if audio_file:
                    audio_bytes = audio_file.read()
                    audio_data = base64.b64encode(audio_bytes).decode()
                    audio_type = audio_file.type

                video_data = ""
                video_type = ""
                if video_file:
                    video_bytes = video_file.read()
                    video_data = base64.b64encode(video_bytes).decode()
                    video_type = video_file.type

                entry = {
                    "Plant Name": plant_name,
                    "Date Planted": str(date_planted),
                    "Health Status": health_status,
                    "Notes": notes,
                    "Latitude": lat,
                    "Longitude": lon,
                    "Image": img_data,
                    "Audio": audio_data,
                    "Audio Type": audio_type,
                    "Video": video_data,
                    "Video Type": video_type,
                    "User": user["Display Name"],
                    "Email": user["Email"],
                    "Language": user["Language"],
                    "State": user["State"]
                }

                st.session_state.data.append(entry)
                st.success("✅ Entry saved!")

    # Display entries
    if st.session_state.data:
        st.subheader("📋 Saved Entries")
        for i, entry in enumerate(st.session_state.data):
            st.markdown(f"### 🌿 {entry['Plant Name']} (Entry {i+1})")
            st.markdown(f"- **Planted on:** {entry['Date Planted']}")
            st.markdown(f"- **Health:** {entry['Health Status']}")
            st.markdown(f"- **Location:** {entry['Latitude']}, {entry['Longitude']}")
            st.markdown(f"- **Notes:** {entry['Notes']}")
            st.markdown(f"- **User:** {entry['User']} ({entry['Email']})")
            st.markdown(f"- **Language:** {entry['Language']} | **State:** {entry['State']}")

            if entry["Image"]:
                image_data = base64.b64decode(entry["Image"])
                st.image(Image.open(BytesIO(image_data)), width=250)

            if entry["Audio"]:
                audio_bytes = base64.b64decode(entry["Audio"])
                st.audio(audio_bytes, format=entry["Audio Type"])

            if entry["Video"]:
                video_bytes = base64.b64decode(entry["Video"])
                st.video(video_bytes)

            st.markdown("---")

        df_export = pd.DataFrame([{
            "Plant Name": e["Plant Name"],
            "Date Planted": e["Date Planted"],
            "Health Status": e["Health Status"],
            "Notes": e["Notes"],
            "Latitude": e["Latitude"],
            "Longitude": e["Longitude"],
            "User": e["User"],
            "Email": e["Email"],
            "Language": e["Language"],
            "State": e["State"]
        } for e in st.session_state.data])

        csv = df_export.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Download CSV", csv, "bhoominaama_data.csv", "text/csv")

    else:
        st.info("No entries saved yet. Use the form to add plant data.")