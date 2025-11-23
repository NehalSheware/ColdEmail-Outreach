# Google Cloud Credentials Setup Guide

To use the Cold Outreach Engine, you need to set up a Google Cloud Project and obtain a `credentials.json` file.

## Steps

1.  **Go to the Google Cloud Console**:
    - Visit [https://console.cloud.google.com/](https://console.cloud.google.com/).

2.  **Create a New Project**:
    - Click on the project dropdown at the top left.
    - Click **"New Project"**.
    - Name it "Cold Outreach Engine" and click **"Create"**.

3.  **Enable APIs**:
    - In the left sidebar, go to **"APIs & Services" > "Library"**.
    - Search for **"Gmail API"** and click **"Enable"**.
    - Go back to the Library, search for **"Google Drive API"**, and click **"Enable"**.

4.  **Configure OAuth Consent Screen**:
    - Go to **"APIs & Services" > "OAuth consent screen"**.
    - Select **"External"** and click **"Create"**.
    - Fill in the **App Name** (e.g., "Cold Outreach") and **User Support Email**.
    - Skip "Scopes" for now (or add them if you want, but the app handles it).
    - Add your email to **"Test Users"** (Important! otherwise you can't log in).
    - Click **"Save and Continue"** until finished.

5.  **Create Credentials**:
    - Go to **"APIs & Services" > "Credentials"**.
    - Click **"Create Credentials"** > **"OAuth client ID"**.
    - Application type: **"Desktop app"**.
    - Name: "Desktop Client".
    - Click **"Create"**.

6.  **Download JSON**:
    - You will see a pop-up with your Client ID and Secret.
    - Click the **"Download JSON"** button (it looks like a down arrow).
    - **Rename** the downloaded file to `credentials.json`.
    - **Move** this file into the `cold_outreach_engine` folder (where `app.py` is).

## Done!
You are now ready to authenticate with the app.
