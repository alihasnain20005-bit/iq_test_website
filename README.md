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

## Quick Start
From the repository root, run the backend in one terminal:

```bash
python -m pip install -r backend/requirements.txt
python backend/populate_db.py
python backend/app.py
```

Run the frontend in a second terminal:

```bash
cd frontend
npm ci
npm start
```

Visit http://localhost:3000. The question database, installed packages, and production build are generated locally, not stored in Git. To serve the frontend from Flask on port 5000, run `npm run build` from `frontend/` first.

## Testing
- Run automated tests: `pytest`
- Linting: `flake8`
- Type checking: `typescript`
- Accessibility: `axe-cli`, `lighthouse`