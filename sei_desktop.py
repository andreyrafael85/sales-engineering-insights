#!/usr/bin/env python3
"""Sales Engineering Insights - desktop app (local use).

Opens the dashboard in its own window, like an application, and makes the
"Refresh data" button work: clicking it runs the refresh on this machine and
reloads the page when it finishes.

How: the dashboard is served from a tiny local web server bound to 127.0.0.1,
reachable only with a token generated at start-up. Nothing is published, no
port is exposed to the network and nothing runs in the background after the
window is closed.

Usage:
    python sei_desktop.py                 # opens; refreshes if data is older than 12h
    python sei_desktop.py --refresh       # refresh before opening
    python sei_desktop.py --no-refresh    # open straight away
    python sei_desktop.py --max-age 4     # stale after 4 hours
    python sei_desktop.py --browser edge  # chrome | edge | chromium | default
    python sei_desktop.py --no-server     # open the file directly (button shows instructions)
Extra options are forwarded to the refresh script (e.g. --workers 6, --check, --login).
"""
import argparse, http.server, json, os, platform, secrets, shutil, socket, socketserver
import subprocess, sys, threading, time, urllib.parse, webbrowser
import datetime as dt

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

VERSION = '1.1.5'
HERE = os.path.dirname(os.path.abspath(__file__))
WIN, MAC = sys.platform.startswith('win'), sys.platform == 'darwin'
NOWIN = {'creationflags': 0x08000000} if WIN else {}   # CREATE_NO_WINDOW: no console for children

KITS = [
    ('se_insights.html', 'SEI_Lite_version.py', 'Sales Engineering Insights'),
]

