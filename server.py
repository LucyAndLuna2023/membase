from flask import Flask, request, jsonify
import sqlite3, time
app = Flask(__name__)
DB = '/opt/memories.db'
def init():
    conn = sqlite3.connect(DB)
    conn.execute('CREATE TABLE IF NOT EXISTS memories (id INTEGER PRIMARY KEY AUTOINCREMENT, platform TEXT, content TEXT, tags TEXT, created REAL)')
    conn.commit()

@app.route('/memories', methods=['POST'])
def save():
    d = request.json or {}
    conn = sqlite3.connect(DB)
    conn.execute('INSERT INTO memories (platform,content,tags,created) VALUES(?,?,?,?)', [d.get('platform','unknown'), d.get('content',''), ','.join(d.get('tags',[])), time.time()])
    conn.commit()
    mid = conn.execute('SELECT last_insert_rowid()').fetchone()[0]
    return jsonify({'ok': True, 'id': mid})

@app.route('/memories', methods=['GET'])
def search():
    q = request.args.get('q','')
    conn = sqlite3.connect(DB)
    rows = conn.execute('SELECT * FROM memories WHERE content LIKE ? ORDER BY created DESC LIMIT 20', [f'%{q}%']).fetchall() if q else conn.execute('SELECT * FROM memories ORDER BY created DESC LIMIT 20').fetchall()
    return jsonify([{'id':r[0],'platform':r[1],'content':r[2],'tags':r[3],'created':r[4]} for r in rows])

@app.route('/memories/<int:mid>', methods=['DELETE'])
def delete(mid):
    conn = sqlite3.connect(DB)
    conn.execute('DELETE FROM memories WHERE id=?', [mid])
    conn.commit()
    return jsonify({'ok': True})

@app.route('/ui')
def ui():
    return '''<!DOCTYPE html><html lang=zh><head><meta charset=UTF-8><meta name=viewport content="width=device-width,initial-scale=1.0"><title>AI Memory Layer</title><style>*{margin:0;padding:0;box-sizing:border-box}body{background:#0d1117;color:#c9d1d9;font-family:Arial;padding:20px;max-width:800px;margin:0 auto}h1{font-size:24px;margin-bottom:20px}.card{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:16px;margin-bottom:16px}input,textarea{width:100%;padding:10px;background:#0d1117;border:1px solid #30363d;border-radius:6px;color:#c9d1d9;font-size:14px;margin-bottom:8px}textarea{height:80px;resize:vertical}button{background:#238636;color:white;border:none;padding:10px 20px;border-radius:6px;cursor:pointer;font-size:14px}.mem{border-bottom:1px solid #30363d;padding:12px 0}.tag{background:#1f6feb22;border:1px solid #1f6feb44;border-radius:4px;padding:2px 8px;font-size:12px;margin-right:4px;color:#58a6ff}.time{color:#484f58;font-size:11px}.del{color:#da3633;background:none;border:1px solid #da3633;padding:2px 8px;font-size:11px;float:right}</style></head><body><h1>AI Memory Layer</h1><div class=card><input id=platform placeholder=Platform><textarea id=content placeholder=Content...></textarea><input id=tags placeholder=Tags><button onclick=save()>Save</button></div><div class=card><input id=search placeholder=Search... oninput=load()></div><div id=list></div><script>var AUTH="Bearer sk-memory-demo";async function load(){var q=document.getElementById("search").value;var r=await fetch("/memories?q="+encodeURIComponent(q),{headers:{Authorization:AUTH}});var d=await r.json();document.getElementById("list").innerHTML=d.map(function(m){return"<div class=mem>"+(m.tags||"").split(",").filter(function(t){return t}).map(function(t){return"<span class=tag>"+t.trim()+"</span>"}).join("")+"<button class=del onclick=del("+m.id+")>x</button><div>"+m.content+"</div><div class=time>"+m.platform+" "+new Date(m.created*1000).toLocaleString()+"</div></div>"}).join("")}async function save(){var p=document.getElementById("platform").value||"general";var c=document.getElementById("content").value;var t=document.getElementById("tags").value.split(",").map(function(x){return x.trim()}).filter(function(x){return x});await fetch("/memories",{method:"POST",headers:{"Content-Type":"application/json",Authorization:AUTH},body:JSON.stringify({platform:p,content:c,tags:t})});document.getElementById("content").value="";load()}async function del(id){await fetch("/memories/"+id,{method:"DELETE",headers:{Authorization:AUTH}});load()}load();</script></body></html>'''

@app.route('/')
def index():
    return jsonify({'service': 'AI Memory Layer', 'version': '0.1', 'ui': '/ui', 'endpoints': ['POST /memories','GET /memories','DELETE /memories/<id>']})

if __name__ == '__main__':
    init()
    app.run(host='0.0.0.0', port=5000)
