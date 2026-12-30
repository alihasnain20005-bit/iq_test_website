# Brain Frame

A Swiss-grid Brain Frame website built with a Flask backend and a React frontend.

## Features
- Interactive brain frame test with multiple question types
- Score calculation and display
- Responsive design (mobile, tablet, desktop)
- Dark theme with accessible contrast
- WCAG 2.2 compliant
- Analytics integration
- SEO meta tags
- Social sign-in (Google, GitHub, Twitter)
- Email integration (Mailchimp/SendGrid)
- Automated testing setup

## Quick Start (One Command)

```bash
# Windows
start.bat

# macOS / Linux / Git Bash
./start.sh
```

This single command:
1. Creates a Python virtual environment (first run only)
2. Installs Flask + dependencies
3. Seeds the SQLite database with 400,000 ultra-hard questions
4. Builds the React frontend (first run only)
5. Serves everything from Flask at **http://localhost:5000**

Press **Ctrl+C** to stop the server.

---

### Manual / Development Workflow

If you prefer separate terminals for hot-reload development:

**Terminal 1 — Backend (API on :5000)**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python populate_db.py
python app.py
```

**Terminal 2 — Frontend (dev server on :3000, proxies API to :5000)**
```bash
cd frontend
npm ci
npm start
```

The React dev server proxies `/api/*` to the Flask backend automatically (configured in `frontend/package.json`).

## Testing
- Run automated tests: `pytest`
- Linting: `flake8`
- Type checking: `typescript`
- Accessibility: `axe-cli`, `lighthouse`