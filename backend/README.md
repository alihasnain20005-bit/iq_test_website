Flask Brain Frame Backend
======================

Setup:
1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python app.py
   ```

4. Visit http://localhost:5000

Project Structure:
- `app.py` - Main Flask application
- `requirements.txt` - Python dependencies
- `backend/tests/` - Test files
- `backend/static/` - Static assets
- `backend/templates/` - HTML templates

Dependencies (requirements.txt):
- Flask==3.0.3
- Flask-CORS==5.0.0
- python-dotenv==1.0.1

Key Files:
- `app.py` - Main application with routes for test, results, API
- `questions.json` - Test questions and answers
- `tests/` - Unit and integration tests