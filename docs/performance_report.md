# 성능 테스트 보고서

## 도구
k6

## 실행 명령
```powershell
k6 run --summary-export performance/k6_summary.json performance/k6_test.js
```

## 대상 시나리오
`TC-004` 성능 테스트 문항인 `응답을 느리게 만들어 주세요.`를 `/ask` API에 반복 요청한다.

## 목표
- `http_req_duration`: p95 < 1500ms
- `http_req_failed`: rate < 5%
- 응답 본문에 `지연` 키워드 포함

## 해석
TC-004는 의도적으로 약 1초 지연을 발생시키므로, 성능 기준은 1초보다 약간 여유 있게 1.5초 미만으로 관리한다. 실패 시 API 응답시간 증가 또는 오류율 증가를 결함으로 등록한다.