CHROMIUM = {
    'chrome': {'win': [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                       r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'],
               'mac': ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'],
               'lin': ['google-chrome', 'google-chrome-stable']},
    'edge': {'win': [r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
                     r'C:\Program Files\Microsoft\Edge\Application\msedge.exe'],
             'mac': ['/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'],
             'lin': ['microsoft-edge', 'microsoft-edge-stable']},
    'chromium': {'win': [r'C:\Program Files\Chromium\Application\chrome.exe'],
                 'mac': ['/Applications/Chromium.app/Contents/MacOS/Chromium'],
                 'lin': ['chromium', 'chromium-browser']},
}

# injected into the served page so the dashboard's own button triggers the refresh
INJECT = """
<script>
(function(){
  var K=new URLSearchParams(location.search).get('k')||'';
  function box(){var d=document.getElementById('seiRefreshBox');if(d)return d;
    d=document.createElement('div');d.id='seiRefreshBox';
    d.style.cssText='position:fixed;inset:0;z-index:9999;display:flex;align-items:center;justify-content:center;background:rgba(10,8,14,.72);backdrop-filter:blur(2px)';
    d.innerHTML='<div style="background:var(--surface,#fff);color:var(--ink,#1A1A1A);border-radius:12px;padding:22px 24px;min-width:360px;max-width:560px;box-shadow:0 20px 60px rgba(0,0,0,.35);font-family:inherit">'
      +'<div style="font-size:16px;font-weight:600;margin-bottom:6px" id="seiRTitle">Refreshing Salesforce data…</div>'
      +'<div style="font-size:13px;color:var(--muted,#5F5A6E);line-height:1.5" id="seiRMsg">This takes about a minute. The page reloads on its own when it finishes.</div>'
      +'<pre id="seiRLog" style="margin:12px 0 0;padding:10px 12px;background:var(--surface2,#F8F7FB);border-radius:9px;font-size:11.5px;line-height:1.45;max-height:190px;overflow:auto;white-space:pre-wrap"></pre>'
      +'<div style="margin-top:14px;text-align:right"><button type="button" id="seiRClose" style="display:none;font:inherit;font-size:13px;font-weight:600;border:1px solid var(--line,#E6E3ED);background:var(--surface,#fff);color:var(--ink,#1A1A1A);border-radius:6px;padding:8px 14px;cursor:pointer">Close</button></div></div>';
    document.body.appendChild(d);
    d.querySelector('#seiRClose').onclick=function(){d.remove()};
    return d;}
  function poll(){
    fetch('/api/status?k='+encodeURIComponent(K)).then(function(r){return r.json()}).then(function(s){
      var log=document.getElementById('seiRLog');if(log&&s.log)log.textContent=s.log.join('\\n'),log.scrollTop=log.scrollHeight;
      if(s.running){setTimeout(poll,1200);return}
      var t=document.getElementById('seiRTitle'),m=document.getElementById('seiRMsg'),c=document.getElementById('seiRClose');
      if(s.ok){if(t)t.textContent='Data refreshed';if(m)m.textContent='Reloading the page…';setTimeout(function(){location.reload()},900);}
      else{if(t)t.textContent='The refresh did not finish';if(m)m.textContent=s.error||'See the output below. The previous data was kept.';if(c)c.style.display='';}
    }).catch(function(){setTimeout(poll,2000)});
  }
  function start(){
    box();
    fetch('/api/refresh?k='+encodeURIComponent(K),{method:'POST'}).then(function(){setTimeout(poll,600)})
      .catch(function(){var m=document.getElementById('seiRMsg');if(m)m.textContent='Could not reach the local app.';});
  }
  function bind(){
    var b=document.getElementById('rbtn');
    if(!b){setTimeout(bind,400);return}
    var c=b.cloneNode(true);c.id='rbtn';b.parentNode.replaceChild(c,b);
    c.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();start()},true);
    c.title='Refreshes the data on this machine';
  }
  var watching=false;
  function watch(){
    fetch('/api/status?k='+encodeURIComponent(K)).then(function(r){return r.json()}).then(function(s){
      if(s.running&&!watching&&!document.getElementById('seiRefreshBox')){watching=true;box();
        var t=document.getElementById('seiRTitle');if(t)t.textContent='Automatic refresh running…';poll();}
      if(!s.running)watching=false;
    }).catch(function(){});
  }
  setInterval(watch,45000);
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',bind);else bind();
})();
</script>
"""


def info(m): print('- ' + m)
def ok(m): print(('\033[32mOK\033[0m  ' if not WIN else 'OK  ') + m)
def fail(m):
    print(('\033[31mERRO\033[0m ' if not WIN else 'ERRO ') + m)
    sys.exit(1)


def find_kit():
    for page, script, title in KITS:
        p = os.path.join(HERE, page)
        if os.path.exists(p):
            s = os.path.join(HERE, script)
            return p, (s if os.path.exists(s) else None), title
    fail('Dashboard not found in this folder. Keep this file next to se_insights.html '
         'or brazil_se_insights.html.')


def find_browser(choice):
    if choice == 'default':
        return None
    order = [choice] if choice != 'auto' else (['edge', 'chrome', 'chromium'] if WIN else ['chrome', 'edge', 'chromium'])
    key = 'win' if WIN else 'mac' if MAC else 'lin'
    for name in order:
        for cand in CHROMIUM.get(name, {}).get(key, []):
            path = cand if os.path.isabs(cand) else shutil.which(cand)
            if path and os.path.exists(path):
                return path
    return None


def data_age_hours(page):
    try:
        t = open(page, encoding='utf-8').read()
        a = t.index('let D=') + 6
        b = t.index(';D.source=D.source', a)
        d = json.loads(t[a:b])
        if d.get('empty'):
            return None
        stamp = d.get('refreshedAt') or d.get('today')
        when = dt.datetime.fromisoformat(stamp if len(stamp) > 10 else stamp + 'T00:00')
        return (dt.datetime.now() - when).total_seconds() / 3600
    except Exception:
        return None


class Job:
    """Runs the refresh script once at a time and keeps its output for the page."""
    def __init__(self, script, extra):
        self.script, self.extra = script, extra
        self.lock = threading.Lock()
        self.running = False
        self.ok = True
        self.error = ''
        self.log = []

    def start(self):
        with self.lock:
            if self.running:
                return False
            if not self.script:
                self.ok, self.error, self.log = False, 'Refresh script not found in this folder.', []
                return False
            self.running, self.ok, self.error, self.log = True, True, '', []
        threading.Thread(target=self._run, daemon=True).start()
        return True

    def _run(self):
        try:
            p = subprocess.Popen([sys.executable, self.script, '--no-open'] + list(self.extra),
                                 cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, encoding='utf-8', errors='replace', bufsize=1, **NOWIN)
            for line in p.stdout:
                line = line.rstrip()
                if line:
                    self.log.append(line)
                    del self.log[:-200]
                    print('   ' + line)
            code = p.wait()
            if code == 2:
                self.ok, self.error = False, 'Salesforce access is incomplete. See the report written in this folder.'
            elif code != 0:
                self.ok, self.error = False, 'The refresh ended with an error. The previous data was kept.'
        except Exception as e:
            self.ok, self.error = False, str(e)
        finally:
            self.running = False

    def run_blocking(self):
        self.start()
        while self.running:
            time.sleep(0.3)
        return self.ok


def serve(page, job, token):
    page_dir, page_name = os.path.dirname(page), os.path.basename(page)

    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=page_dir, **k)

        def _auth(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            return secrets.compare_digest((q.get('k') or [''])[0], token)

        def _json(self, obj, code=200):
            b = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(b)))
            self.end_headers()
            self.wfile.write(b)

        def do_POST(self):
            if not self._auth():
                return self._json({'error': 'forbidden'}, 403)
            if urllib.parse.urlparse(self.path).path == '/api/refresh':
                started = job.start()
                return self._json({'started': started, 'running': job.running})
            self._json({'error': 'not found'}, 404)

        def do_GET(self):
            path = urllib.parse.urlparse(self.path).path
            if not self._auth():
                return self._json({'error': 'forbidden'}, 403)
            if path == '/api/status':
                return self._json({'running': job.running, 'ok': job.ok,
                                   'error': job.error, 'log': job.log[-12:]})
            if path in ('/', '/' + page_name):
                try:
                    html = open(page, encoding='utf-8').read()
                except OSError:
                    return self._json({'error': 'dashboard not found'}, 404)
                html = html.replace('</body>', INJECT + '</body>', 1) if '</body>' in html else html + INJECT
                b = html.encode('utf-8')
                self.send_response(200)
                self.send_header('Content-Type', 'text/html; charset=utf-8')
                self.send_header('Cache-Control', 'no-store')
                self.send_header('Content-Length', str(len(b)))
                self.end_headers()
                self.wfile.write(b)
                return
            self._json({'error': 'not found'}, 404)

        def handle_one_request(self):
            self.server.last_seen = time.time()
            return super().handle_one_request()

        def log_message(self, *a):
            pass

    class S(socketserver.ThreadingTCPServer):
        allow_reuse_address = True
        daemon_threads = True

    srv = S(('127.0.0.1', 0), H)
    srv.last_seen = time.time()
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def open_window(url, browser, title):
    if not browser:
        info('No Chromium browser found: opening in the default browser.')
        webbrowser.open(url)
        return None
    profile = os.path.join(HERE, '.sei_app_profile')
    args = [browser, f'--app={url}', f'--user-data-dir={profile}', '--window-size=1440,920',
            '--no-first-run', '--no-default-browser-check', f'--class={title.replace(" ", "")}']
    ico = os.path.join(HERE, 'icon.png')
    if os.path.exists(ico):
        args.append(f'--app-icon={ico}')
    try:
        p = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **NOWIN)
        ok(f'{title} is open in its own window.')
        return p
    except Exception as e:
        info(f'Could not open in app mode ({e}); using the default browser.')
        webbrowser.open(url)
        return None


