"""
Verificador Diário (1x a cada 24h) da melhor build atual da comunidade no Path of Exile 2.
Consulta guias públicos ao vivo em maxroll.gg/poe2/build-guides, extrai classe/ascendência/skills
e persiste em cache_daily_meta.json para comparação automática com a build local do jogador.
"""

from __future__ import annotations

import json
import re
import threading
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DAILY_META_CACHE = Path(__file__).resolve().parent / "cache_daily_meta.json"
TTL_SECONDS = 24 * 3600  # 24 horas

CLASS_KEYWORDS: dict[str, tuple[str, ...]] = {
    "Shadow": ("infiltrator", "assassin", "shadow", "dagger", "trap", "flicker"),
    "Ranger": ("deadeye", "pathfinder", "ranger", "bow", "ice-shot", "lightning-arrow", "poisonburst"),
    "Monk": ("invoker", "chayula", "monk", "ice-strike", "tempest-flurry"),
    "Sorceress": ("stormweaver", "chronomancer", "sorceress", "spark", "comet"),
    "Mercenary": ("witchhunter", "gemling", "tactician", "mercenary", "crossbow", "bolts"),
    "Warrior": ("titan", "warbringer", "kitava", "warrior", "slam", "shield-wall", "stampede", "totem"),
    "Witch": ("infernalist", "blood-mage", "lich", "witch", "minion", "arsonist"),
    "Huntress": ("amazon", "ritualist", "huntress", "spear", "thorns"),
    "Duelist": ("duelist", "gladiator", "master-at-arms", "eviscerate", "sword"),
    "Druid": ("druid", "shaman", "oracle", "varashta", "spirit-walker"),
}

_SYNC_LOCK = threading.Lock()


def _utc_iso(ts: float) -> str:
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def _infer_class_from_slug(slug: str) -> str:
    low = slug.lower()
    for cls, kws in CLASS_KEYWORDS.items():
        if any(kw in low for kw in kws):
            return cls
    return "Geral"


def _prettify_slug(slug: str) -> str:
    clean = re.sub(r"-(?:endgame-)?build-guide$", "", slug)
    clean = re.sub(r"-leveling-guide$", " (Leveling)", clean)
    return " ".join(w.capitalize() for w in clean.split("-") if w)


def fetch_live_community_guides() -> list[dict[str, Any]]:
    """Busca a lista atual de guias meta do PoE 2 em maxroll.gg/poe2/build-guides."""
    url = "https://maxroll.gg/poe2/build-guides"
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) PoE2BuildAdvisor/1.0",
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        html = resp.read(750_000).decode("utf-8", errors="replace")

    raw_slugs = re.findall(r'(?:https://maxroll\.gg)?/poe2/build-guides/([a-z0-9-]+)', html)
    seen: set[str] = set()
    guides: list[dict[str, Any]] = []
    for slug in raw_slugs:
        if slug in seen or len(slug) < 6:
            continue
        seen.add(slug)
        guides.append(
            {
                "slug": slug,
                "title": _prettify_slug(slug),
                "className": _infer_class_from_slug(slug),
                "url": f"https://maxroll.gg/poe2/build-guides/{slug}",
                "source": "Maxroll PoE2",
            }
        )
    return guides


def load_daily_meta_cache() -> dict[str, Any] | None:
    if not DAILY_META_CACHE.exists():
        return None
    try:
        return json.loads(DAILY_META_CACHE.read_text(encoding="utf-8"))
    except Exception:
        return None


def get_daily_meta(force_refresh: bool = False) -> dict[str, Any]:
    """
    Retorna o resumo diário da comunidade. Atualiza automaticamente se ainda não
    verificou hoje (>= 24h) ou se force_refresh=True.
    """
    now = time.time()
    cached = load_daily_meta_cache()
    if not force_refresh and cached and (now - float(cached.get("lastCheckedTs", 0))) < TTL_SECONDS:
        return cached

    with _SYNC_LOCK:
        # Re-checar após adquirir lock
        cached = load_daily_meta_cache()
        if not force_refresh and cached and (time.time() - float(cached.get("lastCheckedTs", 0))) < TTL_SECONDS:
            return cached

        try:
            guides = fetch_live_community_guides()
            payload = {
                "ok": True,
                "lastCheckedTs": now,
                "lastCheckedIso": _utc_iso(now),
                "nextCheckTs": now + TTL_SECONDS,
                "nextCheckIso": _utc_iso(now + TTL_SECONDS),
                "source": "maxroll.gg/poe2/build-guides",
                "guidesCount": len(guides),
                "guides": guides,
                "error": None,
            }
            tmp = DAILY_META_CACHE.with_suffix(".tmp")
            tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            tmp.replace(DAILY_META_CACHE)
            return payload
        except Exception as exc:
            if cached:
                cached["lastRefreshError"] = str(exc)
                return cached
            return {
                "ok": False,
                "lastCheckedTs": 0,
                "lastCheckedIso": "Nunca verificado",
                "nextCheckTs": now + 3600,
                "source": "maxroll.gg/poe2/build-guides",
                "guidesCount": 0,
                "guides": [],
                "error": str(exc),
            }


def match_daily_guides_for_build(daily_data: dict[str, Any], build: dict[str, Any] | None) -> dict[str, Any]:
    """Filtra e ranqueia os guias ao vivo da comunidade para a classe/skills da build atual."""
    guides = daily_data.get("guides") or []
    cls = (build or {}).get("className", "")
    asc = (build or {}).get("ascendancy", "")
    main_sk = ((build or {}).get("mainSkill") or "").lower()

    scored: list[tuple[int, dict[str, Any]]] = []
    for g in guides:
        s = 0
        title_low = g.get("title", "").lower()
        slug_low = g.get("slug", "").lower()
        if cls and g.get("className", "").lower() == cls.lower():
            s += 50
        if asc and asc.lower() in slug_low:
            s += 30
        if main_sk and any(tok in slug_low for tok in main_sk.split() if len(tok) >= 4):
            s += 25
        if "leveling" in title_low and int((build or {}).get("level") or 1) < 50:
            s += 10
        scored.append((s, g))

    scored.sort(key=lambda x: x[0], reverse=True)
    relevant = [g for s, g in scored if s > 0][:8]
    if not relevant:
        relevant = guides[:8]

    return {
        "lastCheckedIso": daily_data.get("lastCheckedIso"),
        "lastCheckedTs": daily_data.get("lastCheckedTs", 0),
        "guidesCount": daily_data.get("guidesCount", len(guides)),
        "source": daily_data.get("source", "maxroll.gg/poe2/build-guides"),
        "bestCommunityGuide": relevant[0] if relevant else None,
        "recommendedForYou": relevant,
    }


def start_daily_meta_scheduler() -> None:
    """Thread em segundo plano que verifica a melhor build da comunidade a cada 24 horas."""
    def _loop() -> None:
        while True:
            try:
                get_daily_meta(force_refresh=False)
            except Exception:
                pass
            time.sleep(3600)  # acorda a cada 1h e só baixa se >= 24h desde a última checagem

    t = threading.Thread(target=_loop, name="PoE2DailyMetaSync", daemon=True)
    t.start()
