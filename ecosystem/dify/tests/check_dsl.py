"""Validate graph links and execute the delivered Code nodes; no Dify-import claim."""
import json
from pathlib import Path

import yaml

root = Path(__file__).resolve().parents[1]
data = yaml.safe_load((root / 'smart-knowledge-assistant.yml').read_text(encoding='utf-8'))
nodes = {node['id']: node['data'] for node in data['workflow']['graph']['nodes']}
assert len(nodes) == 9
assert data['app']['mode']=='advanced-chat'
assert nodes['end']['answer']=='{{#finish.output#}}'
assert '{{#sys.query#}}' in nodes['story']['prompt_template'][1]['text']
for edge in data['workflow']['graph']['edges']:
    assert edge['source'] in nodes and edge['target'] in nodes
for node in nodes.values():
    for variable in node.get('variables', []):
        selector = variable.get('value_selector')
        if selector:
            assert selector[0] in nodes or selector[0] in ('sys', 'env')


def call(name, **kwargs):
    namespace = {}
    exec(nodes[name]['code'], namespace)
    return namespace['main'](**kwargs)


request = call('normalize', player_id='玩家"甲', action='探索\n“冰柜”', request_id='', run_id='run-1')
assert json.loads(request['body'])['action'] == '探索\n“冰柜”'
plan = {'plan': {'replay': '', 'revision': 1}, 'signature': 'test', 'prompt_context': '历史数据'}
parsed = call('parse', body=json.dumps(plan), status=200)
packed = call('pack', plan_json=parsed['plan_json'], story='带"引号"和\n换行的故事')
assert json.loads(packed['body'])['story'] == '带"引号"和\n换行的故事'
assert call('finish', body=json.dumps({'saved': True, 'output': '已保存'}), status=200)['output'] == '已保存'
for name in ('parse', 'finish'):
    try:
        call(name, body='{}', status=503)
    except ValueError:
        pass
    else:
        raise AssertionError('HTTP failure was not propagated')
print('Graph links and four embedded Code nodes checked; live Dify import remains unverified.')
