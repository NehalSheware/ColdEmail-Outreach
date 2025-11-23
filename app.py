import streamlit as st
import re
import io
import json
import base64
import requests
import pandas as pd
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from openai import OpenAI
import PyPDF2
from auth import authenticate_google

# Page Config
st.set_page_config(page_title="Cold Outreach Engine", layout="wide")

st.title("❄️ Cold Outreach Engine (Bulk Edition)")
st.markdown("Generate hyper-personalized job application emails at scale.")

# --- Session State ---
if 'creds' not in st.session_state:
    st.session_state.creds = None
if 'auth_msg' not in st.session_state:
    st.session_state.auth_msg = ""
if 'generated_emails' not in st.session_state:
    st.session_state.generated_emails = []

# --- Helper Functions ---

def extract_file_id(url):
    """Extracts Google Drive File ID from URL."""
    patterns = [
        r'/file/d/([a-zA-Z0-9_-]+)',
        r'id=([a-zA-Z0-9_-]+)',
        r'/open\?id=([a-zA-Z0-9_-]+)'
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None

def fetch_pdf_text(service, file_id):
    """Downloads PDF from Drive and extracts text."""
    try:
        request = service.files().get_media(fileId=file_id)
        file_io = io.BytesIO()
        downloader = MediaIoBaseDownload(file_io, request)
        done = False
        while done is False:
            status, done = downloader.next_chunk()
        
        file_io.seek(0)
        reader = PyPDF2.PdfReader(file_io)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        return f"Error fetching PDF: {str(e)}"

def generate_email(llm_provider, api_key, resume_text, jd, manager_name, company, custom_instructions):
    """Generates email content using LLM."""
    
    system_prompt = f"""You are an expert career strategist writing a cold email for Nehal.
    
**Goal:** Get a 15-min intro call.
**Context:** Nehal has already applied for the role but is sending this email to stand out and get an interview.

**Inputs:**
- Hiring Manager: {manager_name}
- Company: {company}
- Job Description: {jd}
- Candidate Resume: {resume_text}

**USER CUSTOM INSTRUCTIONS (CRITICAL - FOLLOW THESE):**
{custom_instructions}

**Style Guidelines (unless overridden by custom instructions):**
1. **Tone:** Professional, confident, peer-to-peer.
2. **Structure:** 
   - Hook (mention specific company/role).
   - "I didn't want to just click Apply" context.
   - Brief summary of experience.
   - 3-4 Bullet points: ONE LINER ONLY (8-10 words max). Pick ONLY perfect matches between Resume and JD.
   - Closing: "Btw, I am Nehal...", Call to action.
3. **Length:** Short, crisp, concise.

**Output Format:** 
Return ONLY a valid JSON object with keys: {{'subject': '...', 'body': '...'}}. 
Subject should be punchy and relevant."""

    try:
        if llm_provider == "Gemini":
            # Use REST API directly with v1beta and available model
            model_name = "gemini-2.0-flash"
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            
            headers = {'Content-Type': 'application/json'}
            data = {"contents": [{"parts": [{"text": system_prompt}]}]}
            
            response = requests.post(url, headers=headers, json=data)
            
            if response.status_code != 200:
                return {"error": f"API Error: {response.status_code} - {response.text}"}
            
            result = response.json()
            
            if 'candidates' in result and len(result['candidates']) > 0:
                text = result['candidates'][0]['content']['parts'][0]['text']
                
                # Clean up markdown code blocks if present
                if text.startswith("```json"): text = text[7:]
                if text.startswith("```"): text = text[3:]
                if text.endswith("```"): text = text[:-3]
                text = text.strip()
                
                try:
                    return json.loads(text)
                except json.JSONDecodeError:
                    return {"subject": "Personalized Outreach", "body": text}
            else:
                return {"error": "No response from Gemini API"}
        
        elif llm_provider == "OpenAI":
            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": system_prompt}
                ],
                response_format={ "type": "json_object" }
            )
            return json.loads(response.choices[0].message.content)
            
    except Exception as e:
        return {"error": str(e)}

def create_draft(service, user_email, target_email, subject, body):
    """Creates a draft email in Gmail."""
    try:
        message = f"To: {target_email}\r\nSubject: {subject}\r\n\r\n{body}"
        encoded_message = base64.urlsafe_b64encode(message.encode("utf-8")).decode("utf-8")
        create_message = {'message': {'raw': encoded_message}}
        draft = service.users().drafts().create(userId="me", body=create_message).execute()
        return draft
    except Exception as e:
        return f"Error creating draft: {str(e)}"

# --- UI Layout ---

