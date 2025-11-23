# ❄️ Cold Outreach Engine

A powerful Streamlit application designed to automate and personalize cold outreach campaigns. It uses AI (Gemini or OpenAI) to analyze job descriptions and resumes, generating hyper-personalized emails to increase your chances of landing an interview.

## 🚀 Features

-   **Bulk Processing:** Upload a list of leads (Hiring Manager, Company, Email, JD) and generate emails for all of them at once.
-   **Hyper-Personalization:** AI analyzes the Job Description and your Resume to find perfect matches and create unique hooks.
-   **Custom Instructions:** Control the tone, style, and content of the emails with custom prompts.
-   **Gmail Integration:** Automatically creates drafts in your Gmail account for review.
-   **Resume Analysis:** Fetches and parses your resume directly from Google Drive.
-   **Multi-Model Support:** Choose between Google Gemini (Free tier available) or OpenAI (GPT-4o).

## 🛠️ Prerequisites

Before running the app, you need to set up a Google Cloud Project to enable Gmail and Drive access.

1.  **Google Cloud Console:**
    *   Go to [Google Cloud Console](https://console.cloud.google.com/).
    *   Create a new project (e.g., "Cold Outreach").
    *   Enable **Gmail API** and **Google Drive API**.
    *   Configure **OAuth Consent Screen** (User Type: External, Add your email as a Test User).
    *   Create **OAuth 2.0 Client ID** (Application Type: Desktop App).
    *   Download the JSON file, rename it to `credentials.json`, and place it in the project root folder.

2.  **API Keys:**
    *   **Gemini:** Get a free API key from [Google AI Studio](https://aistudio.google.com/).
    *   **OpenAI:** (Optional) Get an API key from [OpenAI Platform](https://platform.openai.com/).

## 📦 Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd cold_outreach_engine
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Add Credentials:**
    *   Ensure `credentials.json` is in the root folder.

## 🏃‍♂️ Usage

1.  **Run the application:**
    ```bash
    streamlit run app.py
    ```

2.  **Configure the App:**
    *   **Authenticate:** Click "Authenticate with Google" in the sidebar to grant access.
    *   **API Key:** Enter your Gemini or OpenAI API key.
    *   **Resume:** Paste the shareable link to your Resume PDF (hosted on Google Drive).
    *   **Instructions:** Add any specific instructions for the AI (e.g., "Keep it under 100 words").

3.  **Generate Emails:**
    *   Fill in the "Lead List" table with Hiring Manager Name, Company, Target Email, and Job Description.
    *   Click **"Generate Emails for All Rows"**.

4.  **Send:**
    *   Review the generated drafts.
    *   Click **"Create ALL Drafts in Gmail"** to send them to your Drafts folder.

## 🔒 Security Note

*   **`credentials.json`**: This file contains your OAuth client secrets. **NEVER** commit this file to GitHub. It is already added to `.gitignore`.
*   **API Keys**: The app asks for API keys in the UI. Do not hardcode them in the source code.

## 📄 License

[MIT License](LICENSE)
