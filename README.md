<div align="center">

# 🌿 Sidetrack V1 🌸

**A personal multisport training and rehab tracker, complementing Garmin Connect.**

![Python](https://img.shields.io/badge/Python-3.12%2B-7FAFC4)
![Streamlit](https://img.shields.io/badge/Streamlit-app-E58F95)
![SQLite](https://img.shields.io/badge/SQLite-local-B093C4)
![Status](https://img.shields.io/badge/status-in%20development-8DB580)

</div>

> [!NOTE]
> **Version 1, work in progress.** Many improvements and features are still missing. Feedback is welcome!

---

## 💡 Why

Garmin records what I do. Sidetrack adds what I planned and how my body feels:
cheerleading, running, swimming, strength, hiking, skiing and rehab in one place.

## ✨ Features

| | Page | What it does |
|---|---|---|
| 🏠 | **Dashboard** | Weekly sessions, time, distances and latest pain, week by week |
| 🗓️ | **Planning** | Plan sessions, with fields adapted to each sport |
| ✅ | **Review** | Planned vs done, matched with Garmin activities |
| 🏃‍♀️ | **Activities** | Sync from Garmin Connect, only recent data after the first run |
| 🩹 | **Injuries** | Symptom log, pain chart, edit or resolve an injury |

## 🚀 Getting started

Requirements: Python 3.12+ and a Garmin Connect account.

### 1. Install

```bash
git clone https://github.com/PrettyDragonfly/sidetrack.git
cd sidetrack
```

**macOS**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

**Windows (PowerShell)**

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
```

### 2. 🔑 Add your Garmin API key

Create a [Personal API Key](https://connect.garmin.com/app/settings/personalApiToken). Save it in the file below, with nothing else in it. Never put it inside the project folder.

**macOS** (paste the key when asked, then run the other lines)

```bash
read -s "KEY?Garmin API key: "
```

```bash
mkdir -p ~/.config/garmin
printf '%s' "$KEY" > ~/.config/garmin/connect-personal-api-key
chmod 600 ~/.config/garmin/connect-personal-api-key
unset KEY
```

**Windows (PowerShell)** (paste the key in Notepad, then save)

```powershell
New-Item -ItemType Directory -Force "$HOME\.config\garmin"
New-Item -ItemType File -Force "$HOME\.config\garmin\connect-personal-api-key"
notepad "$HOME\.config\garmin\connect-personal-api-key"
```

### 3. ▶️ Run

**macOS**

```bash
.venv/bin/python -m streamlit run app.py
```

**Windows (PowerShell)**

```powershell
.venv\Scripts\python -m streamlit run app.py
```

## 📖 How to use it

1. Open **Activities** and click **Sync with Garmin** (history starts on 1 March 2026, see `sidetrack/garmin.py`).
2. Plan your week in **Planning**.
3. Log how you feel in **Injuries**.
4. Compare in **Review** and check your **Dashboard**.

## 🔒 Privacy

Data stays in a local SQLite file (`data/`), ignored by Git. The API key lives outside the project.

---

*Personal project. Not affiliated with Garmin. Not a medical tool.*
