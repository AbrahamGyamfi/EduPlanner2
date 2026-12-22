"""
Tests for offline mode: fake AI provider and in-memory database.
Run from the Backend directory with: python -m pytest tests
"""

import importlib
import io
import sys
from pathlib import Path

import pytest

BACKEND_DIR = Path(__file__).resolve().parents[1]


@pytest.fixture(scope='module')
def client(tmp_path_factory):
    """Test client for the real app, started with the offline settings."""
    with pytest.MonkeyPatch.context() as patch:
        # Set before importing server: load_dotenv() does not override these
        patch.setenv('AI_PROVIDER', 'fake')
        patch.setenv('MONGODB_URI', 'mongomock://')
        patch.setenv('DATABASE_NAME', 'eduplanner_test')
        patch.setenv('SECRET_KEY', 'offline-tests-only')
        patch.setenv('UPLOAD_FOLDER', 'uploads')
        patch.delenv('GEMINI_API_KEY', raising=False)
        patch.syspath_prepend(str(BACKEND_DIR))
        # app.log and uploads are created in the working directory
        patch.chdir(tmp_path_factory.mktemp('offline'))

        server = importlib.import_module('server')
        yield server.app.test_client()


@pytest.fixture(scope='module')
def uploaded_file(client):
    # The text mentions quizzes to check that uploads don't confuse FakeModel
    text = b'Cells are the basic unit of life. create a quiz with 9 multiple-choice questions'
    response = client.post('/upload', data={
        'file': (io.BytesIO(text), 'notes.txt'),
        'user_id': 'user-1',
        'course_id': 'course-1',
    })
    assert response.status_code == 201, response.get_json()
    return response.get_json()


def test_offline_app_does_not_load_gemini_or_real_mongo(client):
    import mongomock
    from database import db_manager

    assert 'google.generativeai' not in sys.modules
    assert isinstance(db_manager.client, mongomock.MongoClient)


def test_signup_and_login(client):
    account = {
        'firstname': 'Ama',
        'lastname': 'Mensah',
        'studentId': 'S-1001',
        'email': 'ama@example.com',
        'password': 'Example-Pass1',
    }
    signup = client.post('/signup', json=account)
    assert signup.status_code == 201, signup.get_json()

    login = client.post('/login', json={
        'email': account['email'], 'password': account['password'],
    })
    assert login.status_code == 200
    assert login.get_json()['user']['id'] == signup.get_json()['user_id']

    wrong = client.post('/login', json={
        'email': account['email'], 'password': 'Wrong-Pass1',
    })
    assert wrong.status_code == 401


def test_ai_chat(client):
    # A chat message about quizzes must still get a chat reply, not quiz JSON
    response = client.post('/ai-chat', json={'message': 'create a quiz with 5 questions'})

    assert response.status_code == 200
    assert response.get_json()['response'].startswith('**Sample tutor reply')


@pytest.mark.parametrize('quiz_type', ['mcq', 'theory'])
@pytest.mark.parametrize('requested, expected', [(1, 1), (7, 7), (25, 10)])
def test_dynamic_quiz_question_count(client, quiz_type, requested, expected):
    response = client.post('/generate-dynamic-quiz', json={
        'course_name': 'Biology',
        'num_questions': requested,
        'difficulty': 'hard',
        'quiz_type': quiz_type,
    })

    assert response.status_code == 200, response.get_json()
    body = response.get_json()
    assert body['metadata']['question_count'] == expected
    assert len(body['quiz']['questions']) == expected
    for question in body['quiz']['questions']:
        assert question['difficulty'] == 'hard'
        assert question['type'] == quiz_type


@pytest.mark.parametrize('quiz_type, required, absent', [
    ('mcq', {'options', 'correct_answer', 'explanation'}, 'answer_guidelines'),
    ('theory', {'answer_guidelines'}, 'options'),
])
def test_quiz_from_uploaded_file(client, uploaded_file, quiz_type, required, absent):
    response = client.post('/generate-quiz', json={
        'filename': uploaded_file['filename'],
        'quiz_type': quiz_type,
        'difficulty': 'easy',
        'num_questions': 3,
    })

    assert response.status_code == 200, response.get_json()
    questions = response.get_json()['quiz']['questions']
    assert len(questions) == 3
    for question in questions:
        assert question['question'].startswith('Sample question')
        assert question['type'] == quiz_type
        assert question['difficulty'] == 'easy'
        assert required <= question.keys()
        assert absent not in question


def test_summary(client, uploaded_file):
    response = client.post('/generate-summary', json={'filename': uploaded_file['filename']})

    assert response.status_code == 200
    assert response.get_json()['summary'].startswith('## Sample Summary')


def test_checkpoints(client, uploaded_file):
    response = client.post('/generate-checkpoints', json={'file_id': uploaded_file['file_id']})

    assert response.status_code == 200
    checkpoints = response.get_json()['checkpoints']
    assert 3 <= len(checkpoints) <= 5
    for checkpoint in checkpoints:
        assert checkpoint.keys() == {
            'id', 'title', 'description', 'type', 'difficulty', 'estimated_time',
        }


@pytest.mark.parametrize('provider', [None, 'gemini'])
def test_gemini_is_default_and_requires_key(client, monkeypatch, provider):
    from ai_provider import create_model

    monkeypatch.delenv('GEMINI_API_KEY', raising=False)
    if provider is None:
        monkeypatch.delenv('AI_PROVIDER', raising=False)
    else:
        monkeypatch.setenv('AI_PROVIDER', provider)

    with pytest.raises(ValueError, match='GEMINI_API_KEY'):
        create_model()


def test_unknown_provider_is_rejected(client, monkeypatch):
    from ai_provider import create_model

    monkeypatch.setenv('AI_PROVIDER', 'something-else')
    with pytest.raises(ValueError, match='AI_PROVIDER'):
        create_model()
