"""Regression checks for reasoning output leaking into the saved answer."""
from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from story_text import main, normalize_story


class StoryTextTests(unittest.TestCase):
    def test_reasoning_does_not_consume_answer_limit(self):
        raw = '<think>\n<!--dify-deepseek-reasoning-->' + 'private reasoning\n' * 100 + '</think>\n正文[D01]'
        self.assertEqual(normalize_story(raw), '正文[D01]')

    def test_multiple_case_insensitive_blocks(self):
        self.assertEqual(normalize_story('<THINK>hidden</THINK>正文<think>hidden</think>'), '正文')

    def test_unfinished_reasoning_is_not_saved(self):
        with self.assertRaisesRegex(ValueError, '推理尚未结束'):
            normalize_story('<think>incomplete reasoning')

    def test_reasoning_only_is_not_reported_as_an_answer(self):
        with self.assertRaisesRegex(ValueError, '正式回答'):
            normalize_story('<think>hidden</think>  ')

    def test_visible_answer_is_bounded(self):
        answer = normalize_story('正' * 1000)
        self.assertEqual(len(answer), 800)
        self.assertTrue(answer.endswith('…'))

    def test_normal_answer_and_citation_are_preserved(self):
        self.assertEqual(normalize_story('  正文[D01]\n第二行  '), '正文[D01]\n第二行')

    def test_non_text_is_rejected(self):
        with self.assertRaisesRegex(ValueError, '文本'):
            normalize_story(None)

    def test_pack_preserves_signed_plan_and_json_escaping(self):
        plan = {'replay': '', 'scope_id': 'scope', 'value': '引号"与换行\n'}
        packed = main(json.dumps({'plan': plan, 'signature': 'signature'}), '<think>hidden</think>正式回答')
        body = json.loads(packed['body'])
        self.assertEqual(body, {'plan': plan, 'signature': 'signature', 'story': '正式回答'})

    def test_replay_takes_precedence_over_new_model_output(self):
        body = json.loads(main(json.dumps({'plan': {'replay': '已保存正文'}, 'signature': 'signature'}), '新回答')['body'])
        self.assertEqual(body['story'], '已保存正文')


if __name__ == '__main__':
    unittest.main()
