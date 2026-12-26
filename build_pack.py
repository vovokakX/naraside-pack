"""Собирает NaraSide-Craft.mrpack и NaraSide-Craft-mods.zip (установщик) из ../release-season2/client/mods.
Чужие моды в архивы не кладём: их берут с Modrinth по ссылкам с проверкой хеша. Внутри лежат только свои."""
import hashlib, json, os, re, shutil, sys, urllib.parse, urllib.request, zipfile
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'release-season2', 'client', 'mods')
PACK_VERSION, MC, FORGE = '2.0.15', '1.20.1', '47.4.28'
OWN = ('naraside-', 'narasidepacks-', 'narasideupdater-')
RELEASE = f'https://github.com/vovokakX/naraside-pack/releases/download/v{PACK_VERSION}/'
H = {'User-Agent': 'naraside-pack-tool/1.0', 'Content-Type': 'application/json'}

def api(path, body=None):
    d = json.dumps(body).encode() if body is not None else None
    return json.load(urllib.request.urlopen(urllib.request.Request('https://api.modrinth.com/v2/' + path, d, H)))

# чего в клиентских файлах быть не должно: список лежит вне репозитория, он публичный
_words = [w for w in open(os.path.join(HERE, '..', 'pack_forbidden.txt'), encoding='utf-8').read().split('\n') if w.strip()]
assert _words, 'pack_forbidden.txt пуст'
_old = {'62d5311217115735b3ce202181edc412b36cd626'}      # sha1 файлов, которые уже вышли раньше в том же виде: их не проверяем
for _f in os.listdir(SRC):
    assert not [w for w in _words if w in _f], _f
    if _f.startswith('naraside-') and _f.endswith('.jar'):
        with zipfile.ZipFile(os.path.join(SRC, _f)) as _z:
            for _n in _z.namelist():
                _b = _z.read(_n)
                if hashlib.sha1(_b).hexdigest() in _old: continue
                _bad = [w for w in _words if w in _n or w.encode() in _b]
                assert not _bad, (_f, _n, _bad)
sha = {hashlib.sha1(open(os.path.join(SRC, f), 'rb').read()).hexdigest(): f for f in sorted(os.listdir(SRC)) if f.endswith('.jar')}
own = [f for f in sha.values() if f.startswith(OWN)]
vers = api('version_files', {'hashes': list(sha), 'algorithm': 'sha1'})
missing = [f for h, f in sha.items() if h not in vers and f not in own]
assert len(own) == len(OWN) and not missing, (own, missing)
proj = {p['id']: p for p in api('projects?ids=' + urllib.parse.quote(json.dumps(list({v['project_id'] for v in vers.values()}))))}

files, simple, credits = [], [], []
for h, v in vers.items():
    f = next(x for x in v['files'] if x['hashes']['sha1'] == h)
    p = proj[v['project_id']]
    files.append({'path': 'mods/' + f['filename'], 'hashes': {'sha1': h, 'sha512': f['hashes']['sha512']},
                  'env': {'client': 'required', 'server': 'optional'}, 'downloads': [f['url']], 'fileSize': f['size']})
    simple.append({'file': f['filename'], 'url': f['url'], 'sha1': h})
    credits.append(f"- {p['title']} — {f['filename']} — лицензия {p['license']['id'].replace('LicenseRef-', '')} — https://modrinth.com/mod/{p['slug']}")
files.sort(key=lambda x: x['path'].lower()); simple.sort(key=lambda x: x['file'].lower()); credits.sort(key=str.lower)

