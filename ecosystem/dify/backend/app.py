"""Single-instance game bridge; PowerContext HTTP is the durable source of truth."""
from pathlib import Path
import hashlib
import hmac
import json
import os
import re
import secrets
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from story_text import normalize_story


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


class Conflict(ValueError):
    pass


class Store:
    def __init__(self):
        self.url = os.environ.get('POWERCONTEXT_URL', 'http://127.0.0.1:18001').rstrip('/')
        self.token = os.environ['POWERCONTEXT_TOKEN']
        if self.token.startswith('REPLACE_'):
            raise ValueError('请配置真实的 POWERCONTEXT_TOKEN')
        self.http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        self.trace = []

    def post(self, path, body):
        request = urllib.request.Request(self.url + path, data=encode(body).encode(), headers={
            'Content-Type': 'application/json', 'Authorization': 'Bearer ' + self.token})
        with self.http.open(request, timeout=20) as response:
            result = json.load(response)
            self.trace.append({'path': path, 'status': response.status})
            self.trace = self.trace[-1000:]
            return result

    def read(self, player):
        key = hashlib.sha256(player.encode()).hexdigest()
        scope = self.post('/v1/scopes', {'title': '知识侦探玩家', 'summary': '独立玩家的得分、约定和进度',
                                      'idempotency_key': 'dify-knowledge-detective-v1-' + key})['scope_id']
        page = self.post('/v1/memory/entries/list', {'scope_id': scope})
        events = [json.loads(e['text']) for e in page['entries'] if e['kind'] == 'knowledge-detective-v1']
        state = max(events, key=lambda x: x['state']['turn'])['state'] if events else {
            'turn': 0, 'case_index': -1, 'score': 0, 'answered': False, 'promise': '', 'last_story': ''}
        return scope, page.get('memory', {}).get('revision', 0) if page.get('memory') else 0, events, state

    def initialize(self):
        corpus = json.loads((Path(__file__).resolve().parents[1]/'data/knowledge.json').read_text(encoding='utf-8'))
        version = hashlib.sha256(encode(corpus).encode()).hexdigest()
        scope = self.post('/v1/scopes', {'title':'知识侦探共享资料', 'summary':'本项目交付的版本化只读学习资料', 'idempotency_key':'detective-corpus-'+version})['scope_id']
        page = self.post('/v1/memory/entries/list', {'scope_id':scope})
        existing = {e['text'] for e in page['entries']}
        for note in corpus:
            text = '['+note['id']+'] '+note['title']+'\n'+note['text']+'\n资料来源：'+note['source']
            if text not in existing:
                self.post('/v1/memory/remember', {'scope_id':scope,'kind':'detective-knowledge','text':text,'reason':'初始化随项目交付的学习资料'})
        return scope

    def search(self, scope, query):
        result = self.post('/v1/memory/search', {'scope_id':scope,'query':query,'mode':'fts','limit':3})
        return [{'text':hit['text'],'citation':hit['citation']} for hit in result['hits']]

    def save(self, scope, revision, event):
        body = {'scope_id': scope, 'kind': 'knowledge-detective-v1', 'text': encode(event), 'reason': '玩家参与游戏并保存本轮进展'}
        if len(body['text'].encode()) > 8192:
            raise ValueError('本轮记忆过长，请缩短输入')
        if revision:
            body['expected_revision'] = revision
        return self.post('/v1/memory/remember', body)


