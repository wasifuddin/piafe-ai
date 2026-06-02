# PIAFE-AI

**Property Image Analysis and Feature Extraction Using AI**
ICT802 Capstone Project · Tech Adaptive · Group 1 · VIT

---

## Overview

PIAFE-AI is a web application that analyses real estate property images automatically. Upload a property photograph and the system works out the room type, checks the flooring, assesses the lighting, looks for windows, and rates the overall condition of the property. The results are saved to a database and exported as a JSON or CSV file.

The live version is available at: https://piafeai.streamlit.app/
Login: username `project` / password `altair123`

---

## How It Works

Every image goes through five stages in sequence.

1. **Validate** — checks the file format, minimum size (50 x 50 px), and file integrity
2. **Pre-process** — resizes to 224 x 224 px, normalises pixel values, corrects brightness if needed
3. **Classify** — determines the room type and produces a confidence score
4. **Extract features** — analyses flooring, lighting, window presence, and property condition
5. **Generate output** — writes a JSON file and a CSV file and saves everything to the database

---

## Project Structure

```
piafe-main/
├── app.py                        Main Streamlit web application
├── requirements.txt              Python dependencies
├── run.sh                        One-command setup script (Linux / macOS)
├── run.bat                       One-command setup script (Windows CMD)
├── run.ps1                       One-command setup script (Windows PowerShell)
├── runtime.txt                   Python version specification
├── pipeline/
│   ├── validator.py              Stage 1: format, size, and integrity checks
│   ├── preprocessor.py           Stage 2: resize, normalise, CLAHE correction
│   ├── classifier.py             Stage 3: room type classification
│   ├── feature_extractor.py      Stage 4: flooring, lighting, window, condition
│   └── output_generator.py       Stage 5: JSON and CSV export
├── database/
│   ├── db.py                     Database setup and table creation
│   └── models.py                 Query helpers
├── uploads/                      Created automatically — stores uploaded images
├── outputs/                      Created automatically — stores result files
└── .streamlit/
    └── config.toml               Streamlit configuration
```

---

## Requirements

- Python 3.11 or higher
- 2 GB free disk space
- Internet connection on first run (downloads ~100 MB of required files)
- Google Chrome 124+, Firefox 125+, or Edge 124+

---

## Running the Application

### Option A: One Command (Recommended)

Open a terminal in the project folder and run the script for your operating system.

**Windows — PowerShell:**
```powershell
.\run.ps1
```

**Windows — Command Prompt:**
```cmd
run.bat
```

**Linux or macOS:**
```bash
bash run.sh
```

The script creates a virtual environment, installs all dependencies, and launches the application. Open a browser and go to `http://localhost:8501`.

---

### Option B: Manual Setup

```bash
# Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Launch the application
streamlit run app.py
```

Open a browser and go to `http://localhost:8501`.

---

## First Run Notes

- On the first run, required files (~100 MB) are downloaded automatically. This happens once only.
- The database file `piafe.db` is created automatically in the project root.
- The `uploads/` and `outputs/` folders are created automatically if they do not exist.
- The first analysis may take up to 60 seconds. Subsequent runs complete within 30 seconds.

---

## Dependencies

| Package                   | Version   | Purpose                        |
|---------------------------|-----------|--------------------------------|
| streamlit                 | 1.35.0    | Web application framework      |
| tensorflow                | 2.16.1    | Image classification           |
| opencv-python-headless    | 4.9.0.80  | Computer vision operations     |
| numpy                     | 1.26.4    | Array and numerical operations |
| Pillow                    | 10.3.0    | Image loading and validation   |
| pandas                    | 2.2.2     | CSV handling and display       |

---

## Database

All results are saved to `piafe.db`, a SQLite database with six tables.

| Table                 | Purpose                                            |
|-----------------------|----------------------------------------------------|
| Properties            | Real estate property records                       |
| Images                | Every uploaded image and its processing status     |
| RoomClassifications   | Room type and confidence score per image           |
| VisualFeatures        | Flooring, lighting, window, and condition results  |
| StructuredOutputs     | Record of every JSON and CSV file generated        |
| ModelVersions         | Version history of the processing configuration   |

---

## Output Files

Each analysis produces two files in the `outputs/` folder.

**JSON** (`piafe_{id}.json`) — contains the image ID, filename, timestamp, room type, confidence scores for all five room categories, and all four feature values.

**CSV** (`piafe_{id}.csv`) — one row per image, 18 columns, ready to open in Excel or any spreadsheet tool.

---

## Running Tests

```bash
pytest
```

All 57 test cases pass on the submitted codebase.

---

## Team

| Name                    | Student ID | Role                          |
|-------------------------|------------|-------------------------------|
| Hasibul Hasnat          | 62312      | Project Manager               |
| Zannatul Ferdous        | 63093      | QA Analyst / Documentation    |
| Mohammed Zaid Pariyani  | 62950      | Developer / Test Lead         |
| Ann Phara Bin Muj Biha  | 61473      | Data Engineer / Tester        |
| Ashraful Islam          | 62860      | Configuration Manager / Tester|

---

## License

ICT802 Capstone Project — Victoria Institute of Technology, 2025.
