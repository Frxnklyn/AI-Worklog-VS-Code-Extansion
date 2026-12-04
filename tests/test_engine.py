"""Linux-hosted integration test of the same Go engine (no VS Code required)."""
import csv, json, os, pathlib, subprocess, tempfile, concurrent.futures
from datetime import datetime

BASE=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    tmp=pathlib.Path(tmp); exe=tmp/'engine'; data=tmp/'data'
    subprocess.run(['go','build','-o',str(exe),'.'],cwd=BASE/'engine',check=True)
    env=dict(os.environ,AI_WORKLOG_TEST_ROOT=str(data),TZ='UTC')
    def run(*args,body=None,fail=False):
        p=subprocess.run([str(exe),*args],input=json.dumps(body) if body is not None else '',text=True,capture_output=True,env=env,check=False)
        if fail: assert p.returncode!=0,p.stdout; return
        assert p.returncode==0,p.stderr
        return json.loads(p.stdout)
    def event(action,sid,stamp,prompt=''):
        return run(action,body={'sessionId':sid,'timestamp':stamp,'prompt':prompt,'cwd':'/tmp/GenAI'})
    run('init'); run('save-booking',body={'booking_id':'GENAI','booking_number':'001','booking_text':'GenAI Entwicklung','active':'true'})
    run('save-task',body={'task_id':'DEV','task_name':'GenAI','booking_id':'GENAI','definition':'AiFactory; Änderungen\nTests','active':'true'})
    assert 'DEV' in event('session','A','2026-12-04T08:00:00Z')['additionalContext']
    # Old schema, BOM, semicolon, quoted multiline values, existing historical data.
    old=data/'daily'/'2026-12-04.csv'
    old.write_text('activity_id;task_id;task_name;project;start_time;end_time;duration_seconds;activity_type;description;result;status;session_id;ide\nold;OLD;Alt;Core;2026-12-04T07:00:00Z;2026-12-04T07:01:00Z;60;Analysis;"Alt;Text";;completed;old;VS Code\n',encoding='utf-8-sig')
    event('start','A','2026-12-04T08:00:00Z','LDAN-3245')
    run('annotate','--session-id','A','--task-id','LDAN-3245','--task-name','AiFactory','--activity-type','Analysis','--description','Änderung; "Test"\nZeile','--result','OK','--catalog-task-id','DEV')
    event('stop','A','2026-12-04T08:01:35Z');event('stop','A','2026-12-04T08:01:36Z')
    snap=run('snapshot','2026-12-04');assert len(snap['activities'])==2
    a=snap['activities'][1];assert a['duration_seconds']=='95' and a['booking_text']=='GenAI Entwicklung' and a['description']=='Änderung; "Test"\nZeile'
    assert snap['activities'][0]['description']=='Alt;Text';assert snap['tasks'][0]['definition']=='AiFactory; Änderungen\nTests'
    run('assign',body={'day':'2026-12-04','activity_id':'old','catalog_task_id':'DEV'});assert run('snapshot','2026-12-04')['activities'][0]['assignment_status']=='manual'
    def worker(i):
        event('start',f'parallel-{i}','2026-12-04T09:00:00Z');event('stop',f'parallel-{i}','2026-12-04T09:01:00Z')
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:list(pool.map(worker,range(16)))
    assert len(run('snapshot','2026-12-04')['activities'])==18
    event('start','midnight','2026-12-04T23:59:30Z');event('stop','midnight','2026-12-05T00:00:30Z')
    assert run('snapshot','2026-12-05')['activities'][0]['duration_seconds']=='30'
    event('start','cancel','2026-12-05T09:00:00Z');event('end','cancel','2026-12-05T09:00:02Z');assert run('snapshot','2026-12-05')['activities'][-1]['status']=='incomplete'
    run('pause');event('start','paused','2026-12-05T10:00:00Z');event('stop','paused','2026-12-05T10:01:00Z');assert len(run('snapshot','2026-12-05')['activities'])==2
    run('resume');assert not run('snapshot','2026-12-05')['paused']
    run('save-task',body={'task_id':'../bad'},fail=True)
    print('PASS: legacy CSV, catalog, annotations, duplicate stop, reassignment, 16 concurrent activities, midnight, incomplete, pause/resume, invalid ID')