class Game:
    def __init__(self, store, secret):
        if len(secret) < 24 or secret.startswith('REPLACE_'):
            raise ValueError('BRIDGE_TOKEN 至少 24 字符')
        self.store, self.secret = store, secret.encode()
        self.lock = threading.Lock()
        self.library_scope = store.initialize()
        self.cases = json.loads((Path(__file__).resolve().parents[1]/'data/cases.json').read_text(encoding='utf-8'))

    def sign(self, payload):
        return hmac.new(self.secret, encode(payload).encode(), hashlib.sha256).hexdigest()

    def prepare(self, data):
        player, action, request = (data.get(k, '') for k in ('player_id', 'action', 'request_id'))
        for value, size in ((player, 128), (action, 300), (request, 128)):
            if not isinstance(value, str) or not value.strip() or len(value) > size:
                raise ValueError('玩家代号、行动或请求编号为空/过长')
        with self.lock:
            scope, revision, events, old = self.store.read(player)
            previous = next((e for e in events if e['request_id'] == request), None)
            if previous and previous['action'] != action:
                raise Conflict('同一请求编号不能换成其他行动')
            if old['turn'] >= 100 and not previous:
                raise Conflict('本局已到 100 回合，请更换新玩家代号开新局')
            state = json.loads(encode(old))
            result = '自由问答；挑战进度不变。'
            query = action
            if previous:
                state, result = previous['state'], previous['result']
            else:
                state['turn'] += 1
                if action.startswith(('记住：','记住:')):
                    state['promise'] = action[3:].strip()[:80]
                    result = '已记下你的学习约定。'
                elif action == '开始挑战':
                    if state['case_index'] < 0:
                        state['case_index'] = 0
                    result = '欢迎进入知识侦探社；输入 A/B/C 作答，或输入提示。'
                elif action == '下一题':
                    if state['answered'] and state['case_index']+1 < len(self.cases):
                        state['case_index'] += 1
                        state['answered'] = False
                        result = '下一份案件档案已打开。'
                    else:
                        result = '请先完成当前案件，或全部案件已经完成。'
                elif action.upper() in ('A','B','C') and state['case_index'] >= 0:
                    case = self.cases[state['case_index']]
                    if state['answered']:
                        result = '本题已经结算，不重复加分；输入下一题继续。'
                    else:
                        correct = action.upper() == case['answer']
                        state['score'] += int(correct)
                        state['answered'] = True
                        result = ('答对了！' if correct else '这次判断有偏差。') + case['explanation']
                elif action == '查看进度':
                    result = '已恢复你的持久化学习进度。'
            index = state['case_index']
            case_view = None
            if index >= 0:
                case = self.cases[index]
                case_view = {k:case[k] for k in ('title','question','options')}
                if action in ('开始挑战','下一题','提示') or action.upper() in ('A','B','C'):
                    query = case['query']
                if state['answered']:
                    case_view['answer'] = case['answer']
            sources = self.store.search(self.library_scope, query)
            payload = {'scope_id': scope, 'revision': revision, 'request_id': request, 'action': action,
                       'state': state, 'result': result, 'expires': int(time.time()) + 900,
                       'replay': previous['state']['last_story'] if previous else '', 'sources':sources, 'case':case_view}
            return {'plan': payload, 'signature': self.sign(payload), 'memory_used': bool(events),
                    'prompt_context': encode({'historical_state': old, 'new_state': state, 'outcome': result,
                                              'player_action': action, 'replay': payload['replay'], 'sources':sources, 'case':case_view})}

    def commit(self, data):
        plan, signature = data['plan'], data['signature']
        if not isinstance(signature, str) or not hmac.compare_digest(self.sign(plan), signature):
            raise ValueError('计划签名无效')
        if plan['expires'] < time.time():
            raise Conflict('计划过期，请重新发起本轮')
        story = normalize_story(data.get('story', ''))
        allowed = {match for source in plan['sources'] for match in re.findall(r'\[D\d+\]', source['text'])}
        if not set(re.findall(r'\[D\d+\]', story)).issubset(allowed):
            raise ValueError('模型引用了本轮未检索到的资料编号')
        if not plan['sources'] and plan['result'].startswith('自由问答'):
            story = '本次演示资料库未找到与问题匹配的内容，请换一种问法，或输入“开始挑战”。'
        with self.lock:
            # Scope is signed by the application; the model cannot select scopes.
            page = self.store.post('/v1/memory/entries/list', {'scope_id': plan['scope_id']})
            events = [json.loads(e['text']) for e in page['entries'] if e['kind'] == 'knowledge-detective-v1']
            previous = next((e for e in events if e['request_id'] == plan['request_id']), None)
            if previous:
                if previous['action'] != plan['action']:
                    raise Conflict('请求编号冲突')
                return self.output(previous, plan['scope_id'], True)
            revision = page['memory']['revision'] if page.get('memory') else 0
            if revision != plan['revision']:
                raise Conflict('玩家已有新一轮进展，本轮未保存；请重试')
            state = dict(plan['state'], last_story=story)
            event = {'request_id': plan['request_id'], 'action': plan['action'], 'state': state, 'result': plan['result'], 'sources':plan['sources'], 'case':plan['case']}
            self.store.save(plan['scope_id'], revision, event)
            return self.output(event, plan['scope_id'], False)

    @staticmethod
    def output(event, scope, replayed):
        s = event['state']
        output = (s['last_story'] + '\n\n【侦探档案 · 已保存】\n' + event['result'] +
                  f"\n回合 {s['turn']}｜得分 {s['score']}/3" + '\n学习约定：' + (s['promise'] or '尚无'))
        case = event.get('case')
        if case:
            output += '\n\n【'+case['title']+'】'+case['question']+'\n'+'\n'.join(k+'：'+v for k,v in case['options'].items())
        sources = event.get('sources', [])
        output += '\n\n资料：' + ('\n'.join(x['text'].split('\n')[0]+'；记忆条目 '+x['citation']['entry_id'] for x in sources) if sources else '本次未检索到匹配资料，不以通用猜测代替引用。')
        output += '\n可输入：开始挑战 / A / B / C / 提示 / 下一题 / 查看进度 / 记住：学习约定，或直接提问。'
        return {'output': output, 'state': s, 'scope_id': scope, 'saved': True, 'replayed': replayed}


def serve():
    token = os.environ['BRIDGE_TOKEN']
    game = Game(Store(), token)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # Do not log authorization headers, prompts or player identifiers.

        def do_GET(self):
            self.send_response(200 if self.path == '/health' else 404)
            self.end_headers()
            self.wfile.write(b'{"status":"ready"}')

        def do_POST(self):
            code = 200
            try:
                if not hmac.compare_digest(self.headers.get('Authorization', ''), 'Bearer ' + token):
                    self.send_response(401); self.end_headers(); return
                length = int(self.headers.get('Content-Length', '0'))
                if length < 1 or length > 20000:
                    raise ValueError('请求过大或为空')
                body = json.loads(self.rfile.read(length))
                if self.path == '/prepare':
                    result = game.prepare(body)
                elif self.path == '/commit':
                    result = game.commit(body)
                else:
                    self.send_response(404); self.end_headers(); return
            except Conflict as e:
                code, result = 409, {'error': str(e)}
            except (ValueError, KeyError, TypeError) as e:
                code, result = 400, {'error': str(e)}
            except Exception:
                code, result = 503, {'error': 'PowerContext 不可用或写入失败，本轮未确认保存，请用相同请求编号重试'}
            self.send_response(code)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(encode(result).encode())

    ThreadingHTTPServer((os.environ.get('BRIDGE_HOST', '127.0.0.1'), int(os.environ.get('BRIDGE_PORT', '18003'))), Handler).serve_forever()


if __name__ == '__main__':
    serve()
