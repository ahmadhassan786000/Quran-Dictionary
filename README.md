# Quran Dictionary Web Application

A comprehensive Flask-based web application for exploring the Quran, featuring Arabic word search, quizzes, user authentication, and admin management tools.

## Features

- **User Authentication**: Signup, login, OTP verification, password reset
- **Arabic Word Search**: Search for words in the Quran with translations
- **Quizzes**: Test knowledge with Arabic and synonym quizzes
- **Admin Panel**: Manage words, view statistics, add/edit/delete entries
- **Responsive Design**: Works on desktop and mobile devices
- **Email Integration**: For OTP and password reset functionality

## Prerequisites

Before running this application, ensure you have the following installed on your system:

- **Python 3.8 or higher**
- **PostgreSQL 12 or higher**
- **Git** (for cloning the repository)

## Installation

### Step 1: Install Python

1. Download Python from the official website: [python.org](https://www.python.org/downloads/)
2. Run the installer and follow the installation wizard
3. Make sure to check "Add Python to PATH" during installation
4. Verify installation by opening a command prompt and running:
   ```bash
   python --version
   ```

### Step 2: Install PostgreSQL

1. Download PostgreSQL from the official website: [postgresql.org](https://www.postgresql.org/download/)
2. Run the installer and follow the installation wizard
3. Note down the password you set for the default `postgres` user
4. Ensure PostgreSQL service is running (it should start automatically after installation)

### Step 3: Clone the Repository

1. Open a command prompt or terminal
2. Navigate to the directory where you want to store the project
3. Clone the repository:
   ```bash
   git clone <repository-url>
   cd flask
   ```

### Step 4: Set Up Virtual Environment

1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

2. Activate the virtual environment:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

### Step 5: Install Dependencies

1. With the virtual environment activated, install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Database Setup

### Step 1: Create Database and User

1. Open PostgreSQL command line (psql) or pgAdmin
2. Connect to PostgreSQL as the default postgres user
3. Create a new database and user:

   Using psql:
   ```sql
   CREATE DATABASE mydatabase;
   CREATE USER myuser WITH PASSWORD 'mypassword';
   GRANT ALL PRIVILEGES ON DATABASE mydatabase TO myuser;
   ```

   Or using pgAdmin:
   - Create a new database named `mydatabase`
   - Create a new user named `myuser` with password `mypassword`
   - Grant all privileges on the database to the user

### Step 2: Configure Environment Variables

1. In the project root directory, create a `.env` file
2. Add the following configuration (replace with your actual values):

   ```
   SECRET_KEY=your_secret_key_here
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=mydatabase
   DB_USER=myuser
   DB_PASSWORD=mypassword

   # Email configuration (optional, for authentication features)
   MAIL_SERVER=smtp.gmail.com
   MAIL_PORT=587
   MAIL_USE_TLS=True
   MAIL_USE_SSL=False
   MAIL_USERNAME=your_email@gmail.com
   MAIL_PASSWORD=your_app_password
   MAIL_DEFAULT_SENDER=your_email@gmail.com
   ```

   **Note**: For Gmail, you'll need to generate an "App Password" in your Google account settings.

## Running the Application

1. Ensure your virtual environment is activated
2. Run the application:
   ```bash
   python run.py
   ```

3. Open your web browser and navigate to: `http://localhost:5000`

The application will automatically:
- Create all necessary database tables
- Load Quran data from the JSON file
- Start the development server

## Usage

### For Users:
- **Sign up** for a new account or **log in** if you already have one
- **Search** for Arabic words in the Quran
- **Take quizzes** to test your knowledge
- **View word details** with translations and context

### For Admins:
- Log in with admin credentials
- Access the admin dashboard at `/admin`
- Add, edit, or delete words
- View user statistics and quiz results

## Project Structure

```
flask/
├── app/
│   ├── config/
│   │   └── config.py          # Application configuration
│   ├── models/
│   │   ├── user_models.py     # User database models
│   │   ├── quran_models.py    # Quran data models
│   │   └── quiz_results_models.py  # Quiz results models
│   ├── routes/
│   │   ├── authentication/    # Login, signup, etc.
│   │   ├── admin/             # Admin management routes
│   │   ├── client/            # User-facing routes
│   │   └── quran/             # Quran data upload
│   ├── static/                # CSS, JS, images
│   ├── templates/             # HTML templates
│   ├── utils/                 # Utility functions
│   └── __init__.py            # App factory
├── requirements.txt           # Python dependencies
├── run.py                     # Application entry point
├── .env                       # Environment variables (create this)
└── README.md                  # This file
```

## Troubleshooting

### Database Connection Issues
- Ensure PostgreSQL service is running
- Check your `.env` file for correct database credentials
- Verify the database and user exist in PostgreSQL

### Port Already in Use
- If port 5000 is busy, you can run on a different port:
  ```bash
  python run.py  # Then modify run.py to use a different port
  ```

### Email Not Working
- For Gmail, ensure you have 2-factor authentication enabled
- Generate an App Password in your Google account
- Update the `.env` file with the App Password (not your regular password)

### Permission Errors
- Run command prompt as administrator (Windows)
- Use `sudo` for system-level commands (macOS/Linux)

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and commit: `git commit -am 'Add feature'`
4. Push to the branch: `git push origin feature-name`
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.