packs = [urllib.parse.unquote(u) for u in re.findall(r'new Pack\("([^"]+)"', open(os.path.join(HERE, '..', 'narasidepacks/src/main/java/net/naraside/packs/Packs.java'), encoding='utf-8').read())]
credits_txt = (f'Сборка NaraSide Craft {PACK_VERSION}\nMinecraft {MC}, Forge {FORGE}\n\nСторонние моды принадлежат своим авторам и скачиваются с Modrinth:\n' + '\n'.join(credits)
               + '\n\nРесурспаки (скачивает с Modrinth мод NaraSide Packs):\n' + '\n'.join('- ' + p[:-4] for p in packs) + '\n\nNaraSide, NaraSide Packs и NaraSide Updater — моды сервера NaraSide.\n')
index = {'formatVersion': 1, 'game': 'minecraft', 'versionId': PACK_VERSION, 'name': 'NaraSide Craft', 'summary': 'Сборка сервера NaraSide Craft, второй сезон.',
         'files': files, 'dependencies': {'minecraft': MC, 'forge': FORGE}}

dist = os.path.join(HERE, 'dist'); shutil.rmtree(dist, ignore_errors=True); os.makedirs(dist)
with zipfile.ZipFile(os.path.join(dist, 'NaraSide-Craft.mrpack'), 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('modrinth.index.json', json.dumps(index, ensure_ascii=False, indent=2))
    for f in own: z.write(os.path.join(SRC, f), 'overrides/mods/' + f)
    z.writestr('overrides/NaraSide-CREDITS.txt', credits_txt)
howto = f"""NaraSide Craft {PACK_VERSION} — TLauncher и обычный лаунчер (Windows)

1. Поставь Forge {FORGE} для Minecraft {MC}: https://files.minecraftforge.net/net/minecraftforge/forge/index_1.20.1.html
   (в TLauncher выбери в списке версию «Forge 1.20.1»), запусти игру один раз и закрой.
2. Распакуй этот архив целиком и запусти УСТАНОВИТЬ.bat. Он скачает моды с Modrinth в папку .minecraft\\mods.
   Старая папка mods не удаляется, а переименовывается в mods-old-...
3. Выдели игре 4-6 ГБ памяти, запусти Forge 1.20.1 и заходи: narasidecraft.play.ski

Игра стоит в другой папке? Открой install.ps1 и впиши её путь в первую строку.
"""
crlf = lambda s: s.replace('\n', '\r\n')
with zipfile.ZipFile(os.path.join(dist, 'NaraSide-Craft-mods.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for f in own: z.write(os.path.join(SRC, f), 'mods/' + f)
    z.writestr('mods.json', json.dumps(simple, ensure_ascii=False, indent=1))
    z.writestr('install.ps1', b'\xef\xbb\xbf' + crlf(open(os.path.join(HERE, 'install.ps1'), encoding='utf-8').read()).encode())   # BOM нужен PowerShell 5
    z.writestr('УСТАНОВИТЬ.bat', crlf('@echo off\npowershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"\npause\n'))
    z.writestr('КАК УСТАНОВИТЬ.txt', b'\xef\xbb\xbf' + crlf(howto).encode())
    z.writestr('CREDITS.txt', b'\xef\xbb\xbf' + crlf(credits_txt).encode())
open(os.path.join(HERE, 'CREDITS.md'), 'w', encoding='utf-8').write(credits_txt)
# список для NaraSide Updater: игра игроков сверяется с ним при запуске. Без него и своих jar в релизе автообновление не сработает
sha256 = lambda f: hashlib.sha256(open(os.path.join(SRC, f), 'rb').read()).hexdigest()
disk = {h: f for h, f in sha.items()}
lines = [PACK_VERSION] + [f"{sha256(disk[x['sha1']])}\t{x['url']}\t{x['file']}" for x in simple]
for f in own:
    shutil.copy(os.path.join(SRC, f), dist)
    lines.append(f'{sha256(f)}\t{RELEASE}{f}\t{f}')
open(os.path.join(dist, 'naraside-pack.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
print(len(files), 'модов с Modrinth, свои:', own, 'ресурспаков:', len(packs))
for n in os.listdir(dist): print(n, os.path.getsize(os.path.join(dist, n)))
