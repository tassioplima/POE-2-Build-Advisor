"""
Carregador de assets reais do Path of Building 2 (PoE 2 1.0):
- Lê TreeData/1_0/tree.lua (todos os nós da árvore de passivas + coordenadas reais no skills.webp)
- Lê Data/Gems.lua (todas as gemas ativas e de suporte com cor FOR/DES/INT, tags e tier)
- Permite exibir ícones reais do jogo no painel de Skills (igual ao PoE 2) e nas Passivas recomendadas.
"""

from __future__ import annotations

import ctypes
import io
import json
import math
import os
import re
import urllib.parse
import urllib.request
from collections import deque
from pathlib import Path
from typing import Any

ORBIT_RADII = [0, 82, 162, 335, 493, 662, 846, 251, 1080, 1322]
SKILLS_PER_ORBIT = [1, 12, 24, 24, 72, 72, 72, 24, 72, 144]
CACHE_PATH = Path(__file__).resolve().parent / "cache_tree_v2.json"
ITEM_ART_CACHE_JSON = Path(__file__).resolve().parent / "cache_item_art.json"
ITEM_ART_DIR = Path(__file__).resolve().parent / "cache_item_images"

DEFAULT_BASE_BY_WEAPON_TYPE: dict[str, str] = {
    "One Hand Sword": "Broadsword",
    "Two Hand Sword": "Broad Greatsword",
    "Dagger": "Crone Knife",
    "Bow": "Dualstring Bow",
    "Crossbow": "Dyad Crossbow",
    "Quarterstaff": "Gothic Quarterstaff",
    "One Hand Mace": "Smithing Hammer",
    "Two Hand Mace": "Temple Maul",
    "Spear": "Winged Spear",
    "Wand": "Withered Wand",
    "Staff": "Ashen Staff",
    "Sceptre": "Rattling Sceptre",
    "Flail": "Twin Flail",
    "Claw": "Sharktooth Claw",
    "Shield": "Splintered Tower Shield",
    "Buckler": "Leather Buckler",
    "Focus": "Antler Focus",
    "Quiver": "Broadhead Quiver",
    "Talisman": "Changeling Talisman",
    "Trap": "Basket Trap",
}


def get_pob2_install_dir() -> Path | None:
    appdata = Path(os.environ.get("APPDATA", str(Path.home() / "AppData" / "Roaming")))
    candidates = [
        appdata / "Path of Building Community (PoE2)",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Path of Building Community (PoE2)",
    ]
    for p in candidates:
        if (p / "TreeData").exists():
            return p
    return None


