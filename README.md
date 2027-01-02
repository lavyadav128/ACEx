# PrepPulse — Clean AI Interview Prep & Study Platform (MongoDB Edition)

An original, full-stack platform built for **legitimate** mock interviews, resume coaching, coding study hints, and Windows desktop self-study — backed by **MongoDB + Mongoose**.

> **Security & Integrity Defaults:** No screen-capture hiding, no Ghost Mode stealth overlays, no key-swallowing hooks, no auto-typing / keystroke-evasion simulation, no proctoring bypasses, and no Windows Defender disabling.

## Project Structure

```text
preppulse/
├── .env.example                 # MongoDB, auth, encryption & provider key placeholders
├── mongodb/
│   └── seed.mjs                 # Seeds plans, sample coupon (WELCOME10), and changelog
├── web/                         # Next.js 15 App Router + TypeScript + Tailwind + Mongoose
├── installer/                   # Dark-slate C# .NET 8 WinForms Setup Wizard Popup (HTTPS + SHA-256)
└── desktop/                     # Dark-obsidian/orange visible Python desktop study popup
```

## 1. Configure MongoDB & Secrets (`web\.env.local`)

Add your MongoDB connection string and generate two 32-byte secrets:

```powershell
cd C:\Users\yadav\OneDrive\Desktop\preppulse\web
node -e "console.log(require('crypto').randomBytes(32).toString('base64'))"
```

Fill in `web\.env.local`:
- `MONGODB_URI=` (your MongoDB Atlas `mongodb+srv://...` or local `mongodb://127.0.0.1:27017/preppulse`)
- `MONGODB_DB_NAME=preppulse`
- `AUTH_SESSION_SECRET=` (32-byte base64)
- `ENCRYPTION_KEY_BASE64=` (32-byte base64)

## 2. Seed MongoDB & Run the Web App

```powershell
cd C:\Users\yadav\OneDrive\Desktop\preppulse\web
npm install
npm run seed
npm run dev
```

Open **http://localhost:3000** (works in preview mode even before filling in `MONGODB_URI`). Check live DB status anytime at **http://localhost:3000/api/health**.

## 3. Run the Desktop Study Companion Popup

```powershell
cd C:\Users\yadav\OneDrive\Desktop\preppulse\desktop
pip install -r requirements.txt
python main.py
```

## 4. Run / Build the C# Setup Wizard Popup

```powershell
cd C:\Users\yadav\OneDrive\Desktop\preppulse\installer
& "C:\Program Files\dotnet\dotnet.exe" run
```
*(Or reopen PowerShell and run `dotnet run` / `dotnet publish -c Release -r win-x64 --self-contained false`.)*


## 5. Update downloadable desktop packages

After editing the desktop application, run this from the project root:

```powershell
python update-all-downloads.py
```

This rebuilds `web/public/downloads/preppulse-desktop.zip` from all shared `.py` modules in `desktop/` plus the requirements file, verifies the packaged contents, and updates the companion
SHA-256 value and publication timestamp in `web/public/downloads/release.json`.
It also rebuilds the separate interview download using its existing source files;
`desktop/interview_app.py` is not modified by the modularization.
