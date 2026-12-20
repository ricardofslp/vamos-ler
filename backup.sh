#!/bin/sh
# guarda o trabalho de gravação no GitHub (ramo kore-wip do vamos-ler), sem a chave
set -e
B=/home/claude/kore-backup
cp /home/claude/kore/ler-index.html /home/claude/kore/*.py /home/claude/kore/*.json /home/claude/kore/*.sh "$B"/ 2>/dev/null || true
cd "$B"; git add -A
git -c user.name="ricardofslp" -c user.email="ricardofslp@users.noreply.github.com" commit -q -m "Back up Kore voice recording progress" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || true
git push -q -u origin kore-wip