def main():
    ap = argparse.ArgumentParser(description='Sales Engineering Insights · desktop app (local)')
    ap.add_argument('--refresh', action='store_true')
    ap.add_argument('--no-refresh', action='store_true')
    ap.add_argument('--max-age', type=float, default=12)
    ap.add_argument('--browser', default='auto', choices=['auto', 'chrome', 'edge', 'chromium', 'default'])
    ap.add_argument('--no-server', action='store_true', help='open the file directly, without the local server')
    ap.add_argument('--every', type=float, default=0, metavar='H',
                    help='while the app is open, refresh every H hours (0 = off)')
    a, extra = ap.parse_known_args()

    print(f'Sales Engineering Insights · desktop app v{VERSION} ({platform.system()})\n')
    page, script, title = find_kit()
    job = Job(script, extra)
    age = data_age_hours(page)

    if a.refresh:
        info('Refreshing before opening…'); job.run_blocking()
    elif a.no_refresh:
        pass
    elif age is None:
        info('The dashboard has no data yet.'); job.run_blocking()
    elif age > a.max_age:
        info(f'Data is {age:.0f} hours old (limit {a.max_age:.0f}).'); job.run_blocking()
    else:
        ok(f'Data is {age:.0f} hour(s) old; no refresh needed.')

    if a.no_server:
        open_window('file://' + os.path.abspath(page).replace('\\', '/'), find_browser(a.browser), title)
        return

    token = secrets.token_urlsafe(18)
    try:
        srv, port = serve(page, job, token)
    except OSError as e:
        info(f'Could not start the local server ({e}); opening the file directly.')
        open_window('file://' + os.path.abspath(page).replace('\\', '/'), find_browser(a.browser), title)
        return

    if a.every > 0:
        def loop():
            while True:
                time.sleep(max(0.1, a.every) * 3600)
                if not job.running:
                    info(f'Scheduled refresh ({a.every:g}h).')
                    job.start()
        threading.Thread(target=loop, daemon=True).start()
        ok(f'Automatic refresh every {a.every:g} hour(s) while this window is open.')

    url = f'http://127.0.0.1:{port}/?k={token}'
    ok(f'Local server on 127.0.0.1:{port} (this machine only).')
    info('The "Refresh data" button in the dashboard now refreshes for real.')
    info(f'If the window does not open, paste this into a browser: {url}')
    # confirma que o servidor responde antes de abrir a janela
    for _ in range(40):
        try:
            with socket.create_connection(('127.0.0.1', port), 0.25):
                break
        except OSError:
            time.sleep(0.1)

    open_window(url, find_browser(a.browser), title)
    print('\nKeep this window open while you use the app. Press Ctrl+C to close it.\n')
    # Browsers usually return the process immediately (the window lands in an instance that is
    # already running), so the server stays up while the page uses it and closes after 2h idle.
    try:
        while True:
            time.sleep(5)
            if time.time() - srv.last_seen > 7200:
                info('Two hours without use: closing the local server.')
                break
    except KeyboardInterrupt:
        pass
    finally:
        srv.shutdown()


if __name__ == '__main__':
    main()
