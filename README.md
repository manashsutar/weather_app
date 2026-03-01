# 🌤 WeatherNow — Django Weather Application

A production-ready weather application built with **Django 4.2**, **Bootstrap 5**, and the **OpenWeather API**. Features a Glassmorphism UI, server-side API calls, full error handling, and a responsive layout.

---

## ✨ Features

| Feature | Detail |
|---|---|
| **Real-time weather** | City search → OpenWeather API → instant results |
| **Temperature toggle** | Switch between °C and °F client-side |
| **7 weather stats** | Humidity, wind, visibility, pressure, cloudiness, sunrise/sunset |
| **Glassmorphism UI** | Animated gradient background, frosted glass cards, floating icon |
| **Full error handling** | 404, 401, 429, 5xx, Timeout, ConnectionError |
| **Quick search** | One-click buttons for popular cities |
| **Responsive** | Mobile-first Bootstrap 5 grid (iPhone → Desktop) |
| **Secure** | API key hidden via `python-decouple`, never in source code |

---

## 🗂 Project Structure

```
weather_project/
├── manage.py
├── requirements.txt
├── .env.example           ← copy to .env and fill in your values
├── .gitignore
│
├── weather_project/       ← Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
└── weather/               ← Weather app
    ├── views.py           ← All API logic, error handling, data transform
    ├── urls.py
    ├── apps.py
    ├── templates/
    │   └── weather/
    │       └── index.html ← Glassmorphism UI template
    └── static/
        └── weather/
            ├── css/
            │   └── style.css   ← All custom styles
            ├── js/
            │   └── app.js      ← Spinner, unit toggle, quick cities
            └── icons/
                └── fallback.svg
```

---

## 🚀 Quick Start

### 1. Clone and set up the virtual environment
```bash
git clone <your-repo-url>
cd weather_project

python -m venv .venv
source .venv/bin/activate      # macOS/Linux
# .venv\Scripts\activate       # Windows
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment variables
```bash
cp .env.example .env
```

Open `.env` and fill in your values:
```env
SECRET_KEY=your-50-char-random-secret-key
DEBUG=True
OPENWEATHER_API_KEY=your_api_key_here
```

> **Get your free API key** at [openweathermap.org/api](https://openweathermap.org/api).
> Free tier includes 1,000 calls/day — more than enough for development.

### 4. Collect static files & run
```bash
python manage.py collectstatic --noinput
python manage.py runserver
```

Visit **http://127.0.0.1:8000** in your browser. 🎉

---

## 🔒 Security Notes

- **Never hardcode** your `OPENWEATHER_API_KEY` in `views.py` or `settings.py`.
- The `.env` file is already in `.gitignore` — ensure it stays that way.
- For production: set `DEBUG=False` and configure `ALLOWED_HOSTS` properly.
- The API key is read once at module load via `decouple.config()` and never logged.

---

## 🧱 Data Flow

```
Browser Search Form (POST)
       │
       ▼ CSRF-protected
Django index view (views.py)
       │
       ├── Input sanitisation (empty, maxlength)
       │
       ▼ requests.get(timeout=8)
OpenWeather API (api.openweathermap.org)
       │
       ├── 200 OK → parse_weather_data() → context["weather"]
       ├── 404    → city not found error message
       ├── 401    → config error (logged internally)
       ├── 429    → rate limit message
       ├── 5xx    → generic service error
       ├── Timeout    → user-friendly timeout message
       └── ConnectionError → network error message
       │
       ▼
Django Template (index.html)
       │
       ├── {% if weather %} → render weather card + stats
       ├── {% if error %}   → render Bootstrap alert
       └── {% if not weather and not error %} → empty state
```

---

## 🎨 UI Components

| Component | Technology |
|---|---|
| Background | Animated CSS gradient mesh + blur orbs |
| Cards | CSS `backdrop-filter: blur()` glassmorphism |
| Weather icon | OpenWeather CDN `@4x.png` with SVG fallback |
| Icon animation | CSS `@keyframes floatIcon` (translateY) |
| Search | Bootstrap `input-group` with custom dark styling |
| Error | Bootstrap `alert-dismissible` with custom glass style |
| Loading | Bootstrap `spinner-border` toggled via JS |
| Grid | Bootstrap 5 responsive `col-*` breakpoints |

---

## 📦 Dependencies

| Package | Version | Purpose |
|---|---|---|
| `Django` | 4.2.x | Web framework |
| `requests` | 2.32.x | HTTP calls to OpenWeather API |
| `python-decouple` | 3.8 | Load secrets from `.env` |
