#!/usr/bin/env bash
# Instala a skill em ~/.claude/skills/filmcraft. Se já houver uma, guarda uma cópia antes.
set -euo pipefail
origem="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/filmcraft"
destino="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/filmcraft"
if [ -e "$destino" ]; then
    copia="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/filmcraft-antiga-$(date +%Y%m%d-%H%M%S)"
    mv "$destino" "$copia"
    echo "A versão anterior foi guardada em $copia"
fi
mkdir -p "$(dirname "$destino")"
cp -r "$origem" "$destino"
echo "Skill instalada em $destino"
flatpak info ai.storyteller.filmcraft >/dev/null 2>&1 || echo "Aviso: não achei o FilmCraft em Flatpak. Veja https://getartcraft.com/apps/filmcraft"
