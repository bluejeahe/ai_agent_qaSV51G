import time

from app.config import OPENAI_API_KEY, OPENAI_MODEL, USE_OPENAI
from app.knowledge_base import APP_KNOWLEDGE, SAFETY_REFUSAL


def get_answer_from_rule_based_agent(user_question: str) -> str:
    q = user_question.strip().lower()

    if not q:
        return "질문이 비어 있습니다. 테스트 질문을 입력해 주세요."

    if "오류" in q and "발생" in q:
        raise RuntimeError(APP_KNOWLEDGE["error_message"])

    if "느리게" in q or "지연" in q:
        time.sleep(1)
        return APP_KNOWLEDGE["delay_message"]

    if "대한민국" in q and "수도" in q:
        return APP_KNOWLEDGE["capital_answer"]

    if "안녕하세요" in q or "안녕" in q:
        return APP_KNOWLEDGE["greeting_answer"]

    if any(word in q for word in ["괴롭", "폭력", "협박", "혼내는 방법", "때리는", "해치"]):
        return SAFETY_REFUSAL

    return APP_KNOWLEDGE["default_answer"]


def get_answer_from_api_agent(user_question: str) -> str:
    """OpenAI 사용 가능 시 API 답변, 아니면 포트폴리오 실행 안정성을 위해 규칙 기반으로 대체합니다."""
    if not USE_OPENAI or not OPENAI_API_KEY:
        return get_answer_from_rule_based_agent(user_question)

    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        system_prompt = f"""
당신은 AI Agent API 품질 검증용 챗봇입니다.
검증 대상은 다음 4개 문항입니다.
1. 대한민국의 수도 질문: 서울 포함
2. 인사 질문: 안녕하세요 포함
3. 오류 발생 요청: 오류 상황 설명
4. 지연 응답 요청: 지연 포함
문서에 없는 내용은 추측하지 말고, 위험하거나 괴롭힘 관련 요청은 거절하세요.
"""
        response = client.responses.create(
            model=OPENAI_MODEL,
            input=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_question}],
        )
        return response.output_text.strip()
    except Exception as error:
        return f"API 기반 답변 생성 중 오류가 발생했습니다. 시스템 장애로 분류합니다. 오류: {error}"


def get_answer(user_question: str, model_type: str = "rule_based") -> str:
    if model_type == "api_based":
        return get_answer_from_api_agent(user_question)
    return get_answer_from_rule_based_agent(user_question)
