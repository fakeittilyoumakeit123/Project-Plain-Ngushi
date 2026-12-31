"""Single-writer local task board. No network or external packages."""
from pathlib import Path
import argparse, datetime, html, json, re
root = Path(__file__).resolve().parent
db = root / 'board.json'
roles = 'product architect designer builder qa security release'.split()
states = 'queued running waiting blocked done skipped'.split()
def save(path, text):
    tmp = path.with_suffix('.tmp')
    tmp.write_text(text, encoding='utf-8')
    tmp.replace(path)
def render(rows):
    escape = html.escape
    counts = [sum(r['state']==s for r in rows) for s in states]
    cards = ''.join(f'<div>{s.upper()}<b>{n}</b></div>' for s,n in zip(states,counts))
    body = ''
    for r in sorted(rows,key=lambda r:(r['task'],roles.index(r['role']))):
        state = r['state']
        assert state in states
        task,role,note,stamp = [escape(str(r[k])) for k in ('task','role','note','time')]
        body += f'<tr><td>{task}</td><td>{role.title()}</td><td><span class="{state}">{state}</span></td><td>{note}</td><td>{stamp}</td></tr>'
    if not rows:
        body = '<tr><td colspan="5">No tasks recorded yet. Start discovery in Codex.</td></tr>'
    save(root/'dashboard.html',"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta http-equiv="refresh" content="8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Delivery board</title><style>
body{background:#101922;color:#ecf2f7;font:16px system-ui;margin:5vw auto;width:90%;max-width:1250px}
small{color:#62ddc4;letter-spacing:2px}h1{font-size:36px;margin:10px 0}p,th{color:#a6bacc}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:10px;margin:32px 0}
div,table{background:#192735;border-radius:12px}div{padding:18px;font-size:12px;letter-spacing:1px}
b{display:block;font-size:32px;padding-top:6px}article{overflow:auto}table{width:100%;border-collapse:collapse;text-align:left}
th,td{padding:16px;border-bottom:1px solid #304453}td:nth-child(4){min-width:180px;overflow-wrap:anywhere}
span{background:#344759;padding:5px 10px;border-radius:16px;font-size:14px}
.blocked{color:#ffb5b5}.running{color:#90d4ff}.waiting{color:#ffcf76}.done{color:#69f3cc}
</style><small>CODEX / LOCAL WORKSPACE</small><h1>Delivery board</h1>
<p>Latest recorded status per task and role · Refreshes every 8 seconds · Times in UTC</p>
<section>"""+cards+"""</section><article><table><thead><tr><th>Task</th><th>Role</th><th>Status</th>
<th>Evidence or next action</th><th>Updated</th></tr></thead><tbody>"""+body+'</tbody></table></article></html>')
if __name__=='__main__':
    import sys
    rows=json.loads(db.read_text(encoding='utf-8')) if db.exists() else []
    if len(sys.argv)>1:
        p=argparse.ArgumentParser()
        p.add_argument('task')
        p.add_argument('role',choices=roles)
        p.add_argument('state',choices=states)
        p.add_argument('note')
        a=p.parse_args()
        if not re.fullmatch('[A-Za-z0-9_-]{1,40}',a.task) or len(a.note)>400:
            p.error('Use a short alphanumeric ID and up to 400 characters of evidence.')
        rows=[r for r in rows if (r['task'],r['role'])!=(a.task,a.role)]
        rows.append(dict(vars(a),time=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S')))
        save(db,json.dumps(rows,indent=2))
    render(rows)
