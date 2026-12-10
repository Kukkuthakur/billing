import streamlit as st
from supabase import create_client, Client
import os
from dotenv import load_dotenv
import hashlib

# Load environment variables (for local testing)
load_dotenv()

# Streamlit App Config
st.set_page_config(page_title="Clinic Billing System", layout="wide")

# --- DATABASE CONNECTION ---
# For local testing, put these in a .env file. 
# For Streamlit Cloud, put these in the App Secrets.
SUPABASE_URL = os.getenv("SUPABASE_URL") or st.secrets["SUPABASE_URL"]
SUPABASE_KEY = os.getenv("SUPABASE_KEY") or st.secrets["SUPABASE_KEY"]

@st.cache_resource
def init_connection():
    return create_client(SUPABASE_URL, SUPABASE_KEY)

supabase = init_connection()

# --- HELPER FUNCTIONS ---
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# --- LOGIN UI ---
def login_screen():
    st.title("🔐 Clinic Billing & Referral System")
    st.subheader("Please Log In")
    
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")
        
        if submit:
            # Hash the entered password to match the database
            hashed_pw = hash_password(password)
            
            # Query Supabase
            response = supabase.table('users').select('*').eq('username', username).eq('password_hash', hashed_pw).execute()
            
            if response.data:
                st.session_state['logged_in'] = True
                st.session_state['user'] = response.data[0]
                st.rerun()
            else:
                st.error("Invalid username or password")

# --- MAIN APP LOGIC ---
def main_app():
    user = st.session_state['user']
    st.sidebar.title(f"Welcome, {user['username']}")
    st.sidebar.write(f"Role: {user['role']}")
    
    if st.sidebar.button("Logout"):
        st.session_state['logged_in'] = False
        st.session_state['user'] = None
        st.rerun()
        
    st.title("🏥 Dashboard")
    st.write("Welcome to the clinic system. Use the sidebar to navigate (we will build the navigation next).")

# --- ROUTING ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if st.session_state['logged_in']:
    main_app()
else:
    login_screen()
