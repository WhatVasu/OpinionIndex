# Public Polling Platform

A functional web application designed for creating topics, voting, and analyzing opinion trends through a mathematical **Opinion Volatility Index**. 

Built with **Python**, **Flask**, **MongoDB**, **Bootstrap**, and **Chart.js**.

## Features

- **User Authentication:** Secure registration and login using `Flask-Login` and password hashing.
- **Role-Based Access Control (RBAC):** Distinct privileges for "Admin" (can create and manage topics) and "User" (can view and vote).
- **Topic Management:** Admins can create new public polling topics and deactivate old ones.
- **Voting System:** Users can cast votes (Yes, No, Mixed) on active topics. Each user is restricted to one vote per topic.
- **Opinion Volatility Index:** A robust mathematical backend utility that calculates opinion polarization using information entropy logic.
- **Interactive Dashboard:** Real-time visualization of polling results and volatility status.

## Tech Stack

- **Backend:** Python, Flask, Werkzeug
- **Database:** MongoDB (via `pymongo`)
- **Frontend:** HTML, CSS, Bootstrap, Chart.js
- **Authentication:** Flask-Login, bcrypt

## Getting Started

### Prerequisites

- Python 3.8+
- MongoDB instance running locally or via MongoDB Atlas
- `pip` package manager

### Installation

1. **Set up a Virtual Environment (Recommended):**
   ```bash
   python -m venv .venv
   # On Windows
   .venv\Scripts\activate
   # On macOS/Linux
   source .venv/bin/activate
   ```

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Variables:**
   Create a `.env` file in the root directory (or use `.env.example` as a template) and configure your variables:
   ```env
   SECRET_KEY=your_super_secret_key
   MONGO_URI=mongodb://localhost:27017/polling_db
   ```

### Running the Application

Start the Flask development server:
```bash
python app.py
```

The application will be accessible at `http://127.0.0.1:5000`.

## Architecture Details

- **`app.py`:** Core Flask application routing and authentication logic.
- **`models.py`:** Database interaction models (`User`, `Topic`, `Vote`) and the mathematical logic for the Volatility Index calculation.
- **`templates/`:** HTML templates rendering the frontend UI using Bootstrap.
