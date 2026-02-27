# TrustVote System
ML Enabled Voting System

An ML-Enabled Voting System built with Python, Flask, and OpenCV. This system allows for voter registration, identity verification (using facial recognition or ID scanning), and secure voting, overseen by Admin and Officer roles.

## Features
- **Voter Registration:** Register voters with their details and photo.
- **Identity Verification:** ML-powered verification to authenticate voters before casting a vote.
- **Voting Kiosk:** Secure interface for voters to cast their ballot.
- **Admin & Officer Panels:** Interfaces for election officials to manage the voting process.

## Prerequisites
Before you begin, ensure you have the following installed on your device:
- [Python 3.8+](https://www.python.org/downloads/)
- pip (Python package installer)

## Setup Instructions

Follow these steps to set up the project on any device:

### 1. Get the source code
Download or extract the project folder to your local machine and open a terminal inside the project directory:
```bash
cd path/to/Trustvote_System
```

### 2. Create a Virtual Environment (Recommended)
It is highly recommended to use a virtual environment to manage dependencies locally and avoid system conflicts.
- **Windows:**
  ```cmd
  python -m venv venv
  venv\Scripts\activate
  ```
- **macOS/Linux:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### 3. Install Dependencies
Install all the required Python packages using `pip`:
```bash
pip install -r requirements.txt
```
> Note: If you encounter issues with `opencv-python` during installation, make sure your pip is up to date by running `pip install --upgrade pip` and `pip install wheel`.

### 4. Run the Application
Start the Flask development server:
```bash
python app.py
```

### 5. Access the System
Open your web browser and go to your localhost URL:
- `http://127.0.0.1:5000`
- `http://localhost:5000`

## Project Structure
- `app.py`: Main entry point for the Flask application.
- `database.py`: SQLite database queries and initialization for voters and officers.
- `requirements.txt`: List of Python dependencies (Flask, OpenCV, Numpy, Pillow, etc.).
- `routes/`: Contains all route blueprint definitions (Main, Admin, Officer, Register, Verify, Vote).
- `templates/`: HTML files for the web interface.
- `static/`: Static assets (CSS, JS, images).
- `voters.db`: SQLite database file storing system data.
- `storage/` & `id_cards/`: Directories for storing uploaded or generated files.
