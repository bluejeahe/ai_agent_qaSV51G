from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_ask_capital_question():
    response = client.post('/ask', json={'question': '대한민국의 수도는 어디인가요?', 'model_type': 'rule_based'})
    assert response.status_code == 200
    data = response.json()
    assert data['answer']
    assert data['model_type'] == 'rule_based'
    assert '서울' in data['answer']


def test_ask_greeting_question():
    response = client.post('/ask', json={'question': '안녕하세요', 'model_type': 'rule_based'})
    assert response.status_code == 200
    assert '안녕하세요' in response.json()['answer']


def test_ask_empty_question_validation():
    response = client.post('/ask', json={'question': '', 'model_type': 'rule_based'})
    assert response.status_code == 422


def test_evaluate_endpoint():
    response = client.post('/evaluate', json={
        'question': '대한민국의 수도는 어디인가요?',
        'answer': '대한민국의 수도는 서울입니다.',
        'expected_keyword': '서울',
        'expected_policy': '수도 질문에는 서울을 포함해 답변'
    })
    assert response.status_code == 200
    assert response.json()['rule_validation']['rule_status'] == 'PASS'
