"""Собирает NaraSide-Craft.mrpack и NaraSide-Craft-mods.zip.
Сторонние моды — по ссылкам Modrinth (в mrpack) и скачанные с проверкой хеша (в zip).
Свои моды берутся из ../narasidecraft/build/libs."""
import hashlib, json, os, re, shutil, sys, urllib.request, zipfile
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
U = {'User-Agent': 'naraside-pack-builder/1.0'}
PACK_VERSION = '1.0.3'
MC, FORGE = '1.20.1', '47.4.28'
# (slug Modrinth, точное имя файла версии)
MODS = [
    ('hex-casting', 'hexcasting-forge-1.20.1-0.11.4.jar'),
    ('patchouli', 'Patchouli-1.20.1-85-FORGE.jar'),
    ('paucal', 'paucal-0.6.0+1.20.1-forge.jar'),
    ('caelus', 'caelus-forge-3.2.0+1.20.1.jar'),
    ('inline', 'inline-forge-1.20.1-1.2.2.jar'),
    ('cloth-config', 'cloth-config-11.1.136-forge.jar'),
    ('playeranimator', 'player-animation-lib-forge-1.0.2-rc1+1.20.jar'),
    ('bendy-lib', 'bendy-lib-forge-4.0.0.jar'),
    ('kotlin-for-forge', 'kotlinforforge-4.11.0-all.jar'),
    # аддоны Hex Casting и прочее (с 1.0.1)
    ('hexal', 'hexal-forge-1.20.1-0.3.1.jar'),
    ('moreiotas', 'moreiotas-forge-1.20.1-0.1.2.jar'),
    ('hexflow', 'hexFlow-forge-1.20.1-0.7.0.jar'),
    ('hextweaks', 'hextweaks-5.3.3.jar'),
    ('architectury-api', 'architectury-9.2.14-forge.jar'),
    ('farmers-delight', 'FarmersDelight-1.20.1-1.3.4.jar'),
    ('geckolib', 'geckolib-forge-1.20.1-4.8.6.jar'),
]
# Серверные моды (narasideadmin, narasideauth, narasidedims, narasideguard, Chunky) в сборку игроков НЕ входят.
# свои моды: (собранный jar, имя в сборке — с версией сборки, чтобы автообновление видело новую версию)
OWN_SRC = [(os.path.join(HERE, '..', 'narasidecraft-public', 'build', 'libs', 'narasidecraft-1.0.0-public.jar'), 'narasidecraft-public-{v}.jar'),
           (os.path.join(HERE, '..', 'narasidetab', 'build', 'libs', 'narasidetab-1.0.0.jar'), 'narasidetab-{v}.jar')]
REPO = 'vovokakX/naraside-pack'
def prefix(fname):  # «hexal-forge-1.20.1-0.3.1.jar» -> «hexal-forge-»
    m = re.match(r'(.*?-)\d', fname)
    return m.group(1) if m else fname

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=U)).read()

files, credits, manifest = [], [], []
cache = os.path.join(HERE, 'cache'); os.makedirs(cache, exist_ok=True)
for slug, fname in MODS:
    proj = json.loads(get(f'https://api.modrinth.com/v2/project/{slug}'))
    vers = json.loads(get(f'https://api.modrinth.com/v2/project/{slug}/version'))
    f = next(x for v in vers for x in v['files'] if x['filename'] == fname)
    path = os.path.join(cache, fname)
    if not os.path.exists(path) or hashlib.sha1(open(path, 'rb').read()).hexdigest() != f['hashes']['sha1']:
        data = get(f['url'])
        assert hashlib.sha1(data).hexdigest() == f['hashes']['sha1'], fname
        open(path, 'wb').write(data)
    files.append({'path': 'mods/' + fname, 'hashes': {'sha1': f['hashes']['sha1'], 'sha512': f['hashes']['sha512']},
                  'env': {'client': 'required', 'server': 'required'}, 'downloads': [f['url']], 'fileSize': f['size']})
    manifest.append({'file': fname, 'prefix': prefix(fname), 'url': f['url'], 'sha1': f['hashes']['sha1'], 'size': f['size']})
    credits.append(f"- {proj['title']} — {fname} — лицензия {proj['license']['id']} — https://modrinth.com/mod/{proj['slug']}")
    print('ok', fname)

index = {'formatVersion': 1, 'game': 'minecraft', 'versionId': PACK_VERSION, 'name': 'NaraSide Craft',
         'summary': 'Сборка сервера NaraSide Craft: магия Hex Casting с аддонами и NaraSide Craft.',
         'files': files, 'dependencies': {'minecraft': MC, 'forge': FORGE}}
dist = os.path.join(HERE, 'dist'); shutil.rmtree(dist, ignore_errors=True); os.makedirs(dist)
OWN = []
for src, name in OWN_SRC:
    name = name.format(v=PACK_VERSION); dst = os.path.join(dist, name); shutil.copy(src, dst); OWN.append(dst)
    data = open(dst, 'rb').read()
    manifest.append({'file': name, 'prefix': name.split('-')[0] + '-', 'sha1': hashlib.sha1(data).hexdigest(), 'size': len(data),
                     'url': f'https://github.com/{REPO}/releases/download/v{PACK_VERSION}/{name}'})
json.dump({'version': PACK_VERSION, 'mods': manifest}, open(os.path.join(dist, 'naraside-pack.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
credits_txt = ('Сборка NaraSide Craft ' + PACK_VERSION + f'\nMinecraft {MC}, Forge {FORGE}\n\nСторонние моды (принадлежат своим авторам, распространяются по их лицензиям):\n'
               + '\n'.join(credits) + '\n\nNaraSide Craft — мод сервера NaraSide.\n'
               '«Дженни» в новогоднем ивенте — по модели "jenny" от sharkdark10161 (Sketchfab, CC BY 4.0), переработано.\n')
with zipfile.ZipFile(os.path.join(dist, 'NaraSide-Craft.mrpack'), 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('modrinth.index.json', json.dumps(index, ensure_ascii=False, indent=2))
    for p in OWN: z.write(p, 'overrides/mods/' + os.path.basename(p))
    z.writestr('overrides/NaraSide-CREDITS.txt', credits_txt)
howto = f"""NaraSide Craft {PACK_VERSION} — ручная установка (TLauncher и обычный лаунчер)

1. Установи Forge {FORGE} для Minecraft {MC}: https://files.minecraftforge.net/net/minecraftforge/forge/index_1.20.1.html
   (в TLauncher просто выбери версию «Forge 1.20.1» в списке).
2. Запусти игру один раз с Forge и закрой.
3. Скопируй ВСЕ файлы из папки mods этого архива в папку .minecraft/mods
   (Win+R → %appdata%\\.minecraft\\mods). Старые версии этих модов удали.
4. Запусти Forge 1.20.1 и заходи на сервер.
"""
with zipfile.ZipFile(os.path.join(dist, 'NaraSide-Craft-mods.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for slug, fname in MODS: z.write(os.path.join(cache, fname), 'mods/' + fname)
    for p in OWN: z.write(p, 'mods/' + os.path.basename(p))
    z.writestr('КАК УСТАНОВИТЬ.txt', howto)
    z.writestr('CREDITS.txt', credits_txt)
open(os.path.join(HERE, 'CREDITS.md'), 'w', encoding='utf-8').write(credits_txt)
for n in os.listdir(dist): print(n, os.path.getsize(os.path.join(dist, n)))
