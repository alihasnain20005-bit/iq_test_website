"""Tests for the Brain Frame Flask backend."""
import json
import sys
import os

# Add the backend directory to the path
sys.path.insert(0, os.path.dirname(__file__))

from app import app, load_questions

import pytest


class TestApp:
    """Test cases for the Flask application."""

    @pytest.fixture
    def client(self):
        """Create a test client for the Flask app."""
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        with app.test_client() as client:
            yield client

    def test_load_questions(self):
        """Test that questions can be loaded from JSON."""
        questions = load_questions()
        assert 'questions' in questions
        assert len(questions['questions']) > 0
        # The test suite requires exactly 50 questions
        assert len(questions['questions']) == 50

    def test_index_route(self, client):
        """Test the index route returns 200."""
        response = client.get('/')
        assert response.status_code == 200

    def test_test_route_GET(self, client):
        """Test the test route GET returns 200."""
        response = client.get('/test')
        assert response.status_code == 200

    def test_api_questions(self, client):
        """Test the API questions endpoint."""
        response = client.get('/api/questions')
        assert response.status_code == 200
        data = response.get_json()
        assert 'questions' in data
        # The test suite requires exactly 50 questions
        assert len(data['questions']) == 50

    def test_api_answer_silent(self, client):
        """Test that submitting an answer is silent (no is_correct in response)."""
        # First, set up session by fetching questions
        response = client.get('/api/questions')
        questions = response.get_json()['questions']
        assert len(questions) == 50

        response = client.post('/api/answer', json={
            'question_id': questions[0]['id'],
            'selected_answer': 'A'
        })
        assert response.status_code == 200
        data = response.get_json()
        # Silent evaluation: response must NOT include is_correct/score feedback
        assert 'is_correct' not in data
        assert 'score' not in data
        # But it must confirm the answer was accepted
        assert data['success'] is True
        assert data['total'] == 50
        assert data['remaining'] == 49

    def test_api_answer_missing_fields(self, client):
        """Test submitting answer with missing fields."""
        response = client.post('/api/answer', json={})
        assert response.status_code == 400

    def test_api_question_not_found(self, client):
        """Test answering a non-existent question."""
        response = client.post('/api/answer', json={
            'question_id': 999999999,
            'selected_answer': 'A'
        })
        assert response.status_code == 404

    def test_api_result(self, client):
        """Test submitting test results with IRT scoring."""
        # Get questions first to initialize session
        response = client.get('/api/questions')
        questions = response.get_json()['questions']
        # Answer all questions silently (pick the first option each time)
        for q in questions:
            client.post('/api/answer', json={
                'question_id': q['id'],
                'selected_answer': q['options'][0]['id']
            })

        response = client.post('/api/result', json={
            'user_name': 'Test User',
            'time_taken': 120
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True
        result = data['result']
        # Result must include the new IRT/WAIS-IV fields
        assert 'iq_score' in result
        assert 'weighted_score' in result
        assert 'category_breakdown' in result
        assert 'wai_index' in result
        assert 'total_questions' in result
        # WAIS-IV indices present
        assert set(['vci', 'pri', 'wmi', 'psi']).issubset(set(result['wai_index'].keys()))
        # IQ clamped between 40 and 160
        assert 40 <= result['iq_score'] <= 160
        # total_questions should be 50
        assert result['total_questions'] == 50

    def test_calculate_iq(self):
        """Test the IRT-based calculate_iq function."""
        from app import calculate_iq
        # Perfect score: all items correct out of all possible.
        # With p capped at 0.99, max IQ is ~138, clamped ceiling is 160.
        cat_totals = {'arithmetic': 10, 'logic': 10, 'number': 10, 'sequence': 5, 'spatial': 5}
        cat_scores = {'arithmetic': 10, 'logic': 10, 'number': 10, 'sequence': 5, 'spatial': 5}
        iq_score, breakdown = calculate_iq(cat_scores, cat_totals)
        assert iq_score <= 160  # IQ never exceeds the upper clamp
        # All perfect categories should have 100.0 percentage
        assert breakdown['arithmetic'] == 100.0

    def test_calculate_iq_zero(self):
        """Test calculate_iq with zero possible items."""
        from app import calculate_iq
        iq_score, breakdown = calculate_iq({}, {})
        assert iq_score == 100
        assert breakdown == {}

    def test_api_email_signup(self, client):
        """Test email signup endpoint."""
        response = client.post('/api/email-signup', json={'email': 'test@example.com'})
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] is True

    def test_api_email_signup_invalid(self, client):
        """Test email signup with invalid email."""
        response = client.post('/api/email-signup', json={'email': 'not-an-email'})
        assert response.status_code == 400

    def test_oauth_start_missing_credentials(self, client):
        """Test OAuth start without credentials returns an error."""
        response = client.get('/api/auth/google/start')
        assert response.status_code in (200, 503)
        data = response.get_json()
        assert 'success' in data
