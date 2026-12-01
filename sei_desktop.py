#!/usr/bin/env python3
"""Sales Engineering Insights - app de desktop (uso local).

Abre o painel numa janela própria, como um aplicativo, em vez de uma aba do navegador.
Antes de abrir, atualiza os dados se eles estiverem velhos. Não instala nada e não publica
nada: usa o navegador que já existe na máquina e os scripts que estão nesta pasta.

Uso:
    python sei_desktop.py                 # abre; atualiza se os dados passarem de 12 horas
    python sei_desktop.py --refresh       # força a atualização antes de abrir
    python sei_desktop.py --no-refresh    # abre direto, sem olhar a idade dos dados
    python sei_desktop.py --max-age 4     # considera velho a partir de 4 horas
    python sei_desktop.py --browser edge  # chrome | edge | chromium | default
Opções a mais são repassadas ao script de atualização (ex.: --workers 6, --check, --login).
"""
import argparse, json, os, platform, shutil, subprocess, sys, time, webbrowser
import datetime as dt

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

VERSION = '1.1.3'
HERE = os.path.dirname(os.path.abspath(__file__))
WIN, MAC = sys.platform.startswith('win'), sys.platform == 'darwin'

# (painel, script de atualização, nome na janela) - a pasta diz qual kit está instalado
KITS = [
    ('se_insights.html', 'SEI_Lite_version.py', 'Sales Engineering Insights'),
    ('brazil_se_insights.html', 'bsei_refresh.py', 'Brazil Sales Engineering Insights'),
]

CHROMIUM = {
    'chrome': {
        'win': [r'C:\Program Files\Google\Chrome\Application\chrome.exe',
                r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'],
        'mac': ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'],
        'lin': ['google-chrome', 'google-chrome-stable'],
    },
    'edge': {
        'win': [r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
                r'C:\Program Files\Microsoft\Edge\Application\msedge.exe'],
        'mac': ['/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'],
        'lin': ['microsoft-edge', 'microsoft-edge-stable'],
    },
    'chromium': {
        'win': [r'C:\Program Files\Chromium\Application\chrome.exe'],
        'mac': ['/Applications/Chromium.app/Contents/MacOS/Chromium'],
        'lin': ['chromium', 'chromium-browser'],
    },
}


def info(m): print('• ' + m)
def ok(m): print('\033[32m✓\033[0m ' + m if not WIN else '✓ ' + m)
def fail(m):
    print(('\033[31m✗\033[0m ' if not WIN else '✗ ') + m)
    sys.exit(1)


def find_kit():
    for page, script, title in KITS:
        p = os.path.join(HERE, page)
        if os.path.exists(p):
            s = os.path.join(HERE, script)
            return p, (s if os.path.exists(s) else None), title
    fail('Painel não encontrado nesta pasta. Coloque este arquivo junto do se_insights.html '
         'ou do brazil_se_insights.html.')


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
    """Idade dos dados embutidos no painel (campo refreshedAt), em horas."""
    try:
        t = open(page, encoding='utf-8').read()
        a = t.index('let D=') + 6
        b = t.index(';D.source=D.source', a)
        d = json.loads(t[a:b])
        if d.get('empty'):
            return None
        stamp = d.get('refreshedAt') or d.get('today')
        if not stamp:
            return None
        when = dt.datetime.fromisoformat(stamp) if len(stamp) > 10 else dt.datetime.fromisoformat(stamp + 'T00:00')
        return (dt.datetime.now() - when).total_seconds() / 3600
    except Exception:
        return None


def refresh(script, extra):
    if not script:
        info('Script de atualização não encontrado nesta pasta; abrindo com os dados atuais.')
        return
    info('Atualizando os dados do Salesforce…')
    p = subprocess.run([sys.executable, script, '--no-open'] + list(extra), cwd=HERE)
    if p.returncode == 2:
        fail('A atualização parou por falta de acesso ao Salesforce. Veja o relatório gerado nesta pasta.')
    if p.returncode != 0:
        info('A atualização falhou; abrindo com os dados anteriores.')


def open_app(page, browser, title):
    url = 'file://' + os.path.abspath(page).replace('\\', '/')
    if not browser:
        info('Nenhum navegador Chromium encontrado: abrindo no navegador padrão.')
        webbrowser.open(url)
        return
    profile = os.path.join(HERE, '.sei_app_profile')
    args = [browser, f'--app={url}', f'--user-data-dir={profile}',
            '--window-size=1440,920', '--no-first-run', '--no-default-browser-check',
            f'--class={title.replace(" ", "")}']
    try:
        if WIN:
            subprocess.Popen(args, creationflags=0x00000008)  # DETACHED_PROCESS
        else:
            subprocess.Popen(args, start_new_session=True,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        ok(f'{title} aberto em janela própria.')
    except Exception as e:
        info(f'Não consegui abrir em modo aplicativo ({e}); usando o navegador padrão.')
        webbrowser.open(url)


def main():
    ap = argparse.ArgumentParser(description='Sales Engineering Insights · app de desktop (local)')
    ap.add_argument('--refresh', action='store_true', help='atualiza antes de abrir')
    ap.add_argument('--no-refresh', action='store_true', help='abre sem atualizar')
    ap.add_argument('--max-age', type=float, default=12, help='horas a partir das quais os dados são considerados velhos (padrão: 12)')
    ap.add_argument('--browser', default='auto', choices=['auto', 'chrome', 'edge', 'chromium', 'default'])
    a, extra = ap.parse_known_args()

    print(f'Sales Engineering Insights · app de desktop v{VERSION} ({platform.system()})\n')
    page, script, title = find_kit()
    age = data_age_hours(page)

    if a.refresh:
        refresh(script, extra)
    elif a.no_refresh:
        pass
    elif age is None:
        info('O painel ainda não tem dados.')
        refresh(script, extra)
    elif age > a.max_age:
        info(f'Dados com {age:.0f} horas (limite: {a.max_age:.0f}).')
        refresh(script, extra)
    else:
        ok(f'Dados de {age:.0f} hora(s) atrás; sem precisar atualizar.')

    open_app(page, find_browser(a.browser), title)


if __name__ == '__main__':
    main()
