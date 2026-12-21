#!/bin/bash
# Выпуск сборки: bash release.sh 2.0.4 "текст". ТОЛЬКО по команде пользователя.
# Кроме релиза кладёт свои jar и список в ветку cdn (одним коммитом без истории) и тег cdn-<версия>: это зеркала для NaraSide Updater 1.1+
set -e; V=$1; cd "$(dirname "$0")"; G="git -c user.name=vovokakX -c user.email=vovokakX@users.noreply.github.com"
sed -i "s/^PACK_VERSION, MC, FORGE = '[^']*'/PACK_VERSION, MC, FORGE = '$V'/" build_pack.py; python build_pack.py; [ "$(head -1 dist/naraside-pack.txt)" = "$V" ]
T="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git add -A; $G commit -qm "Pack $V" -m "$T"; git push -q
export GIT_INDEX_FILE=.git/cdn-index; rm -f $GIT_INDEX_FILE
for f in dist/naraside-pack.txt dist/*.jar; do git update-index --add --cacheinfo 100644,$(git hash-object -w --no-filters "$f"),$(basename "$f"); done
C=$($G commit-tree $(git write-tree) -m "Mirror $V" -m "$T"); rm -f $GIT_INDEX_FILE; unset GIT_INDEX_FILE
git push -q origin "$C:refs/tags/cdn-$V"
gh release create "v$V" dist/* --title "NaraSide Craft $V" --notes "$2" --latest
git push -qf origin "$C:refs/heads/cdn"; curl -s -A naraside-pack-tool/1.0 https://purge.jsdelivr.net/gh/vovokakX/naraside-pack@cdn/naraside-pack.txt > /dev/null || true
