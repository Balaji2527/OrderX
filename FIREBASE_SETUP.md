# 🔥 Firebase Setup Guide for OrderX

Follow these steps to enable **Real Google Authentication** and **Live Database** features.

---

## Step 1: Create a Firebase Project
1. Go to [Firebase Console](https://console.firebase.google.com/).
2. Click **"Add project"**.
3. Name it **"OrderX"** (or anything you like).
4. Disable "Google Analytics" (optional, easier to skip).
5. Click **"Create project"**.

---

## Step 2: Enable Google Authentication
1. In the left sidebar, click **Build** > **Authentication**.
2. Click **"Get started"**.
3. Select **"Google"** from the Sign-in method list.
4. Click **"Enable"** (toggle switch).
5. Set the **Project support email** to your email.
6. Click **"Save"**.

---

## Step 3: Enable Firestore Database (CRITICAL!)
**You must do this to fix the "PermissionDenied" error.**
1. In the left sidebar, click **Build** > **Firestore Database**.
2. Click **"Create Database"**.
3. Choose a location (e.g., `nam5` or `asia-south1`) and click **Next**.
4. Select **"Start in production mode"** (or Test mode).
5. Click **"Create"**.

---

## Step 4: Get Frontend Keys (for `login.html`)
1. Click the **Gear Icon ⚙️** (Project Settings) at the top of the sidebar.
2. Scroll down to the **"Your apps"** section.
3. Click the **Web icon `</>`**.
4. Register app nickname: `OrderX Web`.
5. Copy the `firebaseConfig` object and paste it into `templates/auth/login.html`.

---

## Step 5: Get Backend Key (for `app.py`)
1. Go back to **Project Settings** (Gear Icon ⚙️), then **Service accounts** tab.
2. Click **"Generate new private key"**.
3. Download and rename to `serviceAccountKey.json`.
4. Place it in: `c:\Users\balaj\OneDrive\Desktop\PROJECT\Project_Clg2\`

---

## Step 6: Test It!
1. Stop your server (Ctrl+C).
2. Run `python app.py`.
3. You should see: `✅ Firebase initialized with service account`.