class PoB2AssetStore:
    def __init__(self) -> None:
        self.install_dir = get_pob2_install_dir()
        self.tree_dir: Path | None = None
        self.skills_webp: Path | None = None
        self.sprites: dict[str, dict[str, int]] = {}
        self.sprite_norm_index: dict[str, dict[str, int]] = {}
        self.groups: dict[int, tuple[float, float]] = {}
        self.nodes: dict[int, dict[str, Any]] = {}
        self.adj: dict[int, set[int]] = {}
        self.gems: dict[str, dict[str, Any]] = {}
        self.base_names: list[str] = []
        self.mod_tiers: list[dict[str, Any]] = []
        self.skill_icon_slices: dict[str, int] = {}
        self._skill_dds_bytes: bytes | None = None
        self._skill_png_cache: dict[int, bytes] = {}
        self.item_art_index: dict[str, str] = {}
        self.loaded = False

    def load(self) -> None:
        if self.loaded or not self.install_dir:
            return
        # Escolher a versão mais recente de TreeData (1_0 > 0_5 > ...)
        tree_root = self.install_dir / "TreeData"
        for ver in ("1_0", "0_5", "0_4", "0_3", "0_2", "0_1"):
            cand = tree_root / ver
            if (cand / "tree.lua").exists():
                self.tree_dir = cand
                break

        tree_lua = (self.tree_dir / "tree.lua") if self.tree_dir else None
        gems_lua = self.install_dir / "Data" / "Gems.lua"
        if self.tree_dir:
            webp = self.tree_dir / "skills.webp"
            if webp.exists():
                self.skills_webp = webp

        tree_sig = [int(tree_lua.stat().st_mtime), tree_lua.stat().st_size] if tree_lua and tree_lua.exists() else [0, 0]
        gems_sig = [int(gems_lua.stat().st_mtime), gems_lua.stat().st_size] if gems_lua.exists() else [0, 0]

        if CACHE_PATH.exists():
            try:
                cached = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
                if (
                    cached.get("treeSig") == tree_sig
                    and cached.get("gemsSig") == gems_sig
                    and "baseNames" in cached
                    and "modTiers" in cached
                    and "skillSlices" in cached
                ):
                    self.sprites = cached.get("sprites", {})
                    self.sprite_norm_index = cached.get("spriteNorm", {})
                    self.nodes = {int(k): v for k, v in cached.get("nodes", {}).items()}
                    self.adj = {int(k): set(v) for k, v in cached.get("adj", {}).items()}
                    self.gems = cached.get("gems", {})
                    self.base_names = cached.get("baseNames", [])
                    self.mod_tiers = cached.get("modTiers", [])
                    self.skill_icon_slices = {str(k): int(v) for k, v in cached.get("skillSlices", {}).items()}
                    self._load_item_art_index()
                    self.loaded = True
                    return
            except Exception:
                pass

        if tree_lua and tree_lua.exists():
            self._parse_tree_lua(tree_lua)

        if gems_lua.exists():
            self._parse_gems_lua(gems_lua)

        self._parse_base_names()
        self._parse_mod_item_lua()
        self._load_skill_icon_slices()
        self._load_item_art_index()

        # Gravar cache em disco atomicamente para inicializações instantâneas (<150ms)
        try:
            payload = {
                "treeSig": tree_sig,
                "gemsSig": gems_sig,
                "sprites": self.sprites,
                "spriteNorm": self.sprite_norm_index,
                "nodes": {str(k): v for k, v in self.nodes.items()},
                "adj": {str(k): list(v) for k, v in self.adj.items()},
                "gems": self.gems,
                "baseNames": self.base_names,
                "modTiers": self.mod_tiers,
                "skillSlices": self.skill_icon_slices,
            }
            tmp_path = CACHE_PATH.with_suffix(".tmp")
            tmp_path.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
            tmp_path.replace(CACHE_PATH)
        except Exception:
            pass

        self.loaded = True

    def _parse_mod_item_lua(self) -> None:
        """Lê Data/ModItem.lua oficial do PoB 2 para mapear Prefixos/Sufixos, Tiers (T1..T9) e faixas de roll."""
        if not self.install_dir:
            return
        mod_path = self.install_dir / "Data" / "ModItem.lua"
        if not mod_path.exists():
            return
        try:
            text = mod_path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            return

        line_re = re.compile(
            r'^\t\["([A-Za-z0-9_]+?)(\d+)(_?)"\]\s*=\s*\{\s*type\s*=\s*"(Prefix|Suffix)"\s*,\s*affix\s*=\s*"([^"]*)"\s*,\s*"([^"]+)"[^\n]*?\blevel\s*=\s*(\d+)\s*,\s*group\s*=\s*"([^"]*)"',
            re.MULTILINE,
        )
        entries: list[dict[str, Any]] = []
        group_max: dict[str, int] = {}
        for m in line_re.finditer(text):
            tier_raw = int(m.group(2))
            mod_type = m.group(4)
            affix_name = m.group(5)
            template = m.group(6)
            req_lvl = int(m.group(7))
            group = m.group(8) or m.group(1)
            # Guardar apenas linhas com 1 placeholder numérico ou faixa simples
            if "\\n" in template:
                continue
            group_key = f"{mod_type}:{group}"
            if tier_raw > group_max.get(group_key, 0):
                group_max[group_key] = tier_raw

            # Converter "(40-49)% increased Physical Damage" em regex de captura + faixa
            range_matches = list(re.finditer(r"\((\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)\)", template))
            if not range_matches:
                continue
            parts: list[str] = []
            last = 0
            ranges_list: list[list[float]] = []
            for rm in range_matches:
                parts.append(re.escape(template[last : rm.start()]))
                parts.append(r"(\d+(?:\.\d+)?)")
                ranges_list.append([float(rm.group(1)), float(rm.group(2))])
                last = rm.end()
            parts.append(re.escape(template[last:]))
            regex_str = "^" + "".join(parts) + "$"
            range_display = template
            entries.append(
                {
                    "groupKey": group_key,
                    "rawNum": tier_raw,
                    "affix": "Prefixo" if mod_type == "Prefix" else "Sufixo",
                    "affixName": affix_name,
                    "regex": regex_str,
                    "ranges": ranges_list,
                    "rangeDisplay": range_display,
                    "reqLevel": req_lvl,
                }
            )

        for e in entries:
            max_n = group_max.get(e["groupKey"], e["rawNum"])
            tier_num = max(1, (max_n - e["rawNum"]) + 1)
            e["tier"] = f"T{tier_num}"
        self.mod_tiers = entries

    def lookup_mod_info(self, mod_text: str) -> dict[str, str] | None:
        """Consulta um modificador no ModItem.lua local retornando Prefixo/Sufixo, Tier, nome e faixa."""
        self.load()
        clean = mod_text.strip()
        if not clean or not self.mod_tiers:
            return None
        for e in self.mod_tiers:
            m = re.match(e["regex"], clean, re.IGNORECASE)
            if not m:
                continue
            # Verificar se os números do mod caem dentro da faixa oficial desse Tier
            ok = True
            for idx, (lo, hi) in enumerate(e["ranges"], start=1):
                try:
                    val = float(m.group(idx))
                    if val < lo - 0.5 or val > hi + 0.5:
                        ok = False
                        break
                except Exception:
                    ok = False
                    break
            if ok:
                # Extrair apenas os parênteses de faixa (ex: "(40-49)%")
                r_m = re.search(r"\(\d+(?:\.\d+)?-\d+(?:\.\d+)?\)%?", e["rangeDisplay"])
                return {
                    "affix": e["affix"],
                    "tier": e["tier"],
                    "affixName": e["affixName"],
                    "range": r_m.group(0) if r_m else "",
                    "reqLevel": str(e["reqLevel"]),
                }
        return None

    def _parse_base_names(self) -> None:
        if not self.install_dir:
            return
        bases_dir = self.install_dir / "Data" / "Bases"
        if not bases_dir.exists():
            return
        names: set[str] = set()
        name_re = re.compile(r'^\tname\s*=\s*"([^"]+)"', re.MULTILINE)
        for lua_file in bases_dir.glob("*.lua"):
            try:
                txt = lua_file.read_text(encoding="utf-8", errors="replace")
                for m in name_re.finditer(txt):
                    val = m.group(1).strip()
                    if len(val) >= 3:
                        names.add(val)
            except Exception:
                continue
        # Mais longo primeiro para casar 'Expert Dualstring Bow' antes de 'Dualstring Bow'
        self.base_names = sorted(names, key=len, reverse=True)

    def _load_item_art_index(self) -> None:
        if ITEM_ART_CACHE_JSON.exists():
            try:
                self.item_art_index = json.loads(ITEM_ART_CACHE_JSON.read_text(encoding="utf-8"))
            except Exception:
                self.item_art_index = {}

    def _save_item_art_index(self) -> None:
        try:
            tmp = ITEM_ART_CACHE_JSON.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.item_art_index, ensure_ascii=False, indent=2), encoding="utf-8")
            tmp.replace(ITEM_ART_CACHE_JSON)
        except Exception:
            pass

    def resolve_base_name(self, name: str, base: str) -> str:
        self.load()
        combo = f"{base} {name}".lower()
        for bname in self.base_names:
            if bname.lower() in combo:
                return bname
        return base or name

    def get_item_art_bytes(
        self,
        item_name: str,
        item_base: str,
        weapon_type: str | None = None,
    ) -> tuple[bytes, str] | None:
        """
        Retorna a arte 2D real do item (arma, armadura, amuleto, anel) do PoE 2,
        com cache persistente em disco (cache_item_images/).
        """
        self.load()
        resolved_base = self.resolve_base_name(item_name, item_base)
        candidates: list[str] = []
        for raw in (resolved_base, item_name, item_base, DEFAULT_BASE_BY_WEAPON_TYPE.get(weapon_type or "", "")):
            clean = re.sub(r"[^A-Za-z0-9' -]", "", str(raw or "")).strip()
            if clean and clean not in candidates:
                candidates.append(clean)

        ITEM_ART_DIR.mkdir(parents=True, exist_ok=True)

        # 1. Tentar cache em disco primeiro (<1ms)
        for cand in candidates:
            key = cand.lower()
            cached_file = self.item_art_index.get(key)
            if cached_file:
                fpath = (ITEM_ART_DIR / cached_file).resolve()
                if fpath.parent == ITEM_ART_DIR.resolve() and fpath.exists():
                    ctype = "image/webp" if fpath.suffix == ".webp" else "image/png"
                    return fpath.read_bytes(), ctype

        # 2. Resolver URL real no PoE2DB e salvar localmente em cache_item_images/
        for cand in candidates:
            slug = cand.replace(" ", "_")
            page_url = f"https://poe2db.tw/us/{urllib.parse.quote(slug)}"
            try:
                req = urllib.request.Request(page_url, headers={"User-Agent": "PoE2BuildAdvisor/1.0"})
                with urllib.request.urlopen(req, timeout=5) as resp:
                    html = resp.read(250000).decode("utf-8", errors="replace")
                m = re.search(r'https://cdn\.poe2db\.tw/image/Art/2DItems/[^"\'>\s]+\.(?:webp|png)', html)
                if not m:
                    continue
                img_url = m.group(0)
                img_req = urllib.request.Request(img_url, headers={"User-Agent": "PoE2BuildAdvisor/1.0"})
                with urllib.request.urlopen(img_req, timeout=6) as img_resp:
                    ctype = (img_resp.headers.get("Content-Type") or "image/webp").split(";", 1)[0].strip()
                    if not ctype.startswith("image/"):
                        continue
                    data = img_resp.read(1024 * 1024)
                ext = ".png" if img_url.endswith(".png") or "png" in ctype else ".webp"
                safe_fname = re.sub(r"[^a-z0-9_]", "_", slug.lower()) + ext
                out_path = ITEM_ART_DIR / safe_fname
                out_path.write_bytes(data)
                self.item_art_index[cand.lower()] = safe_fname
                if resolved_base:
                    self.item_art_index[resolved_base.lower()] = safe_fname
                self._save_item_art_index()
                return data, ctype
            except Exception:
                continue

        return None

    def _parse_tree_lua(self, path: Path) -> None:
        text = path.read_text(encoding="utf-8", errors="replace")

        # 1. Extrair spriteCoords["skills.webp"]
        sp_marker = '["skills.webp"]={'
        sp_idx = text.find(sp_marker)
        if sp_idx != -1:
            sp_chunk = text[sp_idx : sp_idx + 220000]
            # Cada entrada: ["Art/..."]={\n h=49,\n w=49,\n x=0,\n y=272\n }
            sp_re = re.compile(
                r'\["([^"]+)"\]=\{\s*h=(\d+),\s*w=(\d+),\s*x=(\d+),\s*y=(\d+)\s*\}',
                re.MULTILINE,
            )
            for m in sp_re.finditer(sp_chunk):
                key = m.group(1)
                coords = {
                    "h": int(m.group(2)),
                    "w": int(m.group(3)),
                    "x": int(m.group(4)),
                    "y": int(m.group(5)),
                }
                self.sprites[key] = coords
                # Índice normalizado pelo nome do arquivo para busca de ícones de skills/suportes
                stem = Path(key).stem.lower()
                stem_clean = re.sub(r"[^a-z0-9]", "", stem)
                if stem_clean:
                    self.sprite_norm_index[stem_clean] = coords

        # 1b. Extrair groups={ [id]={ ... x=..., y=... } }
        grp_start = text.find("\n\tgroups={")
        nodes_start = text.find("\n\tnodes={")
        if grp_start != -1 and nodes_start != -1:
            grp_chunk = text[grp_start:nodes_start]
            grp_re = re.compile(
                r"\n\t\t\[(\d+)\]=\{.*?x=([-0-9.]+),\s*y=([-0-9.]+)",
                re.DOTALL,
            )
            for m in grp_re.finditer(grp_chunk):
                self.groups[int(m.group(1))] = (float(m.group(2)), float(m.group(3)))

        # 2. Extrair nós em nodes={ ... }
        nodes_end = text.find("\n\tspriteCoords={")
        if nodes_start != -1:
            chunk = text[nodes_start : nodes_end if nodes_end != -1 else len(text)]
            # Separar cada bloco \t\t[ID]={ ... \t\t},
            node_block_re = re.compile(r"\t\t\[(\d+)\]=\{(.*?)\n\t\t\}", re.DOTALL)
            for m in node_block_re.finditer(chunk):
                nid = int(m.group(1))
                body = m.group(2)

                name_m = re.search(r'name="([^"]*)"', body)
                if not name_m:
                    continue
                name = name_m.group(1)
                icon_m = re.search(r'icon="([^"]*)"', body)
                icon = icon_m.group(1) if icon_m else ""
                asc_m = re.search(r'ascendancyName="([^"]*)"', body)
                asc = asc_m.group(1) if asc_m else ""
                is_notable = "isNotable=true" in body
                is_keystone = "isKeystone=true" in body

                grp_m = re.search(r"\n\t\t\tgroup=(\d+)", body)
                orb_m = re.search(r"\n\t\t\torbit=(\d+)", body)
                oidx_m = re.search(r"\n\t\t\torbitIndex=(\d+)", body)
                gid = int(grp_m.group(1)) if grp_m else 0
                orbit = int(orb_m.group(1)) if orb_m else 0
                oidx = int(oidx_m.group(1)) if oidx_m else 0

                gx, gy = self.groups.get(gid, (0.0, 0.0))
                r = ORBIT_RADII[orbit] if 0 <= orbit < len(ORBIT_RADII) else 0
                spo = SKILLS_PER_ORBIT[orbit] if 0 <= orbit < len(SKILLS_PER_ORBIT) else 1
                angle = (2.0 * math.pi * oidx) / max(1, spo)
                nx = round(gx + r * math.sin(angle), 1)
                ny = round(gy - r * math.cos(angle), 1)

                conns: list[int] = []
                conn_m = re.search(r"connections=\{(.*?)\n\t\t\t\}", body, re.DOTALL)
                if conn_m:
                    for cm in re.finditer(r"\bid=(\d+)", conn_m.group(1)):
                        conns.append(int(cm.group(1)))

                stats: list[str] = []
                stats_m = re.search(r"stats=\{(.*?)\}", body, re.DOTALL)
                if stats_m:
                    for sm in re.finditer(r'\[\d+\]="([^"]*)"', stats_m.group(1)):
                        stats.append(sm.group(1).replace("\\n", " "))

                self.nodes[nid] = {
                    "id": nid,
                    "name": name,
                    "icon": icon,
                    "sprite": self.sprites.get(icon),
                    "isNotable": is_notable,
                    "isKeystone": is_keystone,
                    "ascendancyName": asc,
                    "stats": stats,
                    "x": nx,
                    "y": ny,
                }
                if not asc:
                    self.adj.setdefault(nid, set())
                    for cid in conns:
                        self.adj[nid].add(cid)
                        self.adj.setdefault(cid, set()).add(nid)

    def _parse_gems_lua(self, path: Path) -> None:
        text = path.read_text(encoding="utf-8", errors="replace")
        gem_re = re.compile(r'\["([^"]+)"\]\s*=\s*\{(.*?)\n\t\},', re.DOTALL)
        for m in gem_re.finditer(text):
            game_id = m.group(1)
            body = m.group(2)
            name_m = re.search(r'name\s*=\s*"([^"]+)"', body)
            if not name_m:
                continue
            name = name_m.group(1)
            gem_type_m = re.search(r'gemType\s*=\s*"([^"]*)"', body)
            tag_str_m = re.search(r'tagString\s*=\s*"([^"]*)"', body)
            req_str = int(re.search(r"reqStr\s*=\s*(\d+)", body).group(1)) if re.search(r"reqStr\s*=\s*(\d+)", body) else 0
            req_dex = int(re.search(r"reqDex\s*=\s*(\d+)", body).group(1)) if re.search(r"reqDex\s*=\s*(\d+)", body) else 0
            req_int = int(re.search(r"reqInt\s*=\s*(\d+)", body).group(1)) if re.search(r"reqInt\s*=\s*(\d+)", body) else 0
            tier_m = re.search(r"Tier\s*=\s*(\d+)", body)
            tier = int(tier_m.group(1)) if tier_m else 1

            is_support = "Support" in game_id or "support = true" in body or (gem_type_m and gem_type_m.group(1) == "Support")

            if req_str >= req_dex and req_str >= req_int and req_str > 0:
                color = "str"
            elif req_dex >= req_str and req_dex >= req_int and req_dex > 0:
                color = "dex"
            elif req_int > 0:
                color = "int"
            else:
                color = "white"

            info = {
                "name": name,
                "color": color,
                "reqStr": req_str,
                "reqDex": req_dex,
                "reqInt": req_int,
                "gemType": gem_type_m.group(1) if gem_type_m else ("Support" if is_support else "Skill"),
                "tagString": tag_str_m.group(1) if tag_str_m else "",
                "isSupport": bool(is_support),
                "tier": tier,
                "sprite": self.find_icon_for_gem(name, bool(is_support)),
            }
            self.gems[name.lower()] = info
            # Também indexar sem sufixo romano " I", " II"
            base_name = re.sub(r"\s+(I|II|III)$", "", name).lower()
            if base_name not in self.gems:
                self.gems[base_name] = info

    def find_icon_for_gem(self, gem_name: str, is_support: bool = False) -> dict[str, int] | None:
        clean = re.sub(r"\s+(I|II|III)$", "", gem_name)
        low = clean.lower()
        norm = re.sub(r"[^a-z0-9]", "", low)
        if not norm:
            return None

        # 1. Busca exata por nome no sprite sheet
        candidates = [norm]
        if is_support:
            candidates.extend([norm + "support", "support" + norm])
        for c in candidates:
            if c in self.sprite_norm_index:
                return self.sprite_norm_index[c]

        # 2. Mapeamento temático direto para ícones REAIS do PoE 2 em skills.webp
        thematic_rules: list[tuple[tuple[str, ...], str]] = [
            (("parry", "deflect", "block"), "Art/2DArt/SkillIcons/passives/EnergyShieldRechargeDeflectNode.png"),
            (("bloodied", "haemorrhage", "lacerate", "puncture", "bleed", "blood"), "Art/2DArt/SkillIcons/passives/FasterBleeding2.png"),
            (("charged slash", "lightning", "spark", "shock", "innervate", "voltaic", "galvanic", "storm", "volt"), "Art/2DArt/SkillIcons/passives/lightningint.png"),
            (("sand scour", "sand"), "Art/2DArt/SkillIcons/passives/DiscipleoftheDjinn/SandDjinnExplosiveTeleport.png"),
            (("sword slash", "engage", "sword"), "Art/2DArt/SkillIcons/passives/MasterAtArms/MasterAtArmsRedblade1.png"),
            (("viper strike", "deadly ailment", "poison", "plague"), "Art/2DArt/SkillIcons/passives/Poison.png"),
            (("escalating poison", "pestilent", "unbound ailment"), "Art/2DArt/SkillIcons/passives/PathFinder/PathfinderEnemiesMultiplePoisons.png"),
            (("shroud", "volatile shade", "shadow", "stealth"), "Art/2DArt/SkillIcons/passives/Assassin/AssassinIntoTheShadows.png"),
            (("blade eruption", "blade of night", "ethereal knives", "whirling"), "Art/2DArt/SkillIcons/passives/BuriedBladesNotable.png"),
            (("dagger",), "Art/2DArt/SkillIcons/passives/MasterAtArms/MasterAtArmsDagger.png"),
            (("freezing trap", "ice bite", "ice strike", "cold infusion", "frost"), "Art/2DArt/SkillIcons/passives/colddamage.png"),
            (("shrapnel trap", "trap"), "Art/2DArt/SkillIcons/passives/trapdamage.png"),
            (("martial tempo", "attack speed", "tempo"), "Art/2DArt/SkillIcons/passives/attackspeed.png"),
            (("arcane tempo", "cast speed"), "Art/2DArt/SkillIcons/passives/castspeed.png"),
            (("multishot", "scattershot", "fork", "pierce", "acceleration", "barrage"), "Art/2DArt/SkillIcons/passives/projectilespeed.png"),
            (("fire", "flame", "ash", "ignite", "infernal", "arsonist"), "Art/2DArt/SkillIcons/passives/firedamage.png"),
            (("bow", "arrow"), "Art/2DArt/SkillIcons/passives/BowDamage.png"),
            (("crossbow", "fresh clip"), "Art/2DArt/SkillIcons/passives/CrossbowNotable.png"),
            (("crit", "ambush", "exploit weakness", "bullseye"), "Art/2DArt/SkillIcons/passives/CriticalStrikesNotable.png"),
            (("minion", "skeletal", "raging spirit", "feeding frenzy", "hellhound"), "Art/2DArt/SkillIcons/passives/miniondamageBlue.png"),
            (("chaos", "dot", "ailment"), "Art/2DArt/SkillIcons/passives/ChaosDamageOverTimeNotable.png"),
            (("primal armament", "elemental"), "Art/2DArt/SkillIcons/passives/ElementalDominion2.png"),
            (("concentrated", "controlled", "spell", "archmage", "mana"), "Art/2DArt/SkillIcons/passives/damagespells.png"),
            (("heft", "brutality", "stampede", "hammer", "slam", "close combat", "ruthless"), "Art/2DArt/SkillIcons/passives/2handeddamage.png"),
        ]
        for keywords, sprite_key in thematic_rules:
            if any(kw in low for kw in keywords) and sprite_key in self.sprites:
                return self.sprites[sprite_key]

        # 3. Busca parcial por substring
        for k, coords in self.sprite_norm_index.items():
            if len(norm) >= 5 and (norm in k or (len(k) >= 6 and k in norm)):
                return coords

        # 4. Fallback visual real do jogo (nunca sem ícone!)
        return self.sprites.get("Art/2DArt/SkillIcons/passives/BuriedBladesNode.png")

    def get_gem_info(self, gem_name: str, is_support: bool = False) -> dict[str, Any]:
        self.load()
        key = gem_name.lower().strip()
        base_key = re.sub(r"\s+(i|ii|iii)$", "", key)
        found = self.gems.get(key) or self.gems.get(base_key)
        icon_url = self.get_skill_icon_url(gem_name)
        if found:
            out = dict(found)
            if icon_url:
                out["iconUrl"] = icon_url
            return out
        # Fallback inteligente de cor por palavras-chave
        low = key
        if any(w in low for w in ("fire", "heft", "brutal", "rage", "fist", "slam", "blood", "bleed", "close combat", "ruthless", "aftershock", "martial")):
            color = "str" if "martial" not in low else "dex"
        elif any(w in low for w in ("poison", "viper", "arrow", "shot", "volley", "blade", "dagger", "tempo", "ailment", "shroud", "trap", "pierce", "fork", "multishot", "speed", "evasion", "wind", "ice bite")):
            color = "dex"
        elif any(w in low for w in ("spark", "arcane", "lightning", "cold", "spell", "mana", "minion", "curse", "concentrated", "controlled", "innervate", "persistence", "elemental", "primal")):
            color = "int"
        else:
            color = "dex"
        return {
            "name": gem_name,
            "color": color,
            "reqStr": 100 if color == "str" else 0,
            "reqDex": 100 if color == "dex" else 0,
            "reqInt": 100 if color == "int" else 0,
            "gemType": "Support" if is_support else "Skill",
            "tagString": "Gema de Suporte" if is_support else "Habilidade",
            "isSupport": is_support,
            "tier": 1,
            "sprite": self.find_icon_for_gem(gem_name, is_support),
            "iconUrl": icon_url,
        }

    def _load_skill_icon_slices(self) -> None:
        """Mapeia nomes de habilidades reais de PoE 2 para o índice no atlas gem-icons_64_64_BC1.dds.zst."""
        if not self.install_dir:
            return
        sa_path = self.install_dir / "Data" / "Skills" / "SkillAssets.lua"
        if not sa_path.exists():
            return
        try:
            sa_text = sa_path.read_text(encoding="utf-8", errors="replace")
        except Exception:
            return
        m = re.search(r'\["gem-icons_64_64_BC1\.dds\.zst"\]=\{(.*?)\n\t\t\}', sa_text, re.S)
        if not m:
            return
        icon_slices: dict[str, int] = {}
        for em in re.finditer(r'\["([^"]+)"\]\s*=\s*(\d+)', m.group(1)):
            icon_slices[em.group(1).lower()] = int(em.group(2))

        skill_to_slice: dict[str, int] = {}
        skill_icon_path: dict[str, str] = {}
        skills_dir = self.install_dir / "Data" / "Skills"
        for f in sorted(skills_dir.glob("*.lua")):
            if f.name == "SkillAssets.lua":
                continue
            try:
                txt = f.read_text(encoding="utf-8", errors="replace")
            except Exception:
                continue
            for sm in re.finditer(r'skills\["([^"]+)"\]\s*=\s*\{(.*?)(?=\nskills\[|\Z)', txt, re.S):
                blk = sm.group(2)
                nm = re.search(r'^\s*name\s*=\s*"([^"]+)"', blk, re.M)
                ic = re.search(r'^\s*icon\s*=\s*"([^"]+)"', blk, re.M)
                if not (nm and ic):
                    continue
                ic_low = ic.group(1).lower()
                s_idx = icon_slices.get(ic_low)
                if not s_idx:
                    continue
                sname = nm.group(1).lower().strip()
                prev_ic = skill_icon_path.get(sname, "")
                # Preferir variantes Sword/Duelist em vez de Buckler para habilidades compartilhadas como Parry
                prefer_new = (sname not in skill_to_slice) or (
                    "buckler" in prev_ic and "duelistparry" in ic_low
                )
                if prefer_new:
                    skill_to_slice[sname] = s_idx
                    skill_icon_path[sname] = ic_low

        self.skill_icon_slices = skill_to_slice

    def get_skill_icon_url(self, skill_name: str) -> str | None:
        if not skill_name:
            return None
        self.load()
        key = skill_name.lower().strip()
        base_key = re.sub(r"\s+(i|ii|iii)$", "", key)
        s_idx = self.skill_icon_slices.get(key) or self.skill_icon_slices.get(base_key)
        if s_idx:
            return f"/pob-assets/skill-icon/{s_idx}.png"
        return None

    def get_skill_icon_png(self, slice_idx: int) -> bytes | None:
        """Extrai o ícone real 64x64 PNG de gem-icons_64_64_BC1.dds.zst usando a zstd.dll do PoB 2."""
        if slice_idx < 1 or not self.install_dir:
            return None
        cached = self._skill_png_cache.get(slice_idx)
        if cached:
            return cached
        if self._skill_dds_bytes is None:
            zst_path = self.install_dir / "Data" / "Skills" / "gem-icons_64_64_BC1.dds.zst"
            zstd_dll = self.install_dir / "zstd.dll"
            if not zst_path.exists() or not zstd_dll.exists():
                return None
            try:
                lib = ctypes.CDLL(str(zstd_dll))
                raw = zst_path.read_bytes()
                lib.ZSTD_getFrameContentSize.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
                lib.ZSTD_getFrameContentSize.restype = ctypes.c_uint64
                lib.ZSTD_decompress.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p, ctypes.c_size_t]
                lib.ZSTD_decompress.restype = ctypes.c_size_t
                dsize = lib.ZSTD_getFrameContentSize(raw, len(raw))
                if dsize <= 0 or dsize > 32 * 1024 * 1024:
                    return None
                buf = ctypes.create_string_buffer(dsize)
                res = lib.ZSTD_decompress(buf, dsize, raw, len(raw))
                self._skill_dds_bytes = buf.raw[:res]
            except Exception:
                return None
        dds = self._skill_dds_bytes
        if not dds:
            return None
        # Cabeçalho DDS (128) + DX10 (20) = 148 bytes; cada fatia 64x64 BC1 c/ 7 mips = 2744 bytes
        offset = 148 + (slice_idx - 1) * 2744
        if offset + 2048 > len(dds):
            return None
        try:
            from PIL import Image  # type: ignore

            mip0 = dds[offset : offset + 2048]
            img = Image.frombytes("RGBA", (64, 64), mip0, "bcn", 1)
            out = io.BytesIO()
            img.save(out, format="PNG", optimize=True)
            png_bytes = out.getvalue()
            self._skill_png_cache[slice_idx] = png_bytes
            return png_bytes
        except Exception:
            return None

    def resolve_allocated_passives(self, node_ids: list[int]) -> list[dict[str, Any]]:
        self.load()
        out: list[dict[str, Any]] = []
        for nid in node_ids:
            node = self.nodes.get(nid)
            if node:
                out.append(node)
        # Notables e Keystones primeiro
        out.sort(key=lambda n: (not n["isKeystone"], not n["isNotable"], n["name"]))
        return out

    def enrich_build_items(self, build: dict[str, Any]) -> None:
        """Enriquece os modificadores dos itens equipados com Tiers e faixas oficiais de ModItem.lua."""
        self.load()
        seen_ids: set[int] = set()
        items: list[dict[str, Any]] = list((build.get("equipped") or {}).values())
        if build.get("primaryWeapon"):
            items.append(build["primaryWeapon"])
        if build.get("offhand"):
            items.append(build["offhand"])
        for it in items:
            if not it or id(it) in seen_ids:
                continue
            seen_ids.add(id(it))
            for dm in it.get("detailedMods") or []:
                if dm.get("affix") == "Implícito":
                    continue
                info = self.lookup_mod_info(dm.get("text", ""))
                if info:
                    dm["affix"] = info["affix"]
                    if not dm.get("tier"):
                        dm["tier"] = info["tier"]
                    dm["affixName"] = info["affixName"]
                    dm["range"] = info["range"]

    def recommend_passives(
        self,
        allocated_ids: list[int],
        class_name: str,
        ascendancy: str,
        weapon_type: str | None,
        affinities: list[str],
        main_skill: str,
        top_meta: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        Escaneia a árvore REAL do PoE 2 (tree.lua) e retorna os melhores Notables da árvore
        e da Ascendência que o jogador ainda NÃO alocou, comparando com a melhor build da comunidade!
        """
        self.load()
        alloc_set = set(allocated_ids)

        # Montar termos de busca ponderados com base na build real + melhor build da comunidade
        weights: dict[str, float] = {}
        w_low = (weapon_type or "").lower()
        ms_low = (main_skill or "").lower()
        aff_set = set(affinities or [])
        if top_meta:
            aff_set |= set(top_meta.get("affinities") or [])

        if w_low == "dagger" or "viper" in ms_low or "poison" in ms_low:
            weights.update({
                "poison": 5.0,
                "dagger": 5.0,
                "chaos damage": 4.0,
                "ailment": 3.5,
                "damage over time": 3.5,
                "critical": 3.0,
                "attack speed": 3.0,
                "stealth": 3.5,
                "evasion": 2.0,
                "energy shield": 1.8,
            })
        elif w_low == "bow":
            weights.update({
                "bow": 5.0, "projectile": 4.5, "lightning": 4.0, "attack speed": 3.5,
                "critical": 3.5, "elemental": 3.0, "evasion": 2.0, "quiver": 4.0,
            })
        elif w_low == "quarterstaff":
            weights.update({
                "quarterstaff": 5.5, "cold": 4.0, "freeze": 3.5, "critical": 4.0,
                "attack speed": 3.5, "elemental": 3.0, "evasion": 2.0, "energy shield": 2.5,
            })
        elif w_low == "crossbow":
            weights.update({
                "crossbow": 5.5, "projectile": 4.5, "reload": 4.5, "lightning": 3.5,
                "attack speed": 3.5, "elemental": 3.0,
            })
        elif w_low in ("two hand mace", "one hand mace"):
            weights.update({
                "mace": 5.5, "two handed": 4.5, "slam": 5.0, "physical": 4.0,
                "stun": 3.5, "aftershock": 5.0, "armour": 2.5, "melee": 3.0,
            })
        elif w_low in ("wand", "staff", "focus"):
            weights.update({
                "spell": 5.0, "lightning": 4.0, "mana": 4.5, "cast speed": 4.0,
                "energy shield": 3.0, "shock": 3.5,
            })
        elif w_low == "sceptre":
            weights.update({
                "minion": 6.0, "revive": 4.0, "spirit": 4.5, "energy shield": 2.5,
            })
        elif w_low == "spear":
            weights.update({
                "spear": 5.5, "accuracy": 4.5, "projectile": 4.0, "lightning": 4.0,
                "critical": 4.0, "attack speed": 3.5,
            })
        elif w_low == "talisman" or class_name.lower() == "druid":
            weights.update({
                "elemental": 5.0, "spell": 4.5, "lightning": 4.0, "fire": 4.0,
                "shapeshift": 4.0, "cast speed": 3.5, "attack damage": 3.0,
                "mana": 3.0, "energy shield": 2.5, "armour": 2.5, "totem": 2.5,
            })
        elif w_low in ("one hand sword", "two hand sword") or class_name.lower() == "duelist":
            weights.update({
                "sword": 5.5, "one handed": 4.0, "two handed": 3.5, "attack damage": 4.5,
                "attack speed": 4.0, "skill speed": 3.5, "lightning": 3.5, "bleed": 3.5,
                "critical": 3.5, "melee": 3.5, "evasion": 2.5, "armour": 2.5,
            })
        else:
            for a in aff_set:
                weights[a] = 3.5
            weights["critical"] = 2.5
            weights["attack speed"] = 2.5

        for a in aff_set:
            if a in ("poison", "chaos", "lightning", "cold", "fire", "physical", "crit", "minion", "spell"):
                key = "critical" if a == "crit" else a
                weights[key] = max(weights.get(key, 0.0), 3.2)

        # Ascendências ligadas à classe do jogador (100% alinhado com TreeData/1_0/tree.lua)
        class_asc_map = {
            "shadow": {"assassin", "infiltrator"},
            "ranger": {"deadeye", "pathfinder"},
            "monk": {"invoker", "acolyte of chayula", "martial artist"},
            "sorceress": {"stormweaver", "chronomancer", "disciple of varashta"},
            "mercenary": {"witchhunter", "gemling legionnaire", "tactician"},
            "warrior": {"titan", "warbringer", "smith of kitava"},
            "witch": {"infernalist", "blood mage", "lich", "abyssal lich"},
            "huntress": {"amazon", "ritualist", "spirit walker"},
            "druid": {"shaman", "oracle"},
            "duelist": {"master at arms", "knight"},
        }
        target_ascs = {ascendancy.lower()} if ascendancy and ascendancy.lower() != class_name.lower() else class_asc_map.get(class_name.lower(), set())

        scored_tree: list[tuple[float, dict[str, Any], list[str]]] = []
        scored_asc: list[tuple[float, dict[str, Any], list[str]]] = []

        for nid, node in self.nodes.items():
            if not (node["isNotable"] or node["isKeystone"]):
                continue
            if not node["stats"]:
                continue
            text_blob = (node["name"] + " " + " ".join(node["stats"])).lower()

            # Separar Ascendancy notables
            if node["ascendancyName"]:
                if node["ascendancyName"].lower() in target_ascs:
                    s = 2.0
                    matched: list[str] = []
                    for kw, w in weights.items():
                        if kw in text_blob:
                            s += w
                            matched.append(kw)
                    scored_asc.append((s, node, matched))
                continue

            if nid in alloc_set:
                continue

            # Evitar Keystones que alteram radicalmente a mecânica (ex: Hollow Palm / Blood Magic)
            if node["isKeystone"]:
                continue

            s = 0.0
            matched = []
            for kw, w in weights.items():
                if kw in text_blob:
                    s += w
                    matched.append(kw)
            if s >= 4.0:
                scored_tree.append((s, node, matched))

        # Calcular distância real em pontos (BFS) a partir das passivas já alocadas!
        dist_map, parent_map = self._bfs_from_allocated(allocated_ids)

        # Re-ranquear Notables da árvore combinando sinergia + proximidade real na árvore!
        reranked_tree: list[tuple[float, dict[str, Any], list[str], int]] = []
        for s, nd, matched in scored_tree:
            d = dist_map.get(nd["id"], 999)
            # Eficiência: recompensa muito Notables próximos (3-15 pontos)
            eff = (s * 12.0) / (d + 3.0) if d < 999 else s * 0.1
            reranked_tree.append((eff, nd, matched, d))
        reranked_tree.sort(key=lambda x: x[0], reverse=True)

        seen_names: set[str] = set()
        top_tree: list[dict[str, Any]] = []
        for eff, nd, matched, d in reranked_tree:
            if nd["name"] in seen_names:
                continue
            seen_names.add(nd["name"])
            entry = dict(nd)
            entry["score"] = round(eff, 1)
            entry["distance"] = d if d < 999 else None
            entry["matchedTags"] = matched[:4]
            entry["allocated"] = False
            entry["estDpsPct"] = self.estimate_passive_dps_pct(nd, weights)
            top_tree.append(entry)
            if len(top_tree) >= 12:
                break

        scored_asc.sort(key=lambda x: x[0], reverse=True)
        seen_asc: set[str] = set()
        top_asc: list[dict[str, Any]] = []
        for s, nd, matched in scored_asc:
            if nd["name"] in seen_asc:
                continue
            seen_asc.add(nd["name"])
            entry = dict(nd)
            entry["score"] = round(s, 1)
            entry["matchedTags"] = matched[:4]
            entry["allocated"] = nd["id"] in alloc_set
            entry["estDpsPct"] = self.estimate_passive_dps_pct(nd, weights)
            top_asc.append(entry)
            if len(top_asc) >= 6:
                break

        # Analisar passivas já alocadas: quais manter vs possíveis trocas (respec)
        allocated_resolved = self.resolve_allocated_passives(allocated_ids)
        for nd in allocated_resolved:
            txt = (nd["name"] + " " + " ".join(nd.get("stats") or [])).lower()
            if not nd.get("stats"):
                nd["advice"] = "start"
                nd["adviceText"] = "Nó inicial da classe"
            elif "strength" in txt and class_name.lower() in ("shadow", "ranger", "sorceress", "witch", "monk"):
                nd["advice"] = "swap"
                nd["adviceText"] = "Trocar por Destreza/Inteligência assim que não precisar de FOR para equipar itens"
            elif any(kw in txt for kw in weights.keys()) or "attack damage" in txt or "skill speed" in txt or "critical" in txt or "damage" in txt:
                nd["advice"] = "keep"
                nd["adviceText"] = "Ótima passiva para sua build — manter"
            else:
                nd["advice"] = "keep"
                nd["adviceText"] = "Nó de passagem útil"

        # Selecionar alvos iniciais próximos (até ~14 pontos) e gerar rota via engine unificada
        default_targets: list[int] = []
        budget = 0
        for nd in top_tree:
            d = nd.get("distance")
            if d is None or d > 12:
                continue
            if budget + d <= 16 or not default_targets:
                default_targets.append(nd["id"])
                budget += d
            if len(default_targets) >= 2:
                break

        mini_tree = self.compute_custom_route(allocated_ids, default_targets, removed_ids=None)

        aligned_count = sum(1 for nd in allocated_resolved if nd.get("advice") in ("keep", "start"))
        swap_count = sum(1 for nd in allocated_resolved if nd.get("advice") == "swap")
        total_alloc = max(1, len(allocated_resolved))
        alignment_pct = round((aligned_count / total_alloc) * 100)

        community_comparison = {
            "communityBuildName": (top_meta or {}).get("name") or f"Melhor Build {ascendancy or class_name}",
            "allocatedCount": len(allocated_resolved),
            "alignedCount": aligned_count,
            "swapCount": swap_count,
            "alignmentPct": alignment_pct,
            "nextTargets": [
                {
                    "id": nd["id"],
                    "name": nd["name"],
                    "distance": nd.get("distance"),
                    "estDpsPct": nd.get("estDpsPct", 6.0),
                }
                for nd in top_tree[:3]
            ],
        }

        return {
            "allocated": allocated_resolved,
            "recommendedTree": top_tree,
            "recommendedAscendancy": top_asc,
            "miniTree": mini_tree,
            "communityComparison": community_comparison,
        }

    def estimate_passive_dps_pct(self, node: dict[str, Any], weights: dict[str, float] | None = None) -> float:
        """Estima o ganho percentual de DPS de uma passiva a partir de seus stats reais."""
        stats_text = " ; ".join(node.get("stats") or []).lower()
        if not stats_text:
            return 0.0

        dps_pct = 0.0
        for m in re.finditer(r"(\d+(?:\.\d+)?)%\s+more\s+[^;]*(?:damage|speed)", stats_text):
            dps_pct += float(m.group(1)) * 0.85

        for m in re.finditer(r"(\d+(?:\.\d+)?)%\s+increased\s+(?:attack|skill|cast)\s+speed", stats_text):
            dps_pct += float(m.group(1)) * 0.55

        for m in re.finditer(
            r"(\d+(?:\.\d+)?)%\s+increased\s+[^;]*(?:poison|chaos|physical|elemental|attack|melee|projectile|spell|minion|dagger|bow|crossbow|quarterstaff|mace|spear|damage|ailment|magnitude)",
            stats_text,
        ):
            dps_pct += float(m.group(1)) * 0.25

        for m in re.finditer(r"(\d+(?:\.\d+)?)%\s+increased\s+critical\s+(?:hit\s+)?(?:chance|damage\s+bonus)", stats_text):
            dps_pct += float(m.group(1)) * 0.18

        if dps_pct == 0.0:
            if node.get("isNotable") and any(
                kw in stats_text for kw in ("poison", "damage", "faster", "critical", "impale", "shock", "ignite", "bleed", "stealth", "hit")
            ):
                dps_pct = 6.0
            else:
                return 0.0

        if node.get("isNotable") or node.get("ascendancyName"):
            return round(max(3.0, min(22.0, dps_pct)), 1)
        return round(max(1.0, min(8.0, dps_pct)), 1)

    def _bfs_from_allocated(self, allocated_ids: list[int]) -> tuple[dict[int, int], dict[int, int]]:
        dist: dict[int, int] = {}
        parent: dict[int, int] = {}
        q: deque[int] = deque()
        for nid in allocated_ids:
            if nid in self.nodes and not self.nodes[nid].get("ascendancyName"):
                dist[nid] = 0
                q.append(nid)
        while q:
            cur = q.popleft()
            cd = dist[cur]
            if cd >= 35:
                continue
            for nxt in self.adj.get(cur, ()):
                if nxt not in dist and nxt in self.nodes and not self.nodes[nxt].get("ascendancyName"):
                    dist[nxt] = cd + 1
                    parent[nxt] = cur
                    q.append(nxt)
        return dist, parent

    def compute_custom_route(
        self,
        allocated_ids: list[int],
        target_ids: list[int],
        removed_ids: list[int] | None = None,
    ) -> dict[str, Any]:
        """
        Planejador dinâmico multi-alvo: calcula o menor caminho conectado a partir das
        passivas atuais (removendo nós marcados para Respec) até os alvos selecionados.
        """
        self.load()
        removed_set = {int(x) for x in (removed_ids or [])}
        alloc_full = {
            int(nid)
            for nid in allocated_ids
            if int(nid) in self.nodes and not self.nodes[int(nid)].get("ascendancyName")
        }
        base_owned = alloc_full - removed_set
        if not base_owned and alloc_full:
            base_owned = set(alloc_full)
            removed_set = set()

        if not base_owned:
            return {
                "nodes": [],
                "edges": [],
                "pathOrder": [],
                "stepsDetail": [],
                "targets": [],
                "totalNewPoints": 0,
                "removedIds": [],
            }

        clean_targets: list[int] = []
        seen_t: set[int] = set()
        for tid in target_ids:
            tid_i = int(tid)
            if tid_i in self.nodes and not self.nodes[tid_i].get("ascendancyName") and tid_i not in seen_t:
                seen_t.add(tid_i)
                clean_targets.append(tid_i)

        current_owned = set(base_owned)
        planned_order: list[int] = []
        chosen_targets: list[dict[str, Any]] = []
        remaining = list(clean_targets)

        while remaining and len(planned_order) < 35:
            dist, parent = self._bfs_from_allocated(list(current_owned))
            best_tid = None
            best_dist = 999
            for tid in remaining:
                if tid in current_owned:
                    continue
                d = dist.get(tid, 999)
                if d < best_dist:
                    best_dist = d
                    best_tid = tid
            if best_tid is None or best_dist >= 999 or len(planned_order) + best_dist > 35:
                break
            remaining.remove(best_tid)

            step_path: list[int] = []
            cur = best_tid
            while cur in parent and cur not in current_owned:
                step_path.append(cur)
                cur = parent[cur]
            step_path.reverse()
            for nid in step_path:
                if nid not in current_owned:
                    current_owned.add(nid)
                    planned_order.append(nid)
            chosen_targets.append(
                {
                    "id": best_tid,
                    "name": self.nodes[best_tid]["name"],
                    "points": len(step_path),
                    "estDpsPct": self.estimate_passive_dps_pct(self.nodes[best_tid]),
                }
            )

        target_id_set = {t["id"] for t in chosen_targets}
        steps_detail: list[dict[str, Any]] = []
        for idx, nid in enumerate(planned_order, start=1):
            nd = self.nodes[nid]
            steps_detail.append(
                {
                    "step": idx,
                    "id": nid,
                    "name": nd["name"],
                    "isNotable": nd["isNotable"],
                    "isTarget": nid in target_id_set,
                    "stats": nd["stats"],
                    "sprite": nd.get("sprite"),
                    "estDpsPct": self.estimate_passive_dps_pct(nd),
                }
            )

        # Contexto espacial (2-3 saltos ao redor da árvore atual + caminho planejado)
        focus_set = set(alloc_full) | set(planned_order)
        context_set = set(focus_set)
        frontier = set(focus_set)
        hops = 2 if len(focus_set) > 25 else 3
        for _ in range(hops):
            next_frontier: set[int] = set()
            for nid in frontier:
                for nb in self.adj.get(nid, ()):
                    if nb not in context_set and nb in self.nodes and not self.nodes[nb].get("ascendancyName"):
                        context_set.add(nb)
                        next_frontier.add(nb)
            frontier = next_frontier

        path_step_idx = {nid: idx + 1 for idx, nid in enumerate(planned_order)}
        out_nodes: list[dict[str, Any]] = []
        for nid in context_set:
            nd = self.nodes[nid]
            if nid in removed_set:
                state = "removed"
            elif nid in base_owned:
                state = "allocated"
            elif nid in target_id_set:
                state = "target"
            elif nid in path_step_idx:
                state = "path"
            else:
                state = "context"
            out_nodes.append(
                {
                    "id": nid,
                    "name": nd["name"],
                    "x": nd["x"],
                    "y": nd["y"],
                    "isNotable": nd["isNotable"],
                    "isKeystone": nd["isKeystone"],
                    "stats": nd["stats"],
                    "sprite": nd.get("sprite"),
                    "state": state,
                    "step": path_step_idx.get(nid),
                    "estDpsPct": self.estimate_passive_dps_pct(nd),
                }
            )

        out_edges: list[dict[str, Any]] = []
        seen_edges: set[tuple[int, int]] = set()
        for nid in context_set:
            for nb in self.adj.get(nid, ()):
                if nb not in context_set:
                    continue
                edge_key = (min(nid, nb), max(nid, nb))
                if edge_key in seen_edges:
                    continue
                seen_edges.add(edge_key)
                if nid in base_owned and nb in base_owned:
                    etype = "allocated"
                elif (nid in focus_set and nb in focus_set) and (nid in path_step_idx or nb in path_step_idx):
                    etype = "path"
                else:
                    etype = "context"
                out_edges.append({"a": edge_key[0], "b": edge_key[1], "type": etype})

        return {
            "nodes": out_nodes,
            "edges": out_edges,
            "pathOrder": planned_order,
            "stepsDetail": steps_detail,
            "targets": chosen_targets,
            "totalNewPoints": len(planned_order),
            "removedIds": sorted(removed_set),
        }

    def search_passives(self, query: str, allocated_ids: list[int], limit: int = 18) -> list[dict[str, Any]]:
        """Busca rápida na árvore real do PoE 2 ordenando por Notables mais próximos."""
        self.load()
        q = query.strip().lower()
        if not q:
            return []
        dist_map, _ = self._bfs_from_allocated(allocated_ids)
        alloc_set = set(allocated_ids)
        matches: list[tuple[bool, int, str, dict[str, Any]]] = []
        for nid, nd in self.nodes.items():
            if nd.get("ascendancyName") or not nd.get("stats"):
                continue
            blob = (nd["name"] + " " + " ".join(nd["stats"])).lower()
            if q not in blob:
                continue
            d = dist_map.get(nid, 999)
            matches.append((not nd["isNotable"], d, nd["name"], nd))
        matches.sort(key=lambda x: (x[0], x[1], x[2]))
        out: list[dict[str, Any]] = []
        for _, d, _, nd in matches[:limit]:
            out.append(
                {
                    "id": nd["id"],
                    "name": nd["name"],
                    "isNotable": nd["isNotable"],
                    "stats": nd["stats"],
                    "sprite": nd.get("sprite"),
                    "distance": d if d < 999 else None,
                    "x": nd["x"],
                    "y": nd["y"],
                    "allocated": nd["id"] in alloc_set,
                    "estDpsPct": self.estimate_passive_dps_pct(nd),
                }
            )
        return out

    def analyze_diagnostics(self, build: dict[str, Any], top_meta: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Diagnóstico inteligente de equipamentos, resistências, arma e gemas."""
        self.load()
        diags: list[dict[str, Any]] = []
        equipped = build.get("equipped") or {}
        cls_low = (build.get("className") or "").lower()
        main_low = (build.get("mainSkill") or "").lower()
        w1 = build.get("primaryWeapon") or {}

        # Detectar importação mista no PoB 2 (ex: Duelista com itens/skills do Shadow não limpos)
        if cls_low == "duelist" and (w1.get("weaponType") == "Dagger" or main_low in ("viper strike", "pestilent volley", "shroud")):
            diags.append(
                {
                    "severity": "high",
                    "category": "Importação PoB 2",
                    "title": "Arquivo salvo como Duelist, mas com itens/skills do Shadow!",
                    "detail": "No Path of Building 2: clique em 'New' (canto superior esquerdo), vá em Import/Export Build, selecione seu Duelista, marque 'Delete existing items/skills' ao clicar em 'Items and Skills', e aperte Ctrl+S.",
                    "slot": "Weapon 1",
                }
            )
        slots_check = [
            ("Weapon 1", "Arma Principal"),
            ("Weapon 2", "Mão Secundária"),
            ("Helmet", "Elmo"),
            ("Body Armour", "Armadura"),
            ("Gloves", "Luvas"),
            ("Boots", "Botas"),
            ("Amulet", "Amuleto"),
            ("Ring 1", "Anel 1"),
            ("Ring 2", "Anel 2"),
            ("Belt", "Cinto"),
        ]
        empty_slots = [label for slot, label in slots_check if slot not in equipped]
        if empty_slots:
            diags.append(
                {
                    "severity": "high",
                    "category": "Equipamento",
                    "title": f"{len(empty_slots)} slot(s) vazio(s): {', '.join(empty_slots[:4])}",
                    "detail": "Qualquer item mágico/raro nesses espaços já dá Vida, Resistências ou Dano imediato.",
                    "slot": empty_slots[0],
                }
            )

        stats = build.get("stats") or {}
        low_res = []
        for key, label in (("fireRes", "Fogo"), ("coldRes", "Gelo"), ("lightRes", "Raio")):
            val = int(stats.get(key, 0) or 0)
            if val < 50:
                low_res.append(f"{label} ({val}%)")
        if low_res:
            diags.append(
                {
                    "severity": "high",
                    "category": "Sobrevivência",
                    "title": f"Resistências baixas: {', '.join(low_res)}",
                    "detail": "Tente buscar anéis, botas e cinto com Resistências Elementais (meta ideal: 75%).",
                    "slot": "Ring 2",
                }
            )

        offhand = build.get("offhand") or {}
        if offhand and top_meta:
            affs = set(top_meta.get("affinities") or [])
            off_mods = " ".join(offhand.get("mods") or []) + " " + (offhand.get("base") or "")
            if "poison" in affs and "elemental damage" in off_mods.lower():
                diags.append(
                    {
                        "severity": "medium",
                        "category": "Sinergia de Arma",
                        "title": "Mão secundária com dano Elemental não escala Poison",
                        "detail": "Poison escala com Physical Damage e Chaos Damage. Priorize adagas com alto dano Físico / Attack Speed / Crit.",
                        "slot": "Weapon 2",
                    }
                )

        if not diags:
            diags.append(
                {
                    "severity": "ok",
                    "category": "Build Saudável",
                    "title": "Equipamentos e base bem alinhados!",
                    "detail": "Foque agora nas gemas de reforço recomendadas e nos próximos Notables na Árvore de Passivas.",
                    "slot": None,
                }
            )
        return diags

    def enrich_skills_panel(
        self,
        skill_groups: list[dict[str, Any]],
        top_meta: dict[str, Any] | None = None,
        char_level: int = 1,
    ) -> dict[str, Any]:
        """
        Monta os dados do Painel de Habilidades no formato exato do Path of Exile 2:
        - Respeita o limite real de encaixes liberados no estágio atual (2 no começo; 3+ só com Jeweller's Orb)
        - Respeita a regra do PoE 2 de 1 gema de suporte única por personagem (sem duplicar entre skills)
        - Envia também futureSupports (slots 3-5 bloqueados até conseguir Jeweller's Orb)
        """
        self.load()
        ideal_map = (top_meta or {}).get("idealSupports", {}) if top_meta else {}
        ideal_lower_map = {k.lower(): v for k, v in ideal_map.items()}
        main_meta_skill = ((top_meta or {}).get("mainSkill") or "").lower()

        if char_level < 25:
            base_socket_cap = 2
        elif char_level < 45:
            base_socket_cap = 3
        elif char_level < 65:
            base_socket_cap = 4
        else:
            base_socket_cap = 5

        # Coletar todas as gemas de suporte já equipadas no personagem para não duplicar recomendações
        used_supports_global: set[str] = set()
        for sg in skill_groups:
            for g in sg.get("gems", []):
                if g.get("isSupport"):
                    used_supports_global.add(re.sub(r"\s+(i|ii|iii)$", "", g["name"].lower()).strip())

        # Ordenar skills para priorizar Principal / Main do Meta primeiro na escolha das gemas únicas
        ordered_groups = sorted(
            skill_groups,
            key=lambda sg: (
                not sg.get("isMain", False),
                (sg.get("activeSkill") or "").lower() != main_meta_skill,
                len([g for g in sg.get("gems", []) if g.get("isSupport")]),
            ),
        )

        str_count = 0
        dex_count = 0
        int_count = 0
        rows: list[dict[str, Any]] = []

        for sg in ordered_groups:
            active_name = sg.get("activeSkill", "")
            active_gem_raw = next((g for g in sg.get("gems", []) if not g.get("isSupport")), None)
            active_level = active_gem_raw.get("level", 1) if active_gem_raw else 1
            active_info = self.get_gem_info(active_name, is_support=False)

            equipped_supports: list[dict[str, Any]] = []
            equipped_names_lower: set[str] = set()
            for g in sg.get("gems", []):
                if not g.get("isSupport"):
                    continue
                ginfo = self.get_gem_info(g["name"], is_support=True)
                if ginfo["color"] == "str":
                    str_count += 1
                elif ginfo["color"] == "dex":
                    dex_count += 1
                elif ginfo["color"] == "int":
                    int_count += 1
                equipped_names_lower.add(re.sub(r"\s+(i|ii|iii)$", "", g["name"].lower()))
                equipped_supports.append(
                    {
                        "name": g["name"],
                        "level": g.get("level", 1),
                        "color": ginfo["color"],
                        "tagString": ginfo["tagString"],
                        "sprite": ginfo["sprite"],
                        "status": "equipped",
                        "reason": "Gema de suporte atualmente equipada no seu personagem.",
                        "gainPct": 0,
                    }
                )

            unlocked_sockets = max(base_socket_cap, len(equipped_supports))
            free_now = max(0, unlocked_sockets - len(equipped_supports))
            free_future = max(0, 5 - unlocked_sockets)

            # Sugerir suportes únicos (não usados em outra skill!) respeitando os encaixes livres agora vs futuros
            all_unique_recs: list[dict[str, Any]] = []
            for sup in ideal_lower_map.get(active_name.lower(), []):
                norm_sup = re.sub(r"\s+(i|ii|iii)$", "", sup["name"].lower()).strip()
                if norm_sup in equipped_names_lower or norm_sup in used_supports_global:
                    continue
                used_supports_global.add(norm_sup)
                sinfo = self.get_gem_info(sup["name"], is_support=True)
                all_unique_recs.append(
                    {
                        "name": sup["name"],
                        "level": 1,
                        "color": sinfo["color"],
                        "tagString": sinfo["tagString"],
                        "sprite": sinfo["sprite"],
                        "status": "recommended",
                        "reason": sup.get("reason", "Recomendado para maximizar DPS"),
                        "gainPct": round((sup.get("mult", 1.2) - 1.0) * 100),
                    }
                )

            recommended_now = all_unique_recs[:free_now]
            future_supports = all_unique_recs[free_now : free_now + free_future]

            rows.append(
                {
                    "activeSkill": active_name,
                    "level": active_level,
                    "isMain": sg.get("isMain", False),
                    "color": active_info["color"],
                    "gemType": active_info["gemType"],
                    "tagString": active_info["tagString"],
                    "sprite": active_info["sprite"],
                    "iconUrl": active_info.get("iconUrl"),
                    "unlockedSockets": unlocked_sockets,
                    "equippedSupports": equipped_supports,
                    "recommendedSupports": recommended_now,
                    "futureSupports": future_supports,
                }
            )

        # Skills de sinergia do meta que ainda não estão equipadas (com ícones reais)
        equipped_active_lower = {
            re.sub(r"\s+(i|ii|iii)$", "", (sg.get("activeSkill") or "").lower())
            for sg in skill_groups
        }
        missing_core_enriched: list[dict[str, Any]] = []
        for sk_name in (top_meta or {}).get("coreSkills", []):
            norm_sk = re.sub(r"\s+(i|ii|iii)$", "", sk_name.lower())
            if norm_sk in equipped_active_lower:
                continue
            sk_info = self.get_gem_info(sk_name, is_support=False)
            missing_core_enriched.append(
                {
                    "name": sk_name,
                    "color": sk_info["color"],
                    "gemType": sk_info["gemType"],
                    "tagString": sk_info["tagString"],
                    "sprite": sk_info["sprite"],
                    "iconUrl": sk_info.get("iconUrl"),
                    "gainPct": 18 if "herald" in norm_sk else 12,
                    "reason": f"Habilidade chave da build {top_meta.get('name', '')} ainda não equipada.",
                }
            )

        # Todas as skills principais do meta enriquecidas com ícones reais (para mostrar na Rotação de Combate)
        core_skills_enriched: list[dict[str, Any]] = []
        for sk_name in (top_meta or {}).get("coreSkills", []):
            sk_info = self.get_gem_info(sk_name, is_support=False)
            core_skills_enriched.append(
                {
                    "name": sk_name,
                    "color": sk_info["color"],
                    "gemType": sk_info["gemType"],
                    "tagString": sk_info["tagString"],
                    "sprite": sk_info["sprite"],
                    "iconUrl": sk_info.get("iconUrl"),
                }
            )

        # Skill principal primeiro (ou skill principal do meta se tiver recomendações)
        rows.sort(key=lambda r: (not r["isMain"], -(len(r["equippedSupports"]) + len(r["recommendedSupports"])), r["activeSkill"]))
        return {
            "rows": rows,
            "baseSocketCap": base_socket_cap,
            "capacity": {"str": str_count, "dex": dex_count, "int": int_count},
            "missingCoreSkillsEnriched": missing_core_enriched,
            "coreSkillsEnriched": core_skills_enriched,
        }


ASSET_STORE = PoB2AssetStore()