with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Authentication
    if st.button("Authenticate with Google"):
        creds, msg = authenticate_google()
        st.session_state.creds = creds
        st.session_state.auth_msg = msg
    
    if st.session_state.auth_msg:
        if "successful" in st.session_state.auth_msg:
            st.success("Authenticated!")
        else:
            st.error(st.session_state.auth_msg)

    st.divider()

    # API Keys
    llm_choice = st.radio("Select AI Model", ["Gemini", "OpenAI"])
    api_key = st.text_input(f"{llm_choice} API Key", type="password")
    
    st.divider()

    # Resume Link
    drive_link = st.text_input("Google Drive Link (Resume PDF)")
    file_id = None
    if drive_link:
        file_id = extract_file_id(drive_link)
        if file_id:
            st.success("Resume Linked ✅")
        else:
            st.warning("Invalid Drive Link")
            
    st.divider()
    
    # Custom Instructions
    st.header("🎨 Custom Instructions")
    custom_instructions = st.text_area(
        "Add specific instructions for the AI (Style, Content, etc.)",
        height=150,
        placeholder="Example:\n- Make it very casual.\n- Mention I love their recent blog post.\n- Don't use buzzwords."
    )

# --- Main Content ---

st.subheader("1. 📋 Lead List")
st.info("Add your leads below. You can copy-paste from Excel/Sheets!")

# Data Editor for Bulk Input
default_data = pd.DataFrame(
    [{"Hiring Manager": "", "Company": "", "Target Email": "", "Job Description": ""}]
)
edited_df = st.data_editor(default_data, num_rows="dynamic", use_container_width=True)

# Generate Button
if st.button("Generate Emails for All Rows", type="primary"):
    if not st.session_state.creds:
        st.error("Please authenticate with Google first.")
    elif not api_key:
        st.error("Please enter an API Key.")
    elif not file_id:
        st.error("Please provide a valid Google Drive link.")
    else:
        # Fetch Resume Once
        with st.spinner("Fetching Resume..."):
            drive_service = build('drive', 'v3', credentials=st.session_state.creds)
            resume_text = fetch_pdf_text(drive_service, file_id)
        
        if "Error" in resume_text:
            st.error(resume_text)
        else:
            st.session_state.generated_emails = [] # Clear previous results
            
            progress_bar = st.progress(0)
            total_rows = len(edited_df)
            
            for index, row in edited_df.iterrows():
                # Skip empty rows
                if not row["Hiring Manager"] or not row["Company"]:
                    continue
                    
                with st.spinner(f"Generating email for {row['Hiring Manager']} at {row['Company']}..."):
                    result = generate_email(
                        llm_choice, 
                        api_key, 
                        resume_text, 
                        row["Job Description"], 
                        row["Hiring Manager"], 
                        row["Company"],
                        custom_instructions
                    )
                    
                    st.session_state.generated_emails.append({
                        "manager": row["Hiring Manager"],
                        "company": row["Company"],
                        "email": row["Target Email"],
                        "subject": result.get('subject', 'Error'),
                        "body": result.get('body', str(result.get('error', 'Unknown Error')))
                    })
                
                progress_bar.progress((index + 1) / total_rows)
            
            st.success("Generation Complete! Review drafts below.")

# --- Results Section ---

if st.session_state.generated_emails:
    st.divider()
    st.subheader("2. ✉️ Review & Send Drafts")
    
    # Bulk Send Button
    if st.button("🚀 Create ALL Drafts in Gmail"):
        gmail_service = build('gmail', 'v1', credentials=st.session_state.creds)
        count = 0
        for email_data in st.session_state.generated_emails:
            if email_data['email']: # Only if target email exists
                create_draft(gmail_service, "me", email_data['email'], email_data['subject'], email_data['body'])
                count += 1
        st.balloons()
        st.success(f"Successfully created {count} drafts in your Gmail!")

    # Individual Review
    for i, email_data in enumerate(st.session_state.generated_emails):
        with st.expander(f"Draft {i+1}: {email_data['manager']} @ {email_data['company']}"):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.text_input("Subject", value=email_data['subject'], key=f"subj_{i}")
                st.text_area("Body", value=email_data['body'], height=200, key=f"body_{i}")
            with col2:
                st.write(f"**Target:** {email_data['email']}")
                if st.button(f"Create Draft #{i+1}", key=f"btn_{i}"):
                    gmail_service = build('gmail', 'v1', credentials=st.session_state.creds)
                    res = create_draft(gmail_service, "me", email_data['email'], email_data['subject'], email_data['body'])
                    if 'id' in res:
                        st.success("Draft Created!")
                    else:
                        st.error("Failed")
