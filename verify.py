#!/usr/bin/env python3
"""Confere os pré-requisitos da máquina: Python, Salesforce CLI e login.

Não executa consultas e não lê dados: só verifica se as ferramentas estão instaladas
e se existe uma sessão ativa no Salesforce CLI.

Uso:  python verify.py            (usa o alias do config.json, se existir)
      python verify.py --alias minhaorg
"""
import argparse, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
WIN = sys.platform.startswith('win')
ok_, ko = ('[ok]  ', '[!!]  ') if WIN else ('\033[32m✓\033[0m  ', '\033[31m✗\033[0m  ')


def cfg(key, default=None):
    for p in (os.path.join(ROOT, 'config.json'), os.path.join(ROOT, 'config.example.json')):
        if os.path.exists(p):
            try:
                v = json.load(open(p, encoding='utf-8')).get(key)
                if v and 'SUA-ORG' not in str(v):
                    return v
            except Exception:
                pass
    return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--alias', default=cfg('alias', 'minhaorg'))
    a = ap.parse_args()
    print('Sales Engineering Insights · verificação de pré-requisitos\n')
    problems = []

    v = sys.version_info
    if v >= (3, 9):
        print(f'{ok_}Python {v.major}.{v.minor}.{v.micro}')
    else:
        print(f'{ko}Python {v.major}.{v.minor}: é preciso 3.9 ou mais novo')
        problems.append('python')

    sf = shutil.which('sf') or shutil.which('sf.cmd')
    if sf:
        try:
            out = subprocess.run([sf, '--version'], capture_output=True, text=True, timeout=120).stdout.strip()
        except Exception:
            out = ''
        print(f'{ok_}Salesforce CLI {out.splitlines()[0] if out else ""}'.rstrip())
    else:
        print(f'{ko}Salesforce CLI não encontrado no PATH')
        problems.append('cli')

    if sf:
        try:
            r = subprocess.run([sf, 'org', 'display', '--target-org', a.alias, '--json'],
                               capture_output=True, text=True, timeout=120)
            j = json.loads(r.stdout[r.stdout.index('{'):]) if '{' in r.stdout else {}
            if j.get('status') == 0:
                print(f"{ok_}Login ativo como {(j.get('result') or {}).get('username')} (alias {a.alias})")
            else:
                print(f'{ko}Sem login no alias "{a.alias}"')
                problems.append('login')
        except Exception:
            print(f'{ko}Não foi possível conferir o login')
            problems.append('login')

    kit = any(os.path.exists(os.path.join(ROOT, f)) for f in
              ('se_insights.html', 'brazil_se_insights.html'))
    print((ok_ + 'Painel encontrado na pasta') if kit else
          (ko + 'Painel não encontrado: copie o kit interno para esta pasta'))
    if not kit:
        problems.append('kit')

    print()
    if not problems:
        print('Tudo pronto. Abra o painel com o atalho da pasta app.')
        return 0
    guia = {'python': 'instale o Python 3.9+ (INSTALL.md)',
            'cli': 'rode o instalador do seu sistema',
            'login': 'rode o instalador do seu sistema ou "sf org login web"',
            'kit': 'peça o kit interno ao time de SE'}
    print('Pendências:')
    for p in problems:
        print('  - ' + guia[p])
    return 1


if __name__ == '__main__':
    sys.exit(main())
