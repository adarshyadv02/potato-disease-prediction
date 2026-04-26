import streamlit as st
import requests
from PIL import Image
import io
import time

API_URL = "http://127.0.0.1:8000/predict"

st.set_page_config(
    page_title="Potato Leaf Disease Classifier",
    page_icon="🥔",
    layout="wide",
)

st.title("🥔 Potato Leaf Disease Classifier")
st.markdown("Upload a potato leaf image to detect **Early Blight**, **Late Blight**, or **Healthy** status.")
st.divider()

# Sidebar — info panel
with st.sidebar:
    st.header("About")
    st.info(
        "This tool uses a deep learning model to classify potato leaf diseases from images.\n\n"
        "**Classes:**\n"
        "- 🟢 Healthy\n"
        "- 🔴 Early Blight\n"
        "- 🔴 Late Blight"
    )
    st.header("API Status")
    if st.button("Check API"):
        try:
            r = requests.get("http://127.0.0.1:8000/ping", timeout=3)
            if r.status_code == 200:
                st.success("API is online ✅")
            else:
                st.error("API returned an error")
        except Exception:
            st.error("API is offline ❌")

    st.header("History")
    if "history" not in st.session_state:
        st.session_state.history = []
    if st.session_state.history:
        for item in reversed(st.session_state.history[-5:]):
            icon = "🟢" if item["class"] == "HEALTHY" else "🔴"
            st.write(f"{icon} **{item['class']}** — {item['confidence']:.1f}%")
    else:
        st.caption("No predictions yet.")

# Main layout
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("Upload Image")
    uploaded_file = st.file_uploader("Choose a leaf image", type=["jpg", "jpeg", "png"], label_visibility="collapsed")

    if uploaded_file:
        image = Image.open(uploaded_file)
        st.image(image, caption=uploaded_file.name, use_column_width=True)
        st.caption(f"Size: {image.size[0]}×{image.size[1]} px  |  Format: {image.format or uploaded_file.type}")

with col2:
    st.subheader("Prediction Result")

    if uploaded_file:
        predict_btn = st.button("🔍 Analyze Leaf", use_container_width=True, type="primary")

        if predict_btn:
            with st.spinner("Running inference..."):
                time.sleep(0.3)  # slight delay so spinner is visible
                try:
                    uploaded_file.seek(0)
                    response = requests.post(
                        API_URL,
                        files={"file": (uploaded_file.name, uploaded_file.read(), uploaded_file.type)},
                        timeout=15,
                    )
                    if response.status_code == 200:
                        result = response.json()
                        predicted_class = result["class"]
                        confidence = result["confidence"] * 100

                        st.session_state.last_result = {"class": predicted_class, "confidence": confidence}
                        st.session_state.history.append({"class": predicted_class, "confidence": confidence})
                    else:
                        st.error(f"API error {response.status_code}: {response.text}")
                        st.session_state.last_result = None
                except requests.exceptions.ConnectionError:
                    st.error("Cannot reach API. Make sure the server is running on port 8000.")
                    st.session_state.last_result = None

        if "last_result" in st.session_state and st.session_state.last_result:
            r = st.session_state.last_result
            predicted_class = r["class"]
            confidence = r["confidence"]

            if predicted_class == "HEALTHY":
                st.success(f"### ✅ {predicted_class}")
            else:
                st.error(f"### ⚠️ {predicted_class}")

            st.metric("Confidence", f"{confidence:.2f}%")
            st.progress(int(confidence))

            # Advice
            st.divider()
            advice = {
                "HEALTHY": "✅ The leaf appears healthy. No action needed.",
                "EARLY BLIGHT": "⚠️ Early Blight detected. Consider applying fungicide and removing affected leaves.",
                "LATE BLIGHT": "🚨 Late Blight detected. Act quickly — this spreads fast. Remove infected plants and apply treatment.",
            }
            st.info(advice.get(predicted_class, ""))
    else:
        st.markdown(
            "<div style='text-align:center; padding: 60px 0; color: grey;'>Upload an image to get started.</div>",
            unsafe_allow_html=True,
        )
