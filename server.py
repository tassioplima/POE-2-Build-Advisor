"""
PoE 2 Build Advisor - Servidor Web Local (Zero dependências externas, Python 3.12)
Serve a interface web em http://127.0.0.1:8765 e expõe endpoints REST para:
- Listar e ler builds locais do Path of Building 2 (.xml)
- Decodificar e analisar códigos PoB / links pobb.in
- Comparar build local vs catálogo meta (Maxroll / Mobalytics / poe.ninja)
- Comparar build local vs build da internet (PoB vs PoB)
- Analisar armas/itens colados via Ctrl+C do Path of Exile 2 (ou lidos direto do clipboard do Windows)
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import urllib.parse
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

from daily_meta import (
    get_daily_meta,
    match_daily_guides_for_build,
    start_daily_meta_scheduler,
)
from meta_builds import (
    META_BUILDS,
    compare_build_with_meta,
    compare_two_pob_builds,
    recommend_best_skills_for_weapon,
)
from parsers import (
    decode_pob_code,
    find_pob2_build_dirs,
    list_local_pob2_builds,
    parse_item_text,
    parse_pob_xml,
    read_live_game_status,
)
from pob_assets import ASSET_STORE

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
PORT = 18765


def build_full_analysis_payload(build: dict[str, Any]) -> dict[str, Any]:
    """Monta resposta unificada de análise (meta, passivas, skills, arma, tiers e meta diário)."""
    ASSET_STORE.enrich_build_items(build)
    meta_matches = compare_build_with_meta(build)
    top_meta = meta_matches[0]["meta"] if meta_matches else None
    weapon = build.get("primaryWeapon") or {}
    weapon_rec = (
        recommend_best_skills_for_weapon(weapon, build.get("mainSupports"))
        if build.get("primaryWeapon")
        else None
    )
    passives = ASSET_STORE.recommend_passives(
        build.get("passiveNodes") or [],
        build.get("className") or "",
        build.get("ascendancy") or "",
        weapon.get("weaponType"),
        weapon.get("affinities") or [],
        build.get("mainSkill") or "",
        top_meta=top_meta,
    )
    skills_panel = ASSET_STORE.enrich_skills_panel(
        build.get("skillGroups") or [],
        top_meta,
        char_level=int(build.get("level") or 1),
    )
    diagnostics = ASSET_STORE.analyze_diagnostics(build, top_meta)
    daily_meta = match_daily_guides_for_build(get_daily_meta(force_refresh=False), build)
    return {
        "build": build,
        "metaMatches": meta_matches,
        "weaponRecommendations": weapon_rec,
        "passives": passives,
        "skillsPanel": skills_panel,
        "diagnostics": diagnostics,
        "dailyMeta": daily_meta,
    }


def read_windows_clipboard() -> str:
    """Lê o texto atual da área de transferência do Windows via PowerShell (somente leitura)."""
    try:
        out = subprocess.check_output(
            ["powershell", "-NoProfile", "-Command", "Get-Clipboard -Raw"],
            stderr=subprocess.DEVNULL,
            timeout=3,
        )
        return out.decode("utf-8", errors="replace").strip()
    except Exception:
        return ""


class AdvisorHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # Log limpo no console
        sys.stdout.write(f"[PoE2 Advisor] {self.address_string()} - {format % args}\n")

    def _send_json(self, payload: Any, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, path: Path, content_type: str, cache_seconds: int = 0) -> None:
        if not path.exists() or not path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Arquivo não encontrado")
            return
        data = path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        if cache_seconds > 0:
            self.send_header("Cache-Control", f"public, max-age={cache_seconds}")
        else:
            self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length < 0 or length > 5 * 1024 * 1024:
            raise ValueError("Payload excede o limite máximo permitido (5 MB).")
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8", errors="replace"))

    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]

        if path == "/" or path == "/index.html":
            self._send_file(STATIC_DIR / "index.html", "text/html; charset=utf-8")
            return
        if path == "/pob-assets/skills.webp":
            ASSET_STORE.load()
            if ASSET_STORE.skills_webp and ASSET_STORE.skills_webp.exists():
                self._send_file(ASSET_STORE.skills_webp, "image/webp", cache_seconds=86400)
            else:
                self.send_error(HTTPStatus.NOT_FOUND, "skills.webp não encontrado")
            return
        if path.startswith("/pob-assets/tree-img/"):
            ASSET_STORE.load()
            fname = path[len("/pob-assets/tree-img/") :]
            if ".." not in fname and re.fullmatch(r"[A-Za-z0-9_.-]+\.(webp|png)", fname) and ASSET_STORE.tree_dir:
                tree_root = ASSET_STORE.tree_dir.resolve()
                target = (tree_root / fname).resolve()
                if target.parent == tree_root and target.exists():
                    ctype = "image/webp" if fname.endswith(".webp") else "image/png"
                    self._send_file(target, ctype, cache_seconds=86400)
                    return
            self.send_error(HTTPStatus.NOT_FOUND, "Tree asset não encontrado")
            return
        if path.startswith("/pob-assets/bg/"):
            ASSET_STORE.load()
            slug = path[len("/pob-assets/bg/") :]
            if slug.endswith(".webp"):
                cls_name = slug[: -len(".webp")]
                if re.fullmatch(r"[a-z]+", cls_name) and ASSET_STORE.tree_dir:
                    target = ASSET_STORE.tree_dir / f"background-{cls_name}.webp"
                    if target.exists():
                        self._send_file(target, "image/webp", cache_seconds=86400)
                        return
            self.send_error(HTTPStatus.NOT_FOUND, "Background não encontrado")
            return
        if path.startswith("/pob-assets/skill-icon/"):
            ASSET_STORE.load()
            fname = path[len("/pob-assets/skill-icon/") :]
            m_icon = re.fullmatch(r"(\d+)\.png", fname)
            if m_icon:
                png = ASSET_STORE.get_skill_icon_png(int(m_icon.group(1)))
                if png:
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", "image/png")
                    self.send_header("Content-Length", str(len(png)))
                    self.send_header("Cache-Control", "public, max-age=86400")
                    self.end_headers()
                    self.wfile.write(png)
                    return
            self.send_error(HTTPStatus.NOT_FOUND, "Ícone de skill não encontrado")
            return
        if path.startswith("/pob-assets/ui/"):
            ASSET_STORE.load()
            fname = path[len("/pob-assets/ui/") :]
            if ".." not in fname and re.fullmatch(r"[A-Za-z0-9_.-]+\.png", fname) and ASSET_STORE.install_dir:
                assets_root = (ASSET_STORE.install_dir / "Assets").resolve()
                target = (assets_root / fname).resolve()
                if target.parent == assets_root and target.exists():
                    self._send_file(target, "image/png", cache_seconds=86400)
                    return
            self.send_error(HTTPStatus.NOT_FOUND, "UI Asset não encontrado")
            return
        if path.startswith("/static/"):
            fname = path[len("/static/") :]
            if ".." not in fname and re.fullmatch(r"[A-Za-z0-9_.-]+\.(css|js)", fname):
                static_root = STATIC_DIR.resolve()
                target = (static_root / fname).resolve()
                if target.parent == static_root and target.exists():
                    ctype = "text/css; charset=utf-8" if fname.endswith(".css") else "application/javascript; charset=utf-8"
                    self._send_file(target, ctype)
                    return
            self.send_error(HTTPStatus.NOT_FOUND, "Static asset não encontrado")
            return
        if path == "/api/status":
            dirs = [str(d) for d in find_pob2_build_dirs()]
            builds = list_local_pob2_builds()
            live_game = read_live_game_status()
            self._send_json(
                {
                    "ok": True,
                    "pobDirs": dirs,
                    "localBuilds": builds,
                    "metaCount": len(META_BUILDS),
                    "liveGame": live_game,
                }
            )
            return
        if path == "/api/meta":
            self._send_json({"metaBuilds": META_BUILDS, "dailyMeta": get_daily_meta(force_refresh=False)})
            return
        if path == "/api/daily-meta":
            self._send_json(get_daily_meta(force_refresh=False))
            return
        if path == "/api/item-art":
            qs = urllib.parse.parse_qs(self.path.split("?", 1)[1] if "?" in self.path else "")
            name = (qs.get("name") or [""])[0]
            base = (qs.get("base") or [""])[0]
            wtype = (qs.get("wtype") or [""])[0]
            art = ASSET_STORE.get_item_art_bytes(name, base, wtype or None)
            if art:
                data, ctype = art
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "public, max-age=86400")
                self.end_headers()
                self.wfile.write(data)
            else:
                self.send_error(HTTPStatus.NOT_FOUND, "Arte do item não encontrada")
            return
        if path == "/api/clipboard":
            clip = read_windows_clipboard()
            looks_like_item = ("Item Class:" in clip) or ("Rarity:" in clip)
            parsed = parse_item_text(clip) if looks_like_item else None
            rec = recommend_best_skills_for_weapon(parsed) if parsed and parsed.get("weaponType") else None
            self._send_json(
                {
                    "raw": clip,
                    "looksLikeItem": looks_like_item,
                    "item": parsed,
                    "recommendations": rec,
                }
            )
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Rota não encontrada")

    def do_POST(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        try:
            body = self._read_json_body()
        except Exception as exc:
            self._send_json({"error": f"JSON inválido: {exc}"}, status=400)
            return

        try:
            if path == "/api/load-local-build":
                raw_path = str(body.get("path") or "").strip()
                if not raw_path:
                    self._send_json({"error": "Caminho do arquivo não informado."}, status=400)
                    return
                file_path = Path(raw_path).resolve()
                allowed_dirs = [d.resolve() for d in find_pob2_build_dirs()]
                is_allowed = any(
                    d == file_path or d in file_path.parents for d in allowed_dirs
                )
                if not is_allowed:
                    self._send_json({"error": "Acesso permitido apenas à pasta de builds do PoB 2."}, status=403)
                    return
                if not file_path.exists() or file_path.suffix.lower() != ".xml":
                    self._send_json({"error": "Arquivo .xml do PoB 2 não encontrado."}, status=404)
                    return
                xml_text = file_path.read_text(encoding="utf-8", errors="replace")
                build = parse_pob_xml(xml_text, source_name=file_path.stem)
                self._send_json(build_full_analysis_payload(build))
                return

            if path == "/api/parse-pob":
                code = body.get("code", "")
                name = body.get("name", "Build Importada")
                xml_text = decode_pob_code(code)
                build = parse_pob_xml(xml_text, source_name=name)
                self._send_json(build_full_analysis_payload(build))
                return

            if path == "/api/route-passives":
                allocated_ids = [int(x) for x in (body.get("allocatedIds") or [])]
                target_ids = [int(x) for x in (body.get("targetIds") or [])]
                removed_ids = [int(x) for x in (body.get("removedIds") or [])]
                route = ASSET_STORE.compute_custom_route(allocated_ids, target_ids, removed_ids)
                self._send_json({"miniTree": route})
                return

            if path == "/api/search-passives":
                query = str(body.get("query") or "")
                allocated_ids = [int(x) for x in (body.get("allocatedIds") or [])]
                results = ASSET_STORE.search_passives(query, allocated_ids, limit=20)
                self._send_json({"results": results})
                return

            if path == "/api/daily-meta/refresh":
                daily_raw = get_daily_meta(force_refresh=True)
                matched = match_daily_guides_for_build(daily_raw, body.get("build"))
                self._send_json({"dailyMeta": matched})
                return

            if path == "/api/compare-pob":
                local_build = body.get("localBuild")
                target_code = body.get("targetCode", "")
                if not local_build:
                    self._send_json({"error": "Carregue primeiro a sua build local."}, status=400)
                    return
                target_xml = decode_pob_code(target_code)
                target_build = parse_pob_xml(target_xml, source_name="Build da Internet (PoB)")
                diff = compare_two_pob_builds(local_build, target_build)
                self._send_json({"targetBuild": target_build, "comparison": diff})
                return

            if path == "/api/analyze-item":
                raw_text = body.get("text", "")
                current_weapon = body.get("currentWeapon")
                current_supports = body.get("currentSupports") or []
                if not raw_text.strip():
                    self._send_json({"error": "Cole o texto do item copiado com Ctrl+C no PoE 2."}, status=400)
                    return
                item = parse_item_text(raw_text)
                rec = recommend_best_skills_for_weapon(item, current_supports)
                delta = None
                if current_weapon and current_weapon.get("totalDps", 0) > 0 and item.get("totalDps", 0) > 0:
                    cur_dps = float(current_weapon["totalDps"])
                    new_dps = float(item["totalDps"])
                    delta = {
                        "diffDps": round(new_dps - cur_dps, 1),
                        "diffPct": round(((new_dps - cur_dps) / cur_dps) * 100, 1),
                    }
                self._send_json({"item": item, "recommendations": rec, "deltaVsCurrent": delta})
                return

            self._send_json({"error": "Endpoint desconhecido"}, status=404)
        except ValueError as exc:
            self._send_json({"error": str(exc)}, status=400)
        except Exception as exc:
            self._send_json({"error": f"Erro interno: {exc}"}, status=500)


def main() -> None:
    server = None
    chosen_port = PORT
    for candidate in range(PORT, PORT + 40):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", candidate), AdvisorHandler)
            chosen_port = candidate
            break
        except OSError:
            continue
    if server is None:
        raise RuntimeError("Não foi possível encontrar uma porta livre entre 18765 e 18804.")

    url = f"http://127.0.0.1:{chosen_port}"
    ASSET_STORE.load()
    start_daily_meta_scheduler()
    print(f"PoE 2 Build Advisor rodando em {url} (cache carregado: {len(ASSET_STORE.nodes)} passivas, {len(ASSET_STORE.mod_tiers)} tiers)", flush=True)
    if "--no-browser" not in sys.argv:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando servidor...")
        server.server_close()


if __name__ == "__main__":
    main()
