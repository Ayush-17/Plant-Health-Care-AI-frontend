import streamlit as st
import requests
import time
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- CONFIGURATION ---
# The FastAPI backend URL
API_URL = os.getenv("API_URL")

if 'selected_language' not in st.session_state:
    st.session_state.selected_language = "English"

# --- HELPER: FORMATTER FUNCTION ---
def format_info(data):
    """
    Takes raw data (string, list, or dict) from the AI and converts it 
    into a clean string with newlines for display.
    """
    if isinstance(data, str):
        return data
        
    if isinstance(data, list):
        return "\n".join(str(item) for item in data)
    
    if isinstance(data, dict):
        clean_list = []
        for key, value in data.items():
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        parts = [str(v) for v in item.values()]
                        clean_list.append(" - ".join(parts))
                    else:
                        clean_list.append(str(item))
            else:
                clean_list.append(str(value))
        return "\n".join(clean_list)
        
    return str(data)

# --- AI API FUNCTION (via FastAPI Backend) ---
def get_disease_cure(disease_name, language):
    st.sidebar.info(f"Consulting AI Expert for {disease_name}...")
    try:
        response = requests.post(
            f"{API_URL}/ai/consult",
            json={"disease_name": disease_name, "language": language}
        )
        if response.status_code == 200:
            return response.json()
        else:
            st.sidebar.error(f"API Error: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.RequestException as e:
        st.sidebar.error(f"Connection Error: {e}")
        return None

# --- STREAMLIT UI ---
st.sidebar.title("Dashboard")
app_mode = st.sidebar.selectbox("Select Page", ["Home", "About", "Disease Recognition"])

# --- HOME PAGE ---
if(app_mode == "Home"):
    st.header("PLANT DISEASE RECOGNITION SYSTEM")
    # st.image("home_page.jpeg",use_column_width=True) 
    st.markdown("""
    Welcome to the Plant Disease Recognition System! 🌿🔍
    
    Our mission is to help in identifying plant diseases efficiently. Upload an image of a plant, and our system will analyze it to detect any signs of diseases. Together, let's protect our crops and ensure a healthier harvest!

    ### How It Works
    1. **Upload Image:** Go to the **Disease Recognition** page and upload an image of a plant with suspected diseases.
    2. **Analysis:** Our system will process the image using advanced algorithms to identify potential diseases.
    3. **Results:** View the results and recommendations for further action.

    ### Why Choose Us?
    - **Accuracy:** Our system utilizes state-of-the-art machine learning techniques for accurate disease detection.
    - **User-Friendly:** Simple and intuitive interface for seamless user experience.
    - **Fast and Efficient:** Receive results in seconds, allowing for quick decision-making.

    ### Get Started
    Click on the **Disease Recognition** page in the sidebar to upload an image and experience the power of our Plant Disease Recognition System!

    ### About Us
    Learn more about the project, our team, and our goals on the **About** page.
    """)

# --- ABOUT PAGE ---
elif(app_mode == "About"):
    st.header("About")
    st.markdown("""
    #### About Dataset
    This dataset is recreated using offline augmentation from the original dataset. The original dataset can be found on this github repo. This dataset consists of about 87K rgb images of healthy and diseased crop leaves which is categorized into 38 different classes. The total dataset is divided into 80/20 ratio of training and validation set preserving the directory structure. A new directory containing 33 test images is created later for prediction purpose.
    #### Content
    1. Train (70295 images)
    2. Valid (17572 image)
    3. Test (33 images)
    """)

# --- DISEASE RECOGNITION PAGE ---
elif(app_mode == "Disease Recognition"):
    st.header("Disease Recognition")
    test_image = st.file_uploader("Choose an Image:", type=['jpg', 'jpeg', 'png'])

    if test_image:
        if st.button("Show Image"):
            st.image(test_image, width=4, use_column_width=True)

    if st.button("Predict"):
        if test_image:
            with st.spinner("Please Wait.."):
                try:
                    # Call FastAPI Backend for Prediction
                    files = {"file": (test_image.name, test_image.getvalue(), test_image.type)}
                    response = requests.post(f"{API_URL}/predict/", files=files)
                    
                    if response.status_code == 200:
                        predicted_disease = response.json().get("predicted_disease")
                        st.success(f"Model predicts: {predicted_disease}")
                        st.session_state.predicted_disease = predicted_disease
                        st.session_state.show_cure_button = True
                    else:
                        st.error(f"Prediction API Error: {response.status_code} - {response.text}")
                except Exception as e:
                    st.error(f"Prediction Error: {e}")
        else:
            st.warning("Please upload an image first.")

    # --- CURE & MEDICINE SECTION ---
    if hasattr(st.session_state, 'show_cure_button') and st.session_state.show_cure_button:
        st.divider()
        st.subheader("AI Treatment Consultant")
        
        st.session_state.selected_language = st.selectbox(
            "Select Language:",
            ["English", "Spanish", "French", "German", "Hindi", "Chinese"],
            index=0
        )
        
        if st.button("Get Cure & Medicine Info"):
            with st.spinner("Consulting AI Expert..."):
                raw_info = get_disease_cure(st.session_state.predicted_disease, st.session_state.selected_language)
            
            if raw_info:
                st.markdown(f"### Diagnosis for: {st.session_state.predicted_disease.replace('___', ' ')}")
                
                st.markdown("""
                <style>
                .stInfo { white-space: pre-line; }
                </style>
                """, unsafe_allow_html=True)
                
                c1, c2, c3 = st.columns(3)
                with c1:
                    st.error("💊 Cure & Treatment")
                    st.info(format_info(raw_info.get('cure', 'No info')))
                with c2:
                    st.warning("🛡️ Prevention")
                    st.info(format_info(raw_info.get('prevention', 'No info')))
                with c3:
                    st.success("🏥 Medicine (Dosage)")
                    st.info(format_info(raw_info.get('medicine', 'No info')))
            else:
                st.error("Could not retrieve AI consultation data.")