"""
PoE 2 Build Advisor - Parsers para Path of Building 2 (XML / Código PoB / pobb.in)
e para itens copiados com Ctrl+C diretamente do Path of Exile 2.
"""

from __future__ import annotations

import base64
import os
import re
import subprocess
import time
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path
from typing import Any


WEAPON_CLASSES = {
    "Bows": "Bow",
    "Crossbows": "Crossbow",
    "Quarterstaves": "Quarterstaff",
    "One Hand Maces": "One Hand Mace",
    "Two Hand Maces": "Two Hand Mace",
    "Wands": "Wand",
    "Staves": "Staff",
    "Sceptres": "Sceptre",
    "Spears": "Spear",
    "Flails": "Flail",
    "Claws": "Claw",
    "Daggers": "Dagger",
    "One Hand Swords": "One Hand Sword",
    "Two Hand Swords": "Two Hand Sword",
    "One Hand Axes": "One Hand Axe",
    "Two Hand Axes": "Two Hand Axe",
    "Foci": "Focus",
    "Quivers": "Quiver",
    "Focus": "Antler Focus",
    "Quiver": "Broadhead Quiver",
    "Shield": "Splintered Tower Shield",
    "Buckler": "Leather Buckler",
    "Talismans": "Talisman",
}

# Tabela de fallback para bases de armas do PoE 2 quando o XML do PoB não traz linhas pré-calculadas.
# Formato: (phys_min, phys_max, aps, crit_chance)
WEAPON_BASE_STATS: dict[str, tuple[float, float, float, float]] = {
    "Dagger": (10.0, 24.0, 1.45, 11.0),
    "Claw": (12.0, 28.0, 1.55, 8.5),
    "Bow": (16.0, 36.0, 1.25, 6.5),
    "Crossbow": (22.0, 46.0, 1.60, 5.0),
    "Quarterstaff": (24.0, 48.0, 1.35, 10.0),
    "One Hand Mace": (20.0, 38.0, 1.20, 5.0),
    "Two Hand Mace": (38.0, 72.0, 1.05, 5.0),
    "Spear": (18.0, 36.0, 1.40, 6.5),
    "One Hand Sword": (16.0, 34.0, 1.40, 6.5),
    "Two Hand Sword": (34.0, 66.0, 1.20, 6.5),
    "One Hand Axe": (20.0, 38.0, 1.35, 5.0),
    "Two Hand Axe": (40.0, 74.0, 1.15, 5.0),
    "Flail": (18.0, 36.0, 1.30, 7.0),
    "Talisman": (10.0, 18.0, 1.25, 8.0),
    "Trap": (14.0, 30.0, 1.20, 7.0),
}

# Bases específicas comuns do PoE 2 -> (weaponType, phys_min, phys_max, aps, crit_chance)
WEAPON_SPECIFIC_BASES: dict[str, tuple[str, float, float, float, float]] = {
    # Daggers
    "simple dagger": ("Dagger", 5.0, 13.0, 1.50, 10.0),
    "glass shank": ("Dagger", 6.0, 14.0, 1.50, 10.5),
    "crone knife": ("Dagger", 7.0, 17.0, 1.45, 12.0),
    "skinning knife": ("Dagger", 6.0, 15.0, 1.45, 10.5),
    "stiletto": ("Dagger", 9.0, 22.0, 1.55, 10.0),
    "dirk": ("Dagger", 10.0, 24.0, 1.50, 11.0),
    "kris": ("Dagger", 11.0, 26.0, 1.40, 13.0),
    "moon dagger": ("Dagger", 13.0, 30.0, 1.45, 12.5),
    "cinquedea": ("Dagger", 14.0, 34.0, 1.40, 12.0),
    # Bows
    "crude bow": ("Bow", 9.0, 19.0, 1.25, 5.0),
    "shortbow": ("Bow", 11.0, 23.0, 1.30, 5.0),
    "warden bow": ("Bow", 14.0, 29.0, 1.25, 6.0),
    "recurved bow": ("Bow", 16.0, 34.0, 1.25, 6.5),
    "composite bow": ("Bow", 18.0, 38.0, 1.25, 6.5),
    "dualstring bow": ("Bow", 22.0, 46.0, 1.15, 5.5),
    "zealot bow": ("Bow", 24.0, 50.0, 1.20, 6.5),
    # Crossbows
    "makeshift crossbow": ("Crossbow", 12.0, 24.0, 1.60, 5.0),
    "tense crossbow": ("Crossbow", 16.0, 32.0, 1.60, 5.0),
    "sturdy crossbow": ("Crossbow", 20.0, 40.0, 1.60, 5.0),
    "dyad crossbow": ("Crossbow", 24.0, 48.0, 1.65, 5.5),
    "bombard crossbow": ("Crossbow", 28.0, 56.0, 1.55, 5.0),
    "forlorn crossbow": ("Crossbow", 30.0, 60.0, 1.60, 6.0),
    # Quarterstaves
    "wrapped quarterstaff": ("Quarterstaff", 14.0, 28.0, 1.35, 10.0),
    "long quarterstaff": ("Quarterstaff", 18.0, 36.0, 1.35, 10.0),
    "gothic quarterstaff": ("Quarterstaff", 22.0, 44.0, 1.35, 11.5),
    "crackling quarterstaff": ("Quarterstaff", 20.0, 42.0, 1.40, 10.0),
    "crescent quarterstaff": ("Quarterstaff", 26.0, 52.0, 1.40, 11.0),
    "slicing quarterstaff": ("Quarterstaff", 28.0, 56.0, 1.35, 11.0),
    # Spears
    "hardwood spear": ("Spear", 11.0, 22.0, 1.40, 6.0),
    "ironhead spear": ("Spear", 14.0, 28.0, 1.40, 6.5),
    "hunting spear": ("Spear", 17.0, 34.0, 1.45, 7.0),
    "winged spear": ("Spear", 20.0, 40.0, 1.40, 7.0),
    "forked spear": ("Spear", 22.0, 44.0, 1.40, 7.5),
    # Maces
    "wooden club": ("One Hand Mace", 10.0, 18.0, 1.25, 5.0),
    "smithing hammer": ("One Hand Mace", 14.0, 26.0, 1.20, 5.0),
    "slim mace": ("One Hand Mace", 16.0, 30.0, 1.25, 5.0),
    "spiked club": ("One Hand Mace", 18.0, 34.0, 1.20, 5.5),
    "felled greatclub": ("Two Hand Mace", 24.0, 44.0, 1.05, 5.0),
    "oak greathammer": ("Two Hand Mace", 30.0, 56.0, 1.05, 5.0),
    "forge maul": ("Two Hand Mace", 36.0, 66.0, 1.05, 5.0),
    "cultist greathammer": ("Two Hand Mace", 40.0, 74.0, 1.05, 5.5),
    # Swords / Axes / Flails / Claws / Traps
    "shortsword": ("One Hand Sword", 12.0, 24.0, 1.45, 6.5),
    "broadsword": ("One Hand Sword", 16.0, 32.0, 1.40, 6.5),
    "greatsword": ("Two Hand Sword", 34.0, 66.0, 1.20, 6.5),
    "cleaver": ("One Hand Axe", 16.0, 30.0, 1.35, 5.0),
    "greataxe": ("Two Hand Axe", 38.0, 70.0, 1.15, 5.0),
    "splintered flail": ("Flail", 12.0, 24.0, 1.30, 7.0),
    "chain flail": ("Flail", 18.0, 36.0, 1.30, 7.0),
    "changeling talisman": ("Talisman", 8.0, 13.0, 1.25, 8.0),
    "nettle talisman": ("Talisman", 12.0, 20.0, 1.25, 11.0),
    "cinderbark talisman": ("Talisman", 16.0, 26.0, 1.25, 9.0),
    "basket trap": ("Trap", 12.0, 26.0, 1.20, 7.0),
}

_PROCESS_CACHE: dict[str, Any] = {"ts": -100.0, "running": False}
_PROCESS_CACHE_TTL = 10.0
_CLIENT_LOG_CACHE: dict[str, Any] = {"key": None, "data": None}


def find_poe2_client_log() -> Path | None:
    """Localiza o arquivo oficial de log Client.txt do Path of Exile 2 (somente leitura)."""
    candidates = [
        Path(r"C:\Program Files (x86)\Steam\steamapps\common\Path of Exile 2\logs\Client.txt"),
        Path(r"C:\Program Files\Grinding Gear Games\Path of Exile 2\logs\Client.txt"),
        Path(r"D:\SteamLibrary\steamapps\common\Path of Exile 2\logs\Client.txt"),
        Path(r"E:\SteamLibrary\steamapps\common\Path of Exile 2\logs\Client.txt"),
    ]
    for p in candidates:
        if p.exists() and p.is_file():
            return p
    return None


def _is_poe2_process_running() -> bool:
    """Verifica se PathOfExile está em execução com cache em memória de 10s."""
    now = time.monotonic()
    if now - float(_PROCESS_CACHE["ts"]) < _PROCESS_CACHE_TTL:
        return bool(_PROCESS_CACHE["running"])

    running = False
    try:
        kwargs: dict[str, Any] = {
            "capture_output": True,
            "text": True,
            "timeout": 2.0,
        }
        if os.name == "nt":
            kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0)
            res = subprocess.run(
                ["tasklist", "/FI", "IMAGENAME eq PathOfExile*", "/NH"],
                **kwargs,
            )
            running = "pathofexile" in (res.stdout or "").lower()
        else:
            res = subprocess.run(["pgrep", "-if", "PathOfExile"], **kwargs)
            running = res.returncode == 0
    except Exception:
        running = False

    _PROCESS_CACHE["ts"] = now
    _PROCESS_CACHE["running"] = running
    return running


def read_live_game_status() -> dict[str, Any]:
    """
    Lê os últimos eventos do Client.txt oficial do PoE 2 (100% permitido pela GGG)
    para detectar processo em execução, área atual, personagem e level-ups ao vivo.
    """
    log_path = find_poe2_client_log()
    status: dict[str, Any] = {
        "clientLogFound": bool(log_path),
        "gameRunning": _is_poe2_process_running(),
        "currentArea": None,
        "latestCharName": None,
        "latestLevel": None,
    }
    if not log_path:
        return status
    try:
        st = log_path.stat()
        cache_key = (str(log_path), st.st_size, st.st_mtime_ns)
        if _CLIENT_LOG_CACHE["key"] == cache_key and _CLIENT_LOG_CACHE["data"] is not None:
            cached = _CLIENT_LOG_CACHE["data"]
            status["currentArea"] = cached["currentArea"]
            status["latestCharName"] = cached["latestCharName"]
            status["latestLevel"] = cached["latestLevel"]
            return status

        read_bytes = min(st.st_size, 524288)
        with log_path.open("rb") as f:
            f.seek(max(0, st.st_size - read_bytes))
            tail = f.read().decode("utf-8", errors="replace")
        for line in reversed(tail.splitlines()):
            if not status["currentArea"]:
                m_area = re.search(
                    r"(?:You have entered|Você entrou em)\s+(.+?)\.",
                    line,
                    re.IGNORECASE,
                )
                if m_area:
                    status["currentArea"] = m_area.group(1).strip()
                else:
                    m_scene = re.search(r"\[SCENE\]\s+Set Source\s+\[([^\]]+)\]", line)
                    if m_scene:
                        scene_name = m_scene.group(1).strip()
                        if scene_name.lower() not in {"(null)", "(unknown)", "null", "unknown"} and not re.match(
                            r"^(?:Act|Ato)\s+\d+$", scene_name, re.IGNORECASE
                        ):
                            status["currentArea"] = scene_name
            if not status["latestLevel"]:
                m_lvl = re.search(
                    r":\s*([^\s(]+)\s*\([^)]+\)\s*(?:is now level|agora está no nível|está agora no nível|alcançou o nível)\s*(\d+)",
                    line,
                    re.IGNORECASE,
                )
                if m_lvl:
                    status["latestCharName"] = m_lvl.group(1).strip()
                    status["latestLevel"] = int(m_lvl.group(2))
            if status["currentArea"] and status["latestLevel"]:
                break
        _CLIENT_LOG_CACHE["key"] = cache_key
        _CLIENT_LOG_CACHE["data"] = {
            "currentArea": status["currentArea"],
            "latestCharName": status["latestCharName"],
            "latestLevel": status["latestLevel"],
        }
    except Exception:
        pass
    return status


def find_pob2_build_dirs() -> list[Path]:
    """Localiza pastas padrão de builds do Path of Building 2 no Windows."""
    userprofile = Path(os.environ.get("USERPROFILE", str(Path.home())))
    appdata = Path(os.environ.get("APPDATA", str(userprofile / "AppData" / "Roaming")))
    candidates = [
        userprofile / "Documents" / "Path of Building (PoE2)" / "Builds",
        userprofile / "OneDrive" / "Documents" / "Path of Building (PoE2)" / "Builds",
        appdata / "Path of Building Community (PoE2)" / "Builds",
    ]
    found: list[Path] = []
    for path in candidates:
        if path.exists() and path.is_dir():
            found.append(path)
    return found


def list_local_pob2_builds() -> list[dict[str, Any]]:
    """Lista arquivos .xml de builds encontrados nas pastas locais do PoB 2."""
    results: list[dict[str, Any]] = []
    seen: set[str] = set()
    for base_dir in find_pob2_build_dirs():
        for xml_file in base_dir.rglob("*.xml"):
            key = str(xml_file.resolve()).lower()
            if key in seen:
                continue
            seen.add(key)
            stat = xml_file.stat()
            results.append(
                {
                    "name": xml_file.stem,
                    "path": str(xml_file),
                    "folder": str(xml_file.parent),
                    "modified": stat.st_mtime,
                    "size": stat.st_size,
                }
            )
    results.sort(key=lambda x: x["modified"], reverse=True)
    return results


def decode_pob_code(raw_input: str) -> str:
    """
    Decodifica um código PoB (base64url + zlib), XML cru, ou URL do pobb.in.
    """
    text = raw_input.strip()
    if not text:
        raise ValueError("Entrada vazia. Cole um código PoB, XML ou link do pobb.in.")

    # Suporte a links pobb.in (ex: https://pobb.in/abc123)
    pobbin_match = re.match(r"^https?://(?:www\.)?pobb\.in/([A-Za-z0-9_-]+)/?$", text)
    if pobbin_match:
        slug = pobbin_match.group(1)
        raw_url = f"https://pobb.in/{slug}/raw"
        req = urllib.request.Request(raw_url, headers={"User-Agent": "PoE2BuildAdvisor/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            text = resp.read().decode("utf-8", errors="replace").strip()

    # Se já for XML
    if text.startswith("<") and "PathOfBuilding" in text[:400]:
        return text

    # Limpar quebras de linha e espaços do código base64url
    cleaned = re.sub(r"\s+", "", text)
    # Converter base64url para base64 padrão
    cleaned = cleaned.replace("-", "+").replace("_", "/")
    pad = len(cleaned) % 4
    if pad:
        cleaned += "=" * (4 - pad)

    try:
        compressed = base64.b64decode(cleaned)
        xml_bytes = zlib.decompress(compressed)
        return xml_bytes.decode("utf-8", errors="replace")
    except Exception as exc:
        raise ValueError(
            "Não foi possível decodificar o código PoB. Verifique se copiou o código completo "
            "(ou link válido do pobb.in)."
        ) from exc


def parse_item_text(raw_text: str) -> dict[str, Any]:
    """
    Faz parsing de um item copiado com Ctrl+C no Path of Exile 2 ou de um bloco <Item> do PoB 2.
    Calcula pDPS, eDPS, cDPS, Total DPS, APS e Crit para armas.
    """
    lines = [line.strip() for line in raw_text.replace("\r\n", "\n").split("\n")]
    lines = [l for l in lines if l]

    item: dict[str, Any] = {
        "name": "",
        "base": "",
        "rarity": "Unknown",
        "itemClass": "Unknown",
        "weaponType": None,
        "quality": 0,
        "itemLevel": 0,
        "levelReq": 0,
        "implicitsCount": 0,
        "sockets": "",
        "rune": "",
        "physMin": 0.0,
        "physMax": 0.0,
        "fireMin": 0.0,
        "fireMax": 0.0,
        "coldMin": 0.0,
        "coldMax": 0.0,
        "lightMin": 0.0,
        "lightMax": 0.0,
        "chaosMin": 0.0,
        "chaosMax": 0.0,
        "aps": 0.0,
        "crit": 0.0,
        "pDps": 0.0,
        "eDps": 0.0,
        "cDps": 0.0,
        "totalDps": 0.0,
        "dpsEstimated": False,
        "defenses": {"armour": 0, "evasion": 0, "energyShield": 0},
        "summaryTags": [],
        "mods": [],
        "raw": raw_text.strip(),
    }

    # Extrair Item Class e Rarity
    header_lines: list[str] = []
    in_header = True
    header_end_re = re.compile(
        r"^(Unique ID|Item Level|Quality|Sockets|Rune|LevelReq|Implicits|Variant|"
        r"Selected Variant|Has Alt Variant|League|Crafted|Prefix|Suffix|"
        r"Armour|Evasion|Evasion Rating|Energy Shield|Physical Damage|"
        r"Elemental Damage|Fire Damage|Cold Damage|Lightning Damage|Chaos Damage|"
        r"Attacks per Second|Critical |Requirements|Level|Spirit|Block Chance):"
    )
    for line in lines:
        if line.startswith("--------"):
            in_header = False
            continue
        if line.startswith("Item Class:"):
            cls = line.split(":", 1)[1].strip()
            item["itemClass"] = cls
            if cls in WEAPON_CLASSES:
                item["weaponType"] = WEAPON_CLASSES[cls]
            continue
        if line.startswith("Rarity:"):
            item["rarity"] = line.split(":", 1)[1].strip().title()
            continue
        if in_header:
            if header_end_re.match(line):
                in_header = False
            else:
                header_lines.append(line)

    if len(header_lines) >= 2:
        item["name"] = header_lines[0]
        item["base"] = header_lines[1]
    elif len(header_lines) == 1:
        item["name"] = header_lines[0]
        item["base"] = header_lines[0]

    # Tentar inferir weaponType pelo base se Item Class não veio (comum em XML do PoB)
    if not item["weaponType"]:
        base_lower = (item["base"] + " " + item["name"]).lower()
        for base_kw in sorted(WEAPON_SPECIFIC_BASES, key=len, reverse=True):
            if base_kw in base_lower:
                item["weaponType"] = WEAPON_SPECIFIC_BASES[base_kw][0]
                break
    if not item["weaponType"]:
        base_lower = (item["base"] + " " + item["name"]).lower()
        inferred_map = [
            ("crossbow", "Crossbow"),
            ("quarterstaff", "Quarterstaff"),
            ("bow", "Bow"),
            ("wand", "Wand"),
            ("sceptre", "Sceptre"),
            ("staff", "Staff"),
            ("spear", "Spear"),
            ("dagger", "Dagger"),
            ("knife", "Dagger"),
            ("kris", "Dagger"),
            ("cinquedea", "Dagger"),
            ("stiletto", "Dagger"),
            ("dirk", "Dagger"),
            ("claw", "Claw"),
            ("mace", "Two Hand Mace" if any(k in base_lower for k in ("maul", "greathammer", "greatclub", "two hand")) else "One Hand Mace"),
            ("hammer", "One Hand Mace"),
            ("club", "One Hand Mace"),
            ("sword", "Two Hand Sword" if any(k in base_lower for k in ("greatsword", "claymore", "two hand")) else "One Hand Sword"),
            ("axe", "Two Hand Axe" if any(k in base_lower for k in ("greataxe", "two hand")) else "One Hand Axe"),
            ("flail", "Flail"),
            ("talisman", "Talisman"),
            ("trap", "Trap"),
            ("focus", "Focus"),
            ("quiver", "Quiver"),
            ("shield", "Shield"),
            ("buckler", "Buckler"),
        ]
        for kw, wtype in inferred_map:
            if kw in base_lower:
                item["weaponType"] = wtype
                break

    # Extrair stats numéricos
    elem_pairs: list[tuple[float, float, str]] = []
    has_explicit_phys = False
    has_explicit_aps = False
    has_explicit_fire = False
    has_explicit_cold = False
    has_explicit_light = False
    has_explicit_chaos = False
    has_explicit_elem_line = False
    for line in lines:
        m = re.match(r"^Quality:\s*\+?(\d+)%", line)
        if m:
            item["quality"] = int(m.group(1))
            continue

        m = re.match(r"^Item Level:\s*(\d+)", line)
        if m:
            item["itemLevel"] = int(m.group(1))
            continue

        m = re.match(r"^LevelReq:\s*(\d+)", line)
        if m:
            item["levelReq"] = int(m.group(1))
            continue

        m = re.match(r"^Implicits:\s*(\d+)", line)
        if m:
            item["implicitsCount"] = int(m.group(1))
            continue

        m = re.match(r"^Sockets:\s*(.+)$", line)
        if m:
            item["sockets"] = m.group(1).strip()
            continue

        m = re.match(r"^Rune:\s*(.+)$", line)
        if m:
            val = m.group(1).strip()
            if val.lower() != "none":
                item["rune"] = val
            continue

        m = re.match(r"^Physical Damage:\s*(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", line)
        if m:
            item["physMin"] = float(m.group(1))
            item["physMax"] = float(m.group(2))
            has_explicit_phys = True
            continue

        m = re.match(r"^Fire Damage:\s*(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", line)
        if m:
            item["fireMin"] += float(m.group(1))
            item["fireMax"] += float(m.group(2))
            has_explicit_fire = True
            continue

        m = re.match(r"^Cold Damage:\s*(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", line)
        if m:
            item["coldMin"] += float(m.group(1))
            item["coldMax"] += float(m.group(2))
            has_explicit_cold = True
            continue

        m = re.match(r"^Lightning Damage:\s*(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", line)
        if m:
            item["lightMin"] += float(m.group(1))
            item["lightMax"] += float(m.group(2))
            has_explicit_light = True
            continue

        m = re.match(r"^Chaos Damage:\s*(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)", line)
        if m:
            item["chaosMin"] += float(m.group(1))
            item["chaosMax"] += float(m.group(2))
            has_explicit_chaos = True
            continue

        if line.startswith("Elemental Damage:"):
            pairs = re.findall(r"(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)(?:\s*\((fire|cold|lightning|augmented)\))?", line, re.IGNORECASE)
            if pairs:
                has_explicit_elem_line = True
            for lo, hi, tag in pairs:
                elem_pairs.append((float(lo), float(hi), tag.lower()))
            continue

        m = re.match(r"^Attacks per Second:\s*(\d+(?:\.\d+)?)", line)
        if m:
            item["aps"] = float(m.group(1))
            has_explicit_aps = True
            continue

        m = re.match(r"^Critical (?:Hit|Strike) Chance:\s*(\d+(?:\.\d+)?)%", line)
        if m:
            item["crit"] = float(m.group(1))
            continue

    # Somar Elemental Damage caso tenha vindo na linha agregada
    extra_elem_avg = 0.0
    for lo, hi, tag in elem_pairs:
        if tag == "fire":
            item["fireMin"] += lo
            item["fireMax"] += hi
            has_explicit_fire = True
        elif tag == "cold":
            item["coldMin"] += lo
            item["coldMax"] += hi
            has_explicit_cold = True
        elif tag == "lightning":
            item["lightMin"] += lo
            item["lightMax"] += hi
            has_explicit_light = True
        else:
            extra_elem_avg += (lo + hi) / 2.0

    # Extrair mods relevantes (removendo metadados do PoB/Ctrl+C)
    meta_prefixes = (
        "Item Class:", "Rarity:", "--------", "Quality:", "Item Level:", "LevelReq:",
        "Sockets:", "Rune:", "Unique ID:", "Implicits:", "Physical Damage:", "Elemental Damage:",
        "Fire Damage:", "Cold Damage:", "Lightning Damage:", "Chaos Damage:",
        "Attacks per Second:", "Critical ", "Requirements:", "Level:", "Str:", "Dex:", "Int:",
        "Spirit:", "Armour:", "Evasion:", "Evasion Rating:", "Energy Shield:", "Block Chance:",
        "Reload Time:", "Weapon Range:", "Variant:", "Selected Variant:", "Has Alt Variant:",
        "Prefix:", "Suffix:", "League:", "Catalyst:", "CatalystQuality:", "Corrupted", "Mirrored",
        "Note:", "Place into ",
    )
    skip_exact = {item["name"], item["base"]}
    mods: list[str] = []
    detailed_mods: list[dict[str, str]] = []
    pending_affix: tuple[str, str] | None = None
    imp_remaining = int(item.get("implicitsCount") or 0)

    for line in lines:
        if line in skip_exact:
            continue
        # Suporte a Ctrl+Alt+C do PoE 2: { Prefix Modifier "Heavy" (Tier: 8) — ... }
        m_adv = re.match(r"^\{\s*(Prefix|Suffix|Implicit)\s+Modifier\b([^}]*)\}", line, re.IGNORECASE)
        if m_adv:
            kind_raw = m_adv.group(1).title()
            kind_pt = {"Prefix": "Prefixo", "Suffix": "Sufixo", "Implicit": "Implícito"}.get(kind_raw, kind_raw)
            m_tier = re.search(r"Tier:\s*(\d+)", m_adv.group(2), re.IGNORECASE)
            tier_str = f"T{m_tier.group(1)}" if m_tier else ""
            pending_affix = (kind_pt, tier_str)
            continue
        if any(line.startswith(p) for p in meta_prefixes):
            continue
        clean_mod = re.sub(r"\{[^}]+\}", "", line).strip()
        if clean_mod and len(clean_mod) > 3:
            mods.append(clean_mod)
            if pending_affix is not None:
                affix_kind, tier_str = pending_affix
                pending_affix = None
            elif imp_remaining > 0 or "(implicit)" in line.lower():
                affix_kind, tier_str = "Implícito", ""
                if imp_remaining > 0:
                    imp_remaining -= 1
            else:
                affix_kind, tier_str = _classify_mod_affix(clean_mod), ""
            detailed_mods.append({"text": clean_mod, "affix": affix_kind, "tier": tier_str})

    # Se for espada base do PoE 2 (Shortsword/Broadsword) sem implícito listado no XML, incluir o implícito nativo (Parry)
    base_combo = (item.get("base", "") + " " + item.get("name", "")).lower()
    if any(sw in base_combo for sw in ("shortsword", "broadsword")) and not any(
        "parry" in d["text"].lower() or "aparar" in d["text"].lower() for d in detailed_mods
    ):
        detailed_mods.insert(0, {"text": "Concede Habilidade: Aparar (Parry)", "affix": "Implícito", "tier": "Base"})

    item["mods"] = mods
    item["detailedMods"] = detailed_mods

    # Se não veio linha explícita de Physical Damage / Attacks per Second (comum em itens crus do PoB 2 XML),
    # estimar DPS da arma a partir da tabela base + mods parseados.
    weapon_base = _lookup_weapon_base(item)
    if weapon_base and (not has_explicit_phys or not has_explicit_aps):
        _estimate_weapon_stats_from_mods(
            item=item,
            base_stats=weapon_base,
            has_explicit_phys=has_explicit_phys,
            has_explicit_aps=has_explicit_aps,
            has_explicit_fire=has_explicit_fire or has_explicit_elem_line,
            has_explicit_cold=has_explicit_cold or has_explicit_elem_line,
            has_explicit_light=has_explicit_light or has_explicit_elem_line,
            has_explicit_chaos=has_explicit_chaos,
        )

    aps = item["aps"] if item["aps"] > 0 else 1.0
    phys_avg = (item["physMin"] + item["physMax"]) / 2.0
    elem_avg = (
        (item["fireMin"] + item["fireMax"]) / 2.0
        + (item["coldMin"] + item["coldMax"]) / 2.0
        + (item["lightMin"] + item["lightMax"]) / 2.0
        + extra_elem_avg
    )
    chaos_avg = (item["chaosMin"] + item["chaosMax"]) / 2.0

    item["pDps"] = round(phys_avg * aps, 1)
    item["eDps"] = round(elem_avg * aps, 1)
    item["cDps"] = round(chaos_avg * aps, 1)
    item["totalDps"] = round((phys_avg + elem_avg + chaos_avg) * aps, 1)

    item["defenses"] = _extract_defenses(lines, mods)
    item["summaryTags"] = _extract_summary_tags(lines, mods)

    # Detectar afinidades (tags de dano e mecânicas presentes nos mods da arma)
    item["affinities"] = detect_item_affinities(item)
    return item


def _classify_mod_affix(mod_text: str) -> str:
    """Classifica um modificador explícito do PoE 2 como Prefixo ou Sufixo."""
    low = mod_text.lower()
    # Sufixos característicos do PoE 2
    suffix_patterns = (
        "resistance", "to strength", "to dexterity", "to intelligence", "to all attributes",
        "attack speed", "cast speed", "skill speed", "critical hit chance", "critical strike chance",
        "critical damage bonus", "accuracy rating", "life regeneration", "mana regeneration",
        "per enemy killed", "leech", "rarity of items", "stun threshold", "stun buildup",
        "reload speed", "chance to poison", "chance to bleed", "chance to ignite", "chance to shock",
        "chance to freeze", "projectile speed", "light radius", "reduced attribute requirements",
        "flask charges", "life gained on hit", "mana gained on hit", "block chance",
    )
    if any(pat in low for pat in suffix_patterns):
        return "Sufixo"

    # Prefixos característicos do PoE 2
    prefix_patterns = (
        "adds ", "increased physical damage", "increased elemental damage", "increased spell damage",
        "increased fire damage", "increased cold damage", "increased lightning damage", "increased chaos damage",
        "to maximum life", "to maximum mana", "to maximum energy shield", "to armour", "to evasion",
        "increased armour", "increased evasion", "increased energy shield", "movement speed",
        "to level of", "to spirit", "increased spirit", "minion",
    )
    if any(pat in low for pat in prefix_patterns):
        return "Prefixo"

    return "Prefixo" if ("increased" in low or "adds" in low or "maximum" in low) else "Sufixo"


def _lookup_weapon_base(item: dict[str, Any]) -> tuple[float, float, float, float] | None:
    """Retorna (phys_min, phys_max, aps, crit) da base específica ou do tipo da arma."""
    base_lower = (item.get("base", "") + " " + item.get("name", "")).lower()
    for base_kw in sorted(WEAPON_SPECIFIC_BASES, key=len, reverse=True):
        if base_kw in base_lower:
            _, p_min, p_max, aps, crit = WEAPON_SPECIFIC_BASES[base_kw]
            return (p_min, p_max, aps, crit)
    wtype = item.get("weaponType")
    if wtype in WEAPON_BASE_STATS:
        return WEAPON_BASE_STATS[wtype]
    return None


def _estimate_weapon_stats_from_mods(
    item: dict[str, Any],
    base_stats: tuple[float, float, float, float],
    has_explicit_phys: bool,
    has_explicit_aps: bool,
    has_explicit_fire: bool,
    has_explicit_cold: bool,
    has_explicit_light: bool,
    has_explicit_chaos: bool,
) -> None:
    """Estima dano, APS, crit e marca dpsEstimated=True usando base + mods da arma."""
    base_p_min, base_p_max, base_aps, base_crit = base_stats
    flat = {"physical": [0.0, 0.0], "fire": [0.0, 0.0], "cold": [0.0, 0.0], "lightning": [0.0, 0.0], "chaos": [0.0, 0.0]}
    inc_phys = 0.0
    inc_aps = 0.0
    inc_crit = 0.0
    flat_crit = 0.0

    for mod in item.get("mods", []):
        low = mod.lower()
        if "to spells" not in low:
            m_add = re.search(
                r"Adds\s+(\d+(?:\.\d+)?)\s+to\s+(\d+(?:\.\d+)?)\s+(Physical|Fire|Cold|Lightning|Chaos)\s+Damage",
                mod,
                re.IGNORECASE,
            )
            if m_add:
                dmg_type = m_add.group(3).lower()
                flat[dmg_type][0] += float(m_add.group(1))
                flat[dmg_type][1] += float(m_add.group(2))
                continue

        m_phys = re.search(r"(\d+(?:\.\d+)?)%\s+increased Physical Damage\b", mod, re.IGNORECASE)
        if m_phys:
            inc_phys += float(m_phys.group(1))

        m_aps = re.search(r"(\d+(?:\.\d+)?)%\s+(increased|reduced) Attack Speed\b", mod, re.IGNORECASE)
        if m_aps:
            val = float(m_aps.group(1))
            inc_aps += val if m_aps.group(2).lower() == "increased" else -val

        m_inc_crit = re.search(r"(\d+(?:\.\d+)?)%\s+increased Critical (?:Hit|Strike) Chance\b", mod, re.IGNORECASE)
        if m_inc_crit:
            inc_crit += float(m_inc_crit.group(1))

        m_flat_crit = re.search(r"\+(\d+(?:\.\d+)?)%\s+to Critical (?:Hit|Strike) Chance\b", mod, re.IGNORECASE)
        if m_flat_crit:
            flat_crit += float(m_flat_crit.group(1))

    if not has_explicit_phys:
        phys_mult = (1.0 + inc_phys / 100.0) * (1.0 + item.get("quality", 0) / 100.0)
        item["physMin"] = round((base_p_min + flat["physical"][0]) * phys_mult, 1)
        item["physMax"] = round((base_p_max + flat["physical"][1]) * phys_mult, 1)

    if not has_explicit_fire and flat["fire"][1] > 0:
        item["fireMin"] += flat["fire"][0]
        item["fireMax"] += flat["fire"][1]
    if not has_explicit_cold and flat["cold"][1] > 0:
        item["coldMin"] += flat["cold"][0]
        item["coldMax"] += flat["cold"][1]
    if not has_explicit_light and flat["lightning"][1] > 0:
        item["lightMin"] += flat["lightning"][0]
        item["lightMax"] += flat["lightning"][1]
    if not has_explicit_chaos and flat["chaos"][1] > 0:
        item["chaosMin"] += flat["chaos"][0]
        item["chaosMax"] += flat["chaos"][1]

    if not has_explicit_aps:
        item["aps"] = round(base_aps * max(0.2, 1.0 + inc_aps / 100.0), 2)

    if item.get("crit", 0.0) <= 0.0:
        item["crit"] = round((base_crit + flat_crit) * (1.0 + inc_crit / 100.0), 2)

    item["dpsEstimated"] = True


def _extract_defenses(lines: list[str], mods: list[str]) -> dict[str, int]:
    """Extrai Armour, Evasion e Energy Shield das linhas de cabeçalho ou mods."""
    defenses = {"armour": 0, "evasion": 0, "energyShield": 0}
    has_armour = False
    has_evasion = False
    has_es = False

    for line in lines:
        m = re.match(r"^Armour:\s*(\d+)", line)
        if m:
            defenses["armour"] = int(m.group(1))
            has_armour = True
            continue
        m = re.match(r"^Evasion(?:\s+Rating)?:\s*(\d+)", line)
        if m:
            defenses["evasion"] = int(m.group(1))
            has_evasion = True
            continue
        m = re.match(r"^Energy Shield:\s*(\d+)", line)
        if m:
            defenses["energyShield"] = int(m.group(1))
            has_es = True
            continue

    for mod in mods:
        if not has_armour:
            m = re.search(r"\+(\d+)\s+to Armour\b", mod, re.IGNORECASE)
            if m:
                defenses["armour"] += int(m.group(1))
        if not has_evasion:
            m = re.search(r"\+(\d+)\s+to Evasion Rating\b", mod, re.IGNORECASE)
            if m:
                defenses["evasion"] += int(m.group(1))
        if not has_es:
            m = re.search(r"\+(\d+)\s+to maximum Energy Shield\b", mod, re.IGNORECASE)
            if m:
                defenses["energyShield"] += int(m.group(1))

    return defenses


def _fmt_num(val: float) -> str:
    """Formata número removendo '.0' quando inteiro."""
    return str(int(round(val))) if abs(val - round(val)) < 1e-6 else f"{val:.1f}".rstrip("0").rstrip(".")


def _extract_summary_tags(lines: list[str], mods: list[str]) -> list[str]:
    """Extrai até 6 badges concisas em PT-BR com os principais stats do item."""
    totals: dict[str, float] = {}
    ranges: dict[str, tuple[float, float]] = {}
    extra_tags: list[tuple[int, str]] = []

    for line in lines:
        m_sp = re.match(r"^Spirit:\s*(\d+)", line)
        if m_sp:
            totals["spirit"] = totals.get("spirit", 0.0) + float(m_sp.group(1))

    def add_total(key: str, val: float) -> None:
        totals[key] = totals.get(key, 0.0) + val

    def add_range(key: str, lo: float, hi: float) -> None:
        prev = ranges.get(key, (0.0, 0.0))
        ranges[key] = (prev[0] + lo, prev[1] + hi)

    for mod in mods:
        if m := re.search(r"(\d+(?:\.\d+)?)%\s+increased Movement Speed\b", mod, re.IGNORECASE):
            add_total("move_speed", float(m.group(1)))
        elif m := re.search(r"\+(\d+)\s+to maximum Life\b", mod, re.IGNORECASE):
            add_total("life", float(m.group(1)))
        elif m := re.search(r"\+(\d+)\s+to Spirit\b", mod, re.IGNORECASE):
            add_total("spirit", float(m.group(1)))
        elif m := re.search(r"\+(\d+)%\s+to all Elemental Resistances\b", mod, re.IGNORECASE):
            add_total("res_all", float(m.group(1)))
        elif m := re.search(r"\+(\d+)%\s+to Fire and Cold Resistances\b", mod, re.IGNORECASE):
            v = float(m.group(1))
            add_total("res_fire", v)
            add_total("res_cold", v)
        elif m := re.search(r"\+(\d+)%\s+to Fire and Lightning Resistances\b", mod, re.IGNORECASE):
            v = float(m.group(1))
            add_total("res_fire", v)
            add_total("res_light", v)
        elif m := re.search(r"\+(\d+)%\s+to Cold and Lightning Resistances\b", mod, re.IGNORECASE):
            v = float(m.group(1))
            add_total("res_cold", v)
            add_total("res_light", v)
        elif m := re.search(r"\+(\d+)%\s+to Fire Resistance\b", mod, re.IGNORECASE):
            add_total("res_fire", float(m.group(1)))
        elif m := re.search(r"\+(\d+)%\s+to Cold Resistance\b", mod, re.IGNORECASE):
            add_total("res_cold", float(m.group(1)))
        elif m := re.search(r"\+(\d+)%\s+to Lightning Resistance\b", mod, re.IGNORECASE):
            add_total("res_light", float(m.group(1)))
        elif m := re.search(r"\+(\d+)%\s+to Chaos Resistance\b", mod, re.IGNORECASE):
            add_total("res_chaos", float(m.group(1)))
        elif m := re.search(r"\+(\d+)\s+to Level of all (.+?)\s+Skills\b", mod, re.IGNORECASE):
            skill_kind = m.group(2).strip().title()
            extra_tags.append((15, f"+{m.group(1)} Nível {skill_kind}"))
        elif m := re.search(r"Adds\s+(\d+(?:\.\d+)?)\s+to\s+(\d+(?:\.\d+)?)\s+(Physical|Fire|Cold|Lightning|Chaos)\s+Damage\b", mod, re.IGNORECASE):
            if "to spells" not in mod.lower():
                add_range(f"flat_{m.group(3).lower()}", float(m.group(1)), float(m.group(2)))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+increased Physical Damage\b", mod, re.IGNORECASE):
            add_total("inc_phys", float(m.group(1)))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+increased Elemental Damage\b", mod, re.IGNORECASE):
            add_total("inc_elem", float(m.group(1)))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+increased Spell Damage\b", mod, re.IGNORECASE):
            add_total("inc_spell", float(m.group(1)))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+increased Attack Speed\b", mod, re.IGNORECASE):
            add_total("aps", float(m.group(1)))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+increased Cast Speed\b", mod, re.IGNORECASE):
            add_total("cast_speed", float(m.group(1)))
        elif m := re.search(r"(?:(\d+(?:\.\d+)?)%\s+increased|\+(\d+(?:\.\d+)?)%\s+to)\s+Critical (?:Hit|Strike) Chance\b", mod, re.IGNORECASE):
            add_total("crit", float(m.group(1) or m.group(2)))
        elif m := re.search(r"\+(\d+(?:\.\d+)?)%\s+to Critical (?:Damage Bonus|Strike Multiplier)\b", mod, re.IGNORECASE):
            add_total("crit_dmg", float(m.group(1)))
        elif m := re.search(r"\+(\d+)\s+to maximum Energy Shield\b", mod, re.IGNORECASE):
            add_total("es", float(m.group(1)))
        elif m := re.search(r"\+(\d+)\s+to maximum Mana\b", mod, re.IGNORECASE):
            add_total("mana", float(m.group(1)))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+increased Mana Regeneration Rate\b", mod, re.IGNORECASE):
            add_total("mana_regen", float(m.group(1)))
        elif m := re.search(r"(\d+(?:\.\d+)?)\s+Life Regeneration per second\b", mod, re.IGNORECASE):
            add_total("life_regen", float(m.group(1)))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+increased Rarity of Items found\b", mod, re.IGNORECASE):
            add_total("rarity", float(m.group(1)))
        elif m := re.search(r"\+(\d+)\s+to (Strength|Dexterity|Intelligence|all Attributes)\b", mod, re.IGNORECASE):
            attr_map = {"strength": "attr_str", "dexterity": "attr_dex", "intelligence": "attr_int", "all attributes": "attr_all"}
            add_total(attr_map[m.group(2).lower()], float(m.group(1)))
        elif m := re.search(r"Grants Skill:\s*(.+)", mod, re.IGNORECASE):
            extra_tags.append((65, f"Skill: {m.group(1).strip()}"))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+increased (?:Armour and Evasion|Evasion and Energy Shield|Armour and Energy Shield|Evasion Rating|Armour|Energy Shield)\b", mod, re.IGNORECASE):
            add_total("inc_def", float(m.group(1)))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+increased Stun Buildup\b", mod, re.IGNORECASE):
            add_total("stun_build", float(m.group(1)))
        elif m := re.search(r"\+(\d+)\s+to Stun Threshold\b", mod, re.IGNORECASE):
            add_total("stun_thresh", float(m.group(1)))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+of Recovery applied Instantly\b", mod, re.IGNORECASE):
            extra_tags.append((70, f"+{_fmt_num(float(m.group(1)))}% Rec. Instantânea"))
        elif m := re.search(r"(\d+(?:\.\d+)?)%\s+increased Charges gained\b", mod, re.IGNORECASE):
            extra_tags.append((72, f"+{_fmt_num(float(m.group(1)))}% Cargas"))

    prioritized: list[tuple[int, str]] = list(extra_tags)
    spec_total = [
        (5, "move_speed", "+{}% Move Speed"),
        (10, "spirit", "+{} Espírito"),
        (12, "life", "+{} Vida"),
        (18, "res_all", "+{}% Res Elem."),
        (20, "res_fire", "+{}% Res Fogo"),
        (21, "res_cold", "+{}% Res Gelo"),
        (22, "res_light", "+{}% Res Raio"),
        (23, "res_chaos", "+{}% Res Caos"),
        (28, "inc_phys", "+{}% Dano Físico"),
        (29, "aps", "+{}% Vel. Ataque"),
        (30, "crit", "+{}% Crit"),
        (31, "crit_dmg", "+{}% Dano Crítico"),
        (32, "inc_elem", "+{}% Dano Elem."),
        (33, "inc_spell", "+{}% Dano Spell"),
        (34, "cast_speed", "+{}% Vel. Conjuração"),
        (40, "es", "+{} ES"),
        (45, "mana", "+{} Mana"),
        (48, "mana_regen", "+{}% Regen Mana"),
        (50, "life_regen", "+{} Regen Vida/s"),
        (52, "attr_all", "+{} Atributos"),
        (53, "attr_str", "+{} Força"),
        (54, "attr_dex", "+{} Destreza"),
        (55, "attr_int", "+{} Inteligência"),
        (58, "rarity", "+{}% Raridade"),
        (60, "inc_def", "+{}% Defesa"),
        (68, "stun_build", "+{}% Atordoamento"),
        (75, "stun_thresh", "+{} Limiar Atord."),
    ]
    for prio, key, fmt in spec_total:
        if key in totals and totals[key] > 0:
            prioritized.append((prio, fmt.format(_fmt_num(totals[key]))))

    spec_range = [
        (24, "flat_physical", "+{}-{} Dano Físico"),
        (25, "flat_fire", "+{}-{} Dano Fogo"),
        (26, "flat_cold", "+{}-{} Dano Gelo"),
        (27, "flat_lightning", "+{}-{} Dano Raio"),
        (27, "flat_chaos", "+{}-{} Dano Caos"),
    ]
    for prio, key, fmt in spec_range:
        if key in ranges:
            lo, hi = ranges[key]
            if hi > 0:
                prioritized.append((prio, fmt.format(_fmt_num(lo), _fmt_num(hi))))

    prioritized.sort(key=lambda pair: pair[0])
    return [label for _, label in prioritized[:6]]


def detect_item_affinities(item: dict[str, Any]) -> list[str]:
    """Detecta afinidades de dano/build presentes na arma ou item."""
    tags: set[str] = set()
    all_mods = " ".join(item.get("mods", [])).lower()

    if (item["pDps"] > 0 and item["pDps"] >= item["eDps"]) or "physical damage" in all_mods:
        tags.add("physical")
    if item["fireMax"] > 0 or "fire damage" in all_mods or "level of all fire" in all_mods:
        tags.add("fire")
    if item["coldMax"] > 0 or "cold damage" in all_mods or "level of all cold" in all_mods:
        tags.add("cold")
    if item["lightMax"] > 0 or "lightning damage" in all_mods or "level of all lightning" in all_mods:
        tags.add("lightning")
    if item["chaosMax"] > 0 or "chaos damage" in all_mods or "poison" in all_mods:
        tags.add("chaos")
        if "poison" in all_mods:
            tags.add("poison")
    if (item["eDps"] > item["pDps"] and item["eDps"] > 0) or "elemental damage with attacks" in all_mods:
        tags.add("elemental")
    if item["crit"] >= 7.5 or "critical" in all_mods:
        tags.add("crit")
    if "attack speed" in all_mods or item["aps"] >= 1.45:
        tags.add("attack_speed")
    if "spell damage" in all_mods or "level of all spell" in all_mods or "cast speed" in all_mods:
        tags.add("spell")
    if "minion" in all_mods or "spirit" in all_mods:
        tags.add("minion")
    if "projectile" in all_mods or "arrows" in all_mods or "bolts" in all_mods:
        tags.add("projectile")
    if "bleed" in all_mods or "bleeding" in all_mods:
        tags.add("bleed")
    if "ignite" in all_mods:
        tags.add("ignite")
    if "shock" in all_mods or "electrocute" in all_mods:
        tags.add("shock")
    if "freeze" in all_mods or "chill" in all_mods:
        tags.add("freeze")
    if "mana" in all_mods and ("maximum mana" in all_mods or "mana regeneration" in all_mods):
        tags.add("mana_stack")
    if "level of all melee" in all_mods:
        tags.add("melee")

    return sorted(tags)


def parse_pob_xml(xml_text: str, source_name: str = "Build Importada") -> dict[str, Any]:
    """Faz parsing completo de um arquivo XML do Path of Building 2."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        raise ValueError(f"XML inválido do Path of Building: {exc}") from exc

    build_el = root.find("Build")
    if build_el is None:
        raise ValueError("Tag <Build> não encontrada no XML do PoB.")

    class_name = build_el.attrib.get("className", "Desconhecida")
    ascendancy = build_el.attrib.get("ascendClassName", "None")
    if ascendancy in ("", "None"):
        ascendancy = class_name
    level = int(build_el.attrib.get("level", "1") or 1)
    main_socket_group = int(build_el.attrib.get("mainSocketGroup", "1") or 1)

    # Stats calculados pelo próprio PoB 2
    stats: dict[str, float] = {}
    for stat_el in build_el.findall("PlayerStat"):
        k = stat_el.attrib.get("stat")
        v = stat_el.attrib.get("value")
        if k and v is not None:
            try:
                stats[k] = float(v)
            except ValueError:
                pass

    # Árvore de passivas (node IDs)
    passive_nodes: list[int] = []
    tree_el = root.find("Tree")
    if tree_el is not None:
        active_spec = int(tree_el.attrib.get("activeSpec", "1") or 1)
        specs = tree_el.findall("Spec")
        spec_el = specs[active_spec - 1] if 0 < active_spec <= len(specs) else (specs[0] if specs else None)
        if spec_el is not None:
            nodes_str = spec_el.attrib.get("nodes", "")
            for tok in nodes_str.split(","):
                tok = tok.strip()
                if tok.isdigit():
                    passive_nodes.append(int(tok))

    # Skills & Gemas de Suporte
    skill_groups: list[dict[str, Any]] = []
    skills_root = root.find("Skills")
    if skills_root is not None:
        # PoB 2 usa <SkillSet><Skill>... ou diretamente <Skill>
        skill_sets = skills_root.findall("SkillSet")
        if skill_sets:
            active_set_id = skills_root.attrib.get("activeSkillSet", "1")
            chosen_set = skill_sets[0]
            for sset in skill_sets:
                if sset.attrib.get("id") == active_set_id:
                    chosen_set = sset
                    break
            skill_elements = chosen_set.findall("Skill")
        else:
            skill_elements = skills_root.findall("Skill")

        for idx, sk_el in enumerate(skill_elements, start=1):
            enabled = sk_el.attrib.get("enabled", "true").lower() == "true"
            label = sk_el.attrib.get("label", "")
            gems: list[dict[str, Any]] = []
            for gem_el in sk_el.findall("Gem"):
                g_name = gem_el.attrib.get("nameSpec") or gem_el.attrib.get("skillId") or ""
                if not g_name:
                    continue
                is_support = (
                    "support" in (gem_el.attrib.get("gemId", "").lower())
                    or "support" in (gem_el.attrib.get("skillId", "").lower())
                    or gem_el.attrib.get("isSupport", "").lower() == "true"
                )
                gems.append(
                    {
                        "name": g_name,
                        "level": int(gem_el.attrib.get("level", "1") or 1),
                        "quality": int(gem_el.attrib.get("quality", "0") or 0),
                        "enabled": gem_el.attrib.get("enabled", "true").lower() == "true",
                        "isSupport": is_support,
                    }
                )
            if gems:
                # Se PoB não marcou isSupport explicitamente, a 1ª gema é ativa e o resto suporte
                if not any(g["isSupport"] for g in gems) and len(gems) > 1:
                    for g in gems[1:]:
                        g["isSupport"] = True
                active_gem = next((g["name"] for g in gems if not g["isSupport"]), gems[0]["name"])
                supports = [g["name"] for g in gems if g["isSupport"] and g["enabled"]]
                skill_groups.append(
                    {
                        "index": idx,
                        "label": label or active_gem,
                        "activeSkill": active_gem,
                        "supports": supports,
                        "gems": gems,
                        "enabled": enabled,
                        "isMain": idx == main_socket_group,
                    }
                )

    main_skill_group = next((sg for sg in skill_groups if sg["isMain"]), None)
    if not main_skill_group and skill_groups:
        # Preferir o grupo habilitado com mais gemas
        enabled_groups = [sg for sg in skill_groups if sg["enabled"]]
        main_skill_group = max(enabled_groups or skill_groups, key=lambda g: len(g["gems"]))

    # Itens equipados
    items_by_id: dict[str, dict[str, Any]] = {}
    equipped: dict[str, dict[str, Any]] = {}
    items_root = root.find("Items")
    if items_root is not None:
        for item_el in items_root.findall("Item"):
            iid = item_el.attrib.get("id", "")
            raw_txt = (item_el.text or "").strip()
            if iid and raw_txt:
                parsed = parse_item_text(raw_txt)
                parsed["id"] = iid
                items_by_id[iid] = parsed

        # Mapear slots do ItemSet ativo
        item_sets = items_root.findall("ItemSet")
        slot_elements = []
        if item_sets:
            active_iset = items_root.attrib.get("activeItemSet", "1")
            chosen_iset = item_sets[0]
            for iset in item_sets:
                if iset.attrib.get("id") == active_iset:
                    chosen_iset = iset
                    break
            slot_elements = chosen_iset.findall("Slot")
        else:
            slot_elements = items_root.findall("Slot")

        for slot_el in slot_elements:
            slot_name = slot_el.attrib.get("name", "")
            item_id = slot_el.attrib.get("itemId", "0")
            if slot_name and item_id in items_by_id:
                equipped[slot_name] = items_by_id[item_id]

    primary_weapon = equipped.get("Weapon 1") or equipped.get("Weapon 1 Swap")
    offhand = equipped.get("Weapon 2") or equipped.get("Weapon 2 Swap")

    # Melhor métrica de DPS reportada pelo PoB 2
    dps = (
        stats.get("FullDPS")
        or stats.get("CombinedDPS")
        or stats.get("TotalDPS")
        or stats.get("AverageDamage")
        or 0.0
    )

    return {
        "sourceName": source_name,
        "className": class_name,
        "ascendancy": ascendancy,
        "level": level,
        "mainSkill": main_skill_group["activeSkill"] if main_skill_group else "Não identificada",
        "mainSupports": main_skill_group["supports"] if main_skill_group else [],
        "skillGroups": skill_groups,
        "primaryWeapon": primary_weapon,
        "offhand": offhand,
        "equipped": equipped,
        "passiveNodes": passive_nodes,
        "passiveCount": len(passive_nodes),
        "stats": {
            "dps": round(dps, 1),
            "life": round(stats.get("Life", 0.0)),
            "energyShield": round(stats.get("EnergyShield", 0.0)),
            "mana": round(stats.get("Mana", 0.0)),
            "ehp": round(stats.get("TotalEHP", 0.0)),
            "critChance": round(stats.get("CritChance", 0.0), 1),
            "critMulti": round(stats.get("CritMultiplier", 1.0) * 100, 1)
            if stats.get("CritMultiplier", 0.0) < 20
            else round(stats.get("CritMultiplier", 0.0), 1),
            "speed": round(stats.get("Speed", 0.0), 2),
            "fireRes": round(stats.get("FireResist", 0.0)),
            "coldRes": round(stats.get("ColdResist", 0.0)),
            "lightRes": round(stats.get("LightningResist", 0.0)),
            "chaosRes": round(stats.get("ChaosResist", 0.0)),
        },
    }
