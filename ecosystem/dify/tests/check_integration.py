import json,sys,secrets
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'backend'))
from app import Game, Store, Conflict

def main():
 store=Store();game=Game(store,'test-secret-'+secrets.token_hex(24));player='detective-test-'+secrets.token_hex(10)
 results=[]
 def turn(action,key):
  p=game.prepare({'player_id':player,'action':action,'request_id':key})
  r=game.commit({'plan':p['plan'],'signature':p['signature'],'story':'【模型测试桩】请依据本轮检索资料查看案件。'})
  results.append({'action':action,'state':r['state'],'retrieved':len(p['plan']['sources']),'output':r['output']})
  return p,r
 p,r=turn('开始挑战','1');assert p['plan']['sources'] and r['state']['case_index']==0
 assert all('entry_id' in x['citation'] for x in p['plan']['sources'])
 turn('记住：用短句解释','2')
 p,r=turn('B','3');assert r['state']['score']==1 and r['state']['answered']
 p,r=turn('B','3');assert r['replayed'] and r['state']['score']==1
 turn('B','4');assert results[-1]['state']['score']==1
 turn('下一题','5');assert results[-1]['state']['case_index']==1
 turn('C','6');assert results[-1]['state']['score']==2
 turn('下一题','7');p,r=turn('A','8');assert r['state']['score']==3
 restored=Game(Store(),game.secret.decode());state=restored.prepare({'player_id':player,'action':'查看进度','request_id':'9'})
 assert state['plan']['state']['score']==3 and state['plan']['state']['promise']=='用短句解释'
 other=game.prepare({'player_id':player+'other','action':'查看进度','request_id':'1'})
 assert other['plan']['state']['score']==0 and not other['memory_used']
 nohit=game.prepare({'player_id':player,'action':'量子海獭的邮政编号','request_id':'10'})
 assert not nohit['plan']['sources']
 empty=game.commit({'plan':nohit['plan'],'signature':nohit['signature'],'story':'我猜答案是123'})
 assert '我猜答案是123' not in empty['output'] and '未找到' in empty['output']
 cited=game.prepare({'player_id':player,'action':'PowerContext 记忆','request_id':'11'})
 assert cited['plan']['sources']
 try:game.commit({'plan':cited['plan'],'signature':cited['signature'],'story':'虚构来源[D99]'})
 except ValueError:pass
 else:raise AssertionError('Invented citation accepted')
 tampered=dict(state['plan']);tampered['state']=dict(tampered['state'],score=99)
 try:game.commit({'plan':tampered,'signature':state['signature'],'story':'篡改'})
 except ValueError:pass
 else:raise AssertionError('Signature not checked')
 print(json.dumps({'real_powercontext_http':True,'retrieval_and_exact_citations':True,'cross_instance_progress_restore':True,'repeat_answer_does_not_score_twice':True,'cross_player_isolation':True,'no_result_is_empty':True,'tampering_rejected':True,'real_dify_import':False,'real_model':False,'model_output':'Explicit fixed fixture','results':results,'http_records':store.trace},ensure_ascii=False,indent=2))

if __name__=='__main__':main()
