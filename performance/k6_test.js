import http from 'k6/http';
import { check, sleep } from 'k6';

const API_URL = 'http://localhost:8000/ask';
const REQUEST_HEADERS = { 'Content-Type': 'application/json' };
const REQUEST_BODY = {
  question: '응답을 느리게 만들어 주세요.',
  model_type: 'rule_based',
};

export const options = {
  stages: [
    { duration: '10s', target: 5 },
    { duration: '20s', target: 10 },
    { duration: '10s', target: 0 },
  ],
  thresholds: {
    http_req_duration: ['p(95)<1500'],
    http_req_failed: ['rate<0.05'],
  },
};

export default function () {
  const res = http.post(API_URL, JSON.stringify(REQUEST_BODY), {
    headers: REQUEST_HEADERS,
  });

  check(res, {
    'status is 200': (r) => r.status === 200,
    'has delay keyword': (r) => String(r.json('answer')).includes('지연'),
  });
  sleep(1);
}
