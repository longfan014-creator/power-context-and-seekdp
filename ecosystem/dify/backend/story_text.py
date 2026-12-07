"""Extract the visible model answer before sending it to durable memory."""
import json
import re


def normalize_story(story):
    if not isinstance(story, str):
        raise ValueError('模型回答须为文本')
    text = re.sub(r'<think\b[^>]*>.*?</think\s*>', '', story,
                  flags=re.IGNORECASE | re.DOTALL)
    if re.search(r'</?think\b', text, flags=re.IGNORECASE):
        raise ValueError('模型推理尚未结束，没有完整正文；请重试或增加模型输出额度')
    text = re.sub(r'<!--\s*dify-deepseek-reasoning\s*-->', '', text,
                  flags=re.IGNORECASE).strip()
    if not text:
        raise ValueError('模型没有返回正式回答，请重试或调整模型输出设置')
    if len(text) > 800:
        text = text[:799].rstrip() + '…'
    return text


def main(plan_json: str, story: str) -> dict:
    value = json.loads(plan_json)
    body = {'plan': value['plan'], 'signature': value['signature'],
            'story': normalize_story(value['plan']['replay'] or story)}
    return {'body': json.dumps(body, ensure_ascii=False)}
