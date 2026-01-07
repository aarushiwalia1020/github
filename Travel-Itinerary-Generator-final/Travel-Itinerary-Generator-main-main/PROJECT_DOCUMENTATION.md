# Travel Itinerary Generator - Complete Project Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Technology Stack](#technology-stack)
4. [Project Structure](#project-structure)
5. [Backend Implementation](#backend-implementation)
6. [Frontend Implementation](#frontend-implementation)
7. [Database Schema](#database-schema)
8. [API Integrations](#api-integrations)
9. [Security Features](#security-features)
10. [Key Features](#key-features)
11. [Installation & Setup](#installation--setup)
12. [Usage Guide](#usage-guide)

---

## Project Overview

**Travel Itinerary Generator** (TravelEase.com) is a web-based application that helps users create personalized travel itineraries based on their source, destination, and travel dates. The application combines weather forecasting with AI-powered itinerary generation to provide users with comprehensive travel plans that include weather-aware suggestions and budget-friendly recommendations.

### Core Functionality
- **Weather Forecasting**: Provides detailed weather information for the destination during the travel period
- **AI-Powered Itinerary Generation**: Uses Google Gemini AI to generate personalized travel plans
- **User Authentication**: Secure registration and login system with password hashing
- **PDF Export**: Users can download their itineraries as PDF documents

---

## Architecture

### System Architecture
```
┌─────────────────┐
│   Frontend      │
│  (HTML/CSS/JS)  │
│   Bootstrap 5   │
└────────┬────────┘
         │
         │ HTTP Requests
         │
┌────────▼────────┐
│   Flask App     │
│   (Backend)     │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
┌───▼───┐ ┌──▼────┐
│ SQLite│ │ APIs  │
│  DB   │ │Gemini │
│       │ │Weather│
└───────┘ └───────┘
```

### Request Flow
1. User submits travel details (source, destination, dates) via frontend form
2. Flask backend validates input and calculates trip duration
3. Backend fetches weather data from Visual Crossing Weather API
4. Backend generates itinerary using Google Gemini AI
5. Results are rendered in dashboard template with weather table and itinerary
6. User can download itinerary as PDF

---

## Technology Stack

### Backend
- **Python 3.11**: Core programming language
- **Flask 3.1.2**: Web framework
- **Flask-SQLAlchemy 3.1.1**: ORM for database operations
- **Flask-Sitemapper**: SEO sitemap generation
- **bcrypt 4.0.1**: Password hashing
- **python-dotenv**: Environment variable management
- **requests 2.31.0**: HTTP library for API calls
- **google-genai**: Google Gemini AI SDK

### Frontend
- **HTML5**: Markup language
- **CSS3**: Styling
- **JavaScript**: Client-side scripting
- **Bootstrap 5.3.2**: CSS framework
- **Font Awesome 6.0.0**: Icons
- **Markdown-it**: Markdown rendering
- **html2pdf.js**: PDF generation

### Database
- **SQLite**: Lightweight relational database

### APIs
- **Visual Crossing Weather API**: Weather data
- **Google Gemini AI API**: Itinerary generation

---

## Project Structure

```
Travel-Itinerary-Generator/
│
├── app.py                 # Main Flask application
├── bard.py                # AI itinerary generation module
├── wsgi.py                # WSGI entry point for deployment
├── requirements.txt       # Python dependencies
├── env.sample            # Environment variables template
├── gunicorn.config.py    # Gunicorn configuration
│
├── templates/            # HTML templates
│   ├── headers.html      # Base template with navigation
│   ├── index.html        # Home page with form
│   ├── dashboard.html    # Results page (weather + itinerary)
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   ├── about.html        # About page
│   ├── contact.html      # Contact page
│   ├── 404.html          # Error page
│   └── robots.txt        # SEO robots file
│
├── static/               # Static assets
│   ├── logo.png         # Logo image
│   ├── logo.svg         # Logo SVG
│   ├── loading.gif      # Loading animation
│   └── share.css        # Share button styles
│
└── instance/            # Database instance
    └── database.db      # SQLite database file
```

---

## Backend Implementation

### 1. Main Application (`app.py`)

#### Flask App Initialization
```python
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from flask_sitemapper import Sitemapper
import bcrypt
import requests
import datetime
import bard, os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
api_key = os.environ.get("WEATHER_API_KEY")
secret_key = os.environ.get("SECRET_KEY")

# Initialize Flask app
app = Flask(__name__)
sitemapper = Sitemapper(app=app)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db = SQLAlchemy(app)
app.secret_key = secret_key
```

**Key Points:**
- Uses environment variables for sensitive data (API keys, secret key)
- SQLite database for user storage
- Session management for user authentication
- Sitemapper for SEO optimization

#### User Model (Database Schema)
```python
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)

    def __init__(self, name, email, password):
        self.name = name
        self.email = email
        # Hash password using bcrypt
        self.password = bcrypt.hashpw(password.encode('utf8'), bcrypt.gensalt()).decode('utf8')

    def check_password(self, password):
        # Verify password against hashed password
        return bcrypt.checkpw(password.encode('utf8'), self.password.encode('utf8'))
```

**Security Features:**
- Passwords are hashed using bcrypt (industry-standard)
- Email uniqueness enforced at database level
- Password verification method for secure login

#### Weather Data Retrieval Function
```python
def get_weather_data(api_key: str, location: str, start_date: str, end_date: str) -> dict:
    """
    Retrieves weather data from Visual Crossing Weather API.
    
    Args:
        api_key: Visual Crossing Weather API key
        location: Destination location
        start_date: Start date in "MM/DD/YYYY" format
        end_date: End date in "MM/DD/YYYY" format
    
    Returns:
        dict: Weather data in JSON format
    """
    # Format dates for API (YYYY-MM-DD)
    base_url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{location}/{start_date}/{end_date}?unitGroup=metric&include=days&key={api_key}&contentType=json"
    
    try:
        response = requests.get(base_url)
        response.raise_for_status()
        data = response.json()
        return data
    except requests.exceptions.RequestException as e:
        print("Error:", e.__str__)
```

**Key Features:**
- Error handling for API failures
- Date formatting for API compatibility
- Returns structured JSON data

#### Main Route - Home Page & Itinerary Generation
```python
@app.route('/', methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # Get form data
        source = request.form.get("source")
        destination = request.form.get("destination")
        start_date = request.form.get("date")
        end_date = request.form.get("return")
        
        # Calculate trip duration
        no_of_day = (datetime.datetime.strptime(end_date, "%Y-%m-%d") - 
                     datetime.datetime.strptime(start_date, "%Y-%m-%d")).days
        
        # Validate dates
        if no_of_day < 0:
            flash("Return date should be greater than the Travel date.", "danger")
            return redirect(url_for("index"))
        
        # Fetch weather data
        try:
            weather_data = get_weather_data(api_key, destination, start_date, end_date)
        except requests.exceptions.RequestException as e:
            flash("Error in retrieving weather data.", "danger")
            return redirect(url_for("index"))
        
        # Generate itinerary using AI
        try:
            plan = bard.generate_itinerary(source, destination, start_date, end_date, no_of_day)
        except Exception as e:
            flash("Error in generating the plan. Please try again later.", "danger")
            return redirect(url_for("index"))
        
        # Render results
        if weather_data:
            return render_template("dashboard.html", weather_data=weather_data, plan=plan)
    
    return render_template('index.html')
```

**Process Flow:**
1. Receives POST request with travel details
2. Validates date range
3. Fetches weather data from external API
4. Generates itinerary using AI
5. Renders dashboard with both weather and itinerary

#### User Authentication Routes

**Registration:**
```python
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        password2 = request.form.get("password2")
        
        # Validate password match
        if password == password2:
            # Check if user exists
            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                flash("User already exists. Please log in.", "danger")
                return redirect("/login")
            else:
                # Create new user with hashed password
                user = User(name=name, email=email, password=password)
                db.session.add(user)
                db.session.commit()
                return redirect("/login")
        else:
            flash("Passwords do not match.", "danger")
            return redirect("/register")
    else:
        return render_template("register.html")
```

**Login:**
```python
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        user = User.query.filter_by(email=email).first()
        
        # Verify credentials
        if user and user.check_password(password):
            # Create session
            session["user_id"] = user.id
            session["user_name"] = user.name
            session["user_email"] = user.email
            flash("Login successful.", "success")
            return redirect(url_for("index"))
        else:
            flash("Wrong email or password. Please try again.", "danger")
            return redirect(url_for("login"))
    else:
        return render_template("login.html")
```

**Logout:**
```python
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("login"))
```

#### Security Features

**Content Security Policy (CSP):**
```python
@app.after_request
def add_csp_header(response):
    csp = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://kit.fontawesome.com ...; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net ...; "
        # ... additional CSP rules
    )
    response.headers['Content-Security-Policy'] = csp
    return response
```

**Purpose:** Prevents XSS attacks by controlling which resources can be loaded.

---

### 2. AI Itinerary Generation (`bard.py`)

```python
from google import genai
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
gemini_api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("PALM_API_KEY")

# Initialize Gemini client
client = None
if gemini_api_key and gemini_api_key.strip():
    client = genai.Client(api_key=gemini_api_key)

def generate_itinerary(source, destination, start_date, end_date, no_of_day):
    """
    Generates a personalized travel itinerary using Google Gemini AI.
    
    Args:
        source: Starting location
        destination: Destination location
        start_date: Travel start date
        end_date: Travel end date
        no_of_day: Number of days
    
    Returns:
        str: Generated itinerary text (Markdown format)
    """
    if not client:
        return "Error: Gemini API key not configured."
    
    # Create prompt for AI
    prompt = f"Generate a personalized trip itinerary for a {no_of_day}-day trip from {source} to {destination} on {start_date} to {end_date}, with an optimum budget (Currency:INR)."
    
    # Generate content using Gemini
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )
    return response.text
```

**Key Features:**
- Uses Google Gemini 2.5 Flash model
- Generates budget-friendly itineraries in INR
- Returns Markdown-formatted text
- Error handling for missing API keys

---

## Frontend Implementation

### 1. Base Template (`templates/headers.html`)

**Navigation Bar:**
```html
<nav class="navbar navbar-expand-lg fixed-top bg-body-tertiary" data-bs-theme="dark">
    <div class="container-fluid">
        <a class="navbar-brand" href="/">
            <img src="{{ url_for('static',filename='logo.png') }}" alt="Logo" />
            <b>TravelEase.com</b>
        </a>
        
        <!-- Navigation Links -->
        <ul class="navbar-nav">
            <li><a href="/">Home</a></li>
            <li><a href="/about">About Us</a></li>
            <li><a href="/contact">Contact Us</a></li>
        </ul>
        
        <!-- User Authentication -->
        {% if session.user_name %}
            <b>Welcome, {{ session.user_name }}</b>
            <a href="/logout">Logout</a>
        {% else %}
            <a href="/login">Login</a>
            <a href="/register">Sign Up</a>
        {% endif %}
    </div>
</nav>
```

**Features:**
- Responsive navigation bar
- Session-based user display
- Flash message container
- Bootstrap 5 styling

### 2. Home Page (`templates/index.html`)

**Travel Form:**
```html
<form action="/" method="POST" class="row g-3">
    <div class="col-12">
        <label for="source">From</label>
        <input type="text" class="form-control" name="source" 
               placeholder="City, State, Country" required />
    </div>
    <div class="col-12">
        <label for="destination">To</label>
        <input type="text" class="form-control" name="destination" 
               placeholder="City, State, Country" required />
    </div>
    <div class="col-6">
        <label for="date">Travel Date</label>
        <input type="date" class="form-control" name="date" required />
    </div>
    <div class="col-6">
        <label for="return">Return Date</label>
        <input type="date" class="form-control" name="return" required />
    </div>
    <div class="col-12">
        <button type="submit" class="btn btn-primary w-100">Generate Plan</button>
    </div>
    <div class="col-12 text-center">
        <img id="loading" style="display: none;" 
             src="{{url_for('static',filename='loading.gif')}}" />
    </div>
</form>
```

**JavaScript for Loading Animation:**
```javascript
// Show loading gif on form submission
document.querySelector('form').addEventListener('submit', function() {
    document.getElementById('loading').style.display = 'block';
});

// Auto-hide flash messages after 5 seconds
setTimeout(function () {
    const alerts = document.querySelectorAll(".alert");
    alerts.forEach(function (alert) {
        alert.style.opacity = 0;
    });
    setTimeout(function () {
        alerts.forEach(function (alert) {
            alert.style.display = "none";
        });
    }, 1000);
}, 5000);
```

### 3. Dashboard/Results Page (`templates/dashboard.html`)

**Weather Data Table:**
```html
<h5><b>Location:</b> {{weather_data['resolvedAddress']}}</h5>
<table class="table table-striped">
    <thead>
        <tr>
            <th>Date</th>
            <th>Current Weather Conditions</th>
            <th>Max Temperature (in °C)</th>
            <th>Min Temperature (in °C)</th>
            <th>Precipitation Probability</th>
            <th>Humidity</th>
            <th>Weather Alerts</th>
        </tr>
    </thead>
    <tbody>
        {% for weather_data_item in weather_data['days'] %}
        <tr>
            <td>{{ weather_data_item['datetime'] }}</td>
            <td>{{ weather_data_item['conditions'] }}</td>
            <td>{{ weather_data_item['tempmax'] }}</td>
            <td>{{ weather_data_item['tempmin'] }}</td>
            <td>{{ weather_data_item['precipprob'] }}</td>
            <td>{{ weather_data_item['humidity'] }}</td>
            <td>{{ weather_data_item['description'] }}</td>
        </tr>
        {% endfor %}
    </tbody>
</table>
```

**Itinerary Display with Markdown Rendering:**
```html
<h1>Your itinerary</h1>
<div id="markdown-content">{{ plan }}</div>

<script src="https://cdn.jsdelivr.net/npm/markdown-it@11.0.1/dist/markdown-it.min.js"></script>
<script>
    // Create Markdown parser
    const md = window.markdownit();
    
    // Convert Markdown to HTML
    const html = md.render(
        document.getElementById("markdown-content").textContent
    );
    
    // Insert converted HTML
    document.getElementById("markdown-content").innerHTML = html;
</script>
```

**PDF Download Functionality:**
```javascript
document.getElementById('download').addEventListener('click', function() {
    var element = document.querySelector('main');
    var opt = {
        margin: 0.5,
        filename: 'itinerary.pdf',
        image: { type: 'png', quality: 100 },
        html2canvas: { scale: 0.8 },
        jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' },
    };
    
    html2pdf().set(opt).from(element).toPdf().get('pdf').then(function(pdf) {
        var totalPages = pdf.internal.getNumberOfPages();
        for (var i = 1; i <= totalPages; i++) {
            pdf.setPage(i);
            pdf.text('Visit us at:"https://TravelEase.com02.pythonanywhere.com"', 
                     0.2, pdf.internal.pageSize.height - 0.3);
        }
        pdf.save('itinerary.pdf');
    });
});
```

### 4. Authentication Pages

**Login Page (`templates/login.html`):**
- Email and password input fields
- Form validation
- Flash message display
- Link to registration page

**Register Page (`templates/register.html`):**
- Name, email, password, and confirm password fields
- Password matching validation
- User existence check (handled in backend)
- Link to login page

---

## Database Schema

### User Table
```sql
CREATE TABLE user (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password VARCHAR(120) NOT NULL
);
```

**Fields:**
- `id`: Primary key (auto-increment)
- `name`: User's full name (unique)
- `email`: User's email address (unique, used for login)
- `password`: Bcrypt-hashed password

---

## API Integrations

### 1. Visual Crossing Weather API

**Endpoint:**
```
https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{location}/{start_date}/{end_date}
```

**Parameters:**
- `location`: Destination city/location
- `start_date`: Start date (YYYY-MM-DD)
- `end_date`: End date (YYYY-MM-DD)
- `unitGroup`: metric (for Celsius)
- `include`: days (daily forecasts)
- `key`: API key

**Response Structure:**
```json
{
    "resolvedAddress": "Mumbai, Maharashtra, India",
    "days": [
        {
            "datetime": "2023-11-06",
            "conditions": "Clear",
            "tempmax": 32,
            "tempmin": 24,
            "precipprob": 10,
            "humidity": 65,
            "description": "Clear throughout the day."
        }
    ]
}
```

### 2. Google Gemini AI API

**Model:** `gemini-2.5-flash`

**Usage:**
- Generates personalized itineraries
- Considers budget constraints (INR)
- Returns Markdown-formatted text
- Includes day-by-day activities and suggestions

---

## Security Features

### 1. Password Security
- **Bcrypt Hashing**: Passwords are hashed using bcrypt with salt
- **No Plain Text Storage**: Passwords never stored in plain text
- **Secure Verification**: `check_password()` method safely compares hashes

### 2. Session Management
- **Secret Key**: Flask secret key from environment variables
- **Session Variables**: User ID, name, and email stored in session
- **Session Clearing**: Proper logout clears all session data

### 3. Content Security Policy (CSP)
- Prevents XSS attacks
- Controls resource loading
- Whitelists trusted CDNs

### 4. Input Validation
- Date range validation (return date > start date)
- Form field requirements
- Email uniqueness check
- Password matching validation

### 5. Error Handling
- Try-catch blocks for API calls
- User-friendly error messages
- Flash messages for feedback

---

## Key Features

### 1. Weather-Aware Itinerary
- Fetches weather forecast for entire trip duration
- Displays temperature, conditions, precipitation probability
- Helps users pack appropriately

### 2. AI-Powered Planning
- Generates personalized itineraries
- Budget-conscious suggestions
- Day-by-day activity breakdown
- Markdown formatting for readability

### 3. User Authentication
- Secure registration with password hashing
- Session-based login
- User profile display
- Protected routes

### 4. PDF Export
- Download itinerary as PDF
- Includes weather data
- Professional formatting
- Footer with website URL

### 5. Responsive Design
- Mobile-friendly interface
- Bootstrap 5 framework
- Adaptive navigation
- Touch-friendly buttons

### 6. SEO Optimization
- Sitemap generation
- Robots.txt file
- Semantic HTML structure

---

## Installation & Setup

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)
- API keys:
  - Visual Crossing Weather API key
  - Google Gemini API key

### Step-by-Step Installation

1. **Clone the repository:**
```bash
git clone https://github.com/TravelEase.com-Kumar78/Travel-Itinerary-Generator.git
cd Travel-Itinerary-Generator
```

2. **Create virtual environment (recommended):**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Create `.env` file:**
```bash
cp env.sample .env
```

5. **Configure environment variables in `.env`:**
```env
WEATHER_API_KEY=your_weather_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_secret_key_here
```

6. **Initialize database:**
```bash
python
>>> from app import app, db
>>> with app.app_context():
...     db.create_all()
```

7. **Run the application:**
```bash
python wsgi.py
```

8. **Access the application:**
```
http://localhost:5000
```

### Production Deployment

**Using Gunicorn:**
```bash
gunicorn -c gunicorn.config.py wsgi:app
```

**WSGI Configuration (`wsgi.py`):**
```python
from app import app

if __name__ == "__main__":
    app.config['TEMPLATES_AUTO_RELOAD'] = True
    app.run()
```

---

## Usage Guide

### For End Users

1. **Registration/Login:**
   - Visit the homepage
   - Click "Sign Up" to create an account
   - Or "Login" if you already have an account

2. **Generate Itinerary:**
   - Enter source location (e.g., "Varanasi, India")
   - Enter destination (e.g., "Mumbai, India")
   - Select travel date
   - Select return date
   - Click "Generate Plan"

3. **View Results:**
   - Weather forecast table for all days
   - AI-generated itinerary with activities
   - Download as PDF option

4. **Download PDF:**
   - Click download button (if available)
   - PDF includes weather data and itinerary

### For Developers

**Adding New Features:**
1. Create new route in `app.py`
2. Create corresponding template in `templates/`
3. Add navigation link in `headers.html`
4. Test thoroughly

**Modifying AI Prompts:**
- Edit `bard.py` → `generate_itinerary()` function
- Modify the prompt string to change itinerary style

**Customizing Weather Display:**
- Modify `dashboard.html` weather table
- Add/remove columns as needed

---

## Limitations & Future Enhancements

### Current Limitations
- Single destination only (no multi-city trips)
- No hotel/flight booking integration
- No real-time collaboration features
- Weather data limited to Visual Crossing API

### Planned Enhancements
- Multi-destination itinerary support
- Hotel and flight suggestions
- Real-time collaboration for group trips
- Integration with booking platforms
- Mobile app development
- Offline itinerary access

---

## Conclusion

The Travel Itinerary Generator is a comprehensive web application that combines weather forecasting with AI-powered itinerary generation. It provides users with personalized, weather-aware travel plans while maintaining security best practices and a user-friendly interface.

The project demonstrates:
- **Backend**: Flask framework, database management, API integration
- **Frontend**: Responsive design, dynamic content rendering, PDF generation
- **Security**: Password hashing, session management, CSP headers
- **Integration**: External APIs (Weather, AI)

This documentation provides a complete overview of the project's architecture, implementation, and usage. For additional support or contributions, please refer to the project's GitHub repository.

---

**Project Version:** 1.0  
**Last Updated:** 2024  
**License:** Apache License 2.0




