/* ==========================================================================
   Path of Exile 2 — Build Advisor HUD Progressive Enhancements
   Defensively wraps existing globals without modifying index.html or server.py
   ========================================================================== */

(() => {
  "use strict";

  if (window.__poe2EnhancementsLoaded) return;
  window.__poe2EnhancementsLoaded = true;

  const QUICK_TREE_CHIPS = [
    "Poison",
    "Dagger",
    "Crit",
    "Attack Speed",
    "Chaos",
    "Evasion",
    "Energy Shield",
    "Life",
    "Bow",
    "Spell",
    "Minion",
  ];

  let hasSeenStatusResponse = false;
  let lastLiveGame = null;
  let toastTimer = null;
  let activeInputMode = "controller";
  try {
    const savedMode = localStorage.getItem("poe2_advisor_input_mode");
    if (savedMode === "kbm" || savedMode === "controller") activeInputMode = savedMode;
  } catch (_) {}

  function getAppState() {
    if (typeof appState !== "undefined") return appState;
    return window.appState || null;
  }

  function getNodeIndex() {
    if (typeof nodeIndex !== "undefined") return nodeIndex;
    return window.nodeIndex || null;
  }

  function esc(val) {
    if (typeof escapeHtml === "function") return escapeHtml(val);
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function fmt(n) {
    if (typeof fmtNum === "function") return fmtNum(n);
    if (n === undefined || n === null || Number.isNaN(Number(n))) return "0";
    return Number(n).toLocaleString("pt-BR");
  }

  function fmtOrbCompact(n) {
    const numVal = Number(n || 0);
    if (numVal >= 10000) {
      return `${(numVal / 1000).toFixed(1)}k`;
    }
    return fmt(numVal);
  }

  // ===== TOAST NOTIFICATION =====
  function showToast(message, isError = false) {
    let toast = document.getElementById("poe2Toast");
    if (!toast) {
      toast = document.createElement("div");
      toast.id = "poe2Toast";
      toast.className = "poe2-toast";
      toast.setAttribute("role", "status");
      toast.setAttribute("aria-live", "polite");
      document.body.appendChild(toast);
    }
    toast.textContent = message;
    toast.classList.toggle("is-error", Boolean(isError));
    toast.classList.add("show");
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      toast.classList.remove("show");
    }, 2800);
  }

  // ===== 1. POE 2 GLASS ORB WIDGET (VIDA / ES / MANA) =====
  function buildOrbHtml({ kind, label, value, fillPct, tooltipTitle, tooltipDetail }) {
    const clampedFill = Math.max(8, Math.min(96, Math.round(fillPct)));
    return `
      <div class="poe2-orb-wrap poe2-orb-wrap--${kind}" tabindex="0" aria-label="${esc(tooltipTitle)}: ${esc(fmt(value))}">
        <div class="poe2-orb poe2-orb--${kind}" style="--orb-fill: ${clampedFill}%;">
          <div class="poe2-orb-liquid"></div>
          <div class="poe2-orb-gloss"></div>
          <span class="poe2-orb-val">${esc(fmtOrbCompact(value))}</span>
        </div>
        <div class="poe2-orb-tip">
          <div class="poe2-orb-tip-title">${esc(tooltipTitle)}</div>
          <div>${esc(label)}: <strong>${esc(fmt(value))}</strong></div>
          ${tooltipDetail ? `<div class="muted" style="font-size:10.5px;margin-top:2px;">${esc(tooltipDetail)}</div>` : ""}
        </div>
      </div>
    `;
  }

  function renderGlassOrbsHud() {
    const hudBars = document.getElementById("hudBars");
    const state = getAppState();
    const build = state && state.build;
    if (!hudBars || !build) return;

    const s = build.stats || {};
    const life = Number(s.life || 0);
    const es = Number(s.energyShield || 0);
    const mana = Number(s.mana || 0);
    const ehp = life + es;

    const lifeFill = life > 0 ? 84 : 10;
    const esFill = es > 0 ? Math.max(22, Math.min(90, Math.round((es / Math.max(ehp, 1)) * 100))) : 8;
    const manaFill = mana > 0 ? 78 : 10;

    const orbsHtml = [
      buildOrbHtml({
        kind: "life",
        label: "Vida Máxima",
        value: life,
        fillPct: lifeFill,
        tooltipTitle: "Globo de Vida",
        tooltipDetail: `Pool total (Vida + ES): ${fmt(ehp)}`,
      }),
      buildOrbHtml({
        kind: "es",
        label: "Escudo de Energia",
        value: es,
        fillPct: esFill,
        tooltipTitle: "Escudo de Energia (ES)",
        tooltipDetail: es > 0 ? `${Math.round((es / Math.max(ehp, 1)) * 100)}% do EHP bruto` : "Sem ES equipado",
      }),
      buildOrbHtml({
        kind: "mana",
        label: "Mana Máxima",
        value: mana,
        fillPct: manaFill,
        tooltipTitle: "Globo de Mana",
        tooltipDetail: "Recurso de skills & aura",
      }),
    ].join("");

    const fireRes = s.fireRes ?? 0;
    const coldRes = s.coldRes ?? 0;
    const lightRes = s.lightRes ?? 0;

    hudBars.classList.add("poe2-orbs-enhanced");
    hudBars.innerHTML = `
      <div class="poe2-orbs-group" id="poe2GlassOrbs">${orbsHtml}</div>
      <span class="mini-orb-stat" style="color:var(--gold);">Res ${esc(fireRes)}/${esc(coldRes)}/${esc(lightRes)}%</span>
    `;
  }

  // ===== 2. QUICK FILTER CHIPS ON PASSIVE TREE =====
  function syncChipActiveState() {
    const input = document.getElementById("treeSearchInput");
    const bar = document.getElementById("poe2TreeQuickChips");
    if (!input || !bar) return;
    const current = input.value.trim().toLowerCase();
    bar.querySelectorAll(".poe2-chip").forEach((btn) => {
      const chipVal = (btn.dataset.chip || "").toLowerCase();
      btn.classList.toggle("active", Boolean(current && current === chipVal));
    });
  }

  function ensureTreeQuickChips() {
    const input = document.getElementById("treeSearchInput");
    if (!input || !input.parentElement) return;

    if (!input.dataset.poe2ChipBound) {
      input.dataset.poe2ChipBound = "1";
      input.addEventListener("input", syncChipActiveState);
    }

    if (document.getElementById("poe2TreeQuickChips")) {
      syncChipActiveState();
      return;
    }

    const bar = document.createElement("div");
    bar.id = "poe2TreeQuickChips";
    bar.className = "poe2-chip-bar";

    const label = document.createElement("span");
    label.className = "poe2-chip-label";
    label.textContent = "Filtros rápidos:";
    bar.appendChild(label);

    QUICK_TREE_CHIPS.forEach((term) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "poe2-chip";
      btn.dataset.chip = term;
      btn.textContent = term;
      btn.addEventListener("click", () => {
        const targetInput = document.getElementById("treeSearchInput");
        if (!targetInput) return;
        targetInput.value = term;
        syncChipActiveState();
        if (typeof searchPassivesNow === "function") {
          searchPassivesNow();
        } else if (typeof window.searchPassivesNow === "function") {
          window.searchPassivesNow();
        }
      });
      bar.appendChild(btn);
    });

    input.parentElement.insertAdjacentElement("afterend", bar);
    syncChipActiveState();
  }

  // ===== 3. NET PASSIVE POINTS BALANCE & COPY CHECKLIST =====
  function computePassiveBalance() {
    const state = getAppState();
    const mt = (state && state.passives && state.passives.miniTree) || {};
    const newPts = Number(
      mt.totalNewPoints !== undefined
        ? mt.totalNewPoints
        : Array.isArray(mt.stepsDetail)
          ? mt.stepsDetail.length
          : Array.isArray(mt.pathOrder)
            ? mt.pathOrder.length
            : 0
    );
    const removedList = Array.isArray(mt.removedIds) ? mt.removedIds : [];
    const respecPts = removedList.length || (state && state.removedPassiveIds ? state.removedPassiveIds.size : 0);
    const netPts = newPts - respecPts;
    return { newPts, respecPts, netPts, mt };
  }

  function getActiveMeta() {
    const state = getAppState();
    const matches = (state && state.metaMatches) || [];
    if (!matches.length) return { match: null, meta: null };
    const idx = Number(state.selectedMetaIndex || 0);
    const match = matches[idx] || matches[0];
    const meta = (match && (match.meta || match)) || null;
    return { match, meta };
  }

  function normalizeUniqueEntry(u) {
    if (!u) return null;
    if (typeof u === "string") {
      return { name: u.trim(), reason: "" };
    }
    if (typeof u === "object") {
      const name = String(u.name || u.item || u.title || "").trim();
      const reason = String(u.reason || u.note || u.description || u.desc || "").trim();
      const slot = String(u.slot || "").trim();
      if (!name && !reason) return null;
      return { name: name || "Unique Recomendado", reason, slot };
    }
    return null;
  }

  function buildChecklistText() {
    const state = getAppState();
    if (!state || !state.build) {
      return "";
    }
    const b = state.build;
    const { match, meta } = getActiveMeta();
    const { newPts, respecPts, netPts, mt } = computePassiveBalance();
    const idxMap = getNodeIndex();

    let dpsLine = "";
    if (typeof computeLiveDpsProjection === "function") {
      const proj = computeLiveDpsProjection();
      dpsLine = `DPS Simulado: ${fmt(proj.before)} -> ${fmt(proj.after)} (+${proj.gainPct}%)`;
    }

    const lines = [];
    lines.push(`=== CHECKLIST DA BUILD — ${b.sourceName || "Personagem"} (${b.ascendancy || b.className || "PoE2"} Nv. ${b.level || "?"}) ===`);
    if (meta) {
      const matchStr = match && match.matchPct !== undefined ? ` (${match.matchPct}% Match)` : "";
      lines.push(`Meta Referência: ${meta.name || "Meta"}${matchStr}${dpsLine ? " | " + dpsLine : ""}`);
    } else if (dpsLine) {
      lines.push(dpsLine);
    }
    lines.push("");

    // 1. Active Support Gems
    lines.push("[1] GEMAS DE SUPORTE ATIVAS (Simulador):");
    const activeSupports = [];
    const rows = (state.skillsPanel && state.skillsPanel.rows) || [];
    rows.forEach((row) => {
      (row.recommendedSupports || []).forEach((sup) => {
        const key = `${row.activeSkill}::${sup.name}`;
        if (state.activeSupportKeys && state.activeSupportKeys.has(key)) {
          activeSupports.push(`- ${sup.name} em ${row.activeSkill} (+${sup.gainPct ?? 20}% DPS)`);
        }
      });
    });
    if (activeSupports.length) {
      lines.push(...activeSupports);
    } else {
      lines.push("- Nenhuma gema de suporte ativada no simulador.");
    }
    lines.push("");

    // 2. Synergy Skills
    lines.push("[2] SKILLS DE SINERGIA:");
    const activeSynergies = [];
    const missingCore = (state.skillsPanel && state.skillsPanel.missingCoreSkillsEnriched) || [];
    missingCore.forEach((sk) => {
      if (state.activeSynergySkills && state.activeSynergySkills.has(sk.name)) {
        activeSynergies.push(`- ${sk.name} (+${sk.gainPct ?? 15}% DPS)`);
      }
    });
    if (!activeSynergies.length && state.activeSynergySkills && state.activeSynergySkills.size) {
      state.activeSynergySkills.forEach((skName) => activeSynergies.push(`- ${skName}`));
    }
    if (activeSynergies.length) {
      lines.push(...activeSynergies);
    } else {
      lines.push("- Nenhuma skill de sinergia selecionada.");
    }
    lines.push("");

    // 3. Target Passives in step order 1..N
    const netLabel = netPts > 0 ? `+${netPts}` : `${netPts}`;
    lines.push(`[3] ROTEIRO DE PASSIVAS (1..N) — +${newPts} novos pts | -${respecPts} respec = ${netLabel} pts líquidos:`);
    const steps = Array.isArray(mt.stepsDetail) ? mt.stepsDetail : [];
    if (steps.length) {
      steps.forEach((st, i) => {
        const stepNum = st.step ?? i + 1;
        const marker = st.isTarget ? "★ [ALVO] " : "";
        const stats = Array.isArray(st.stats) && st.stats.length ? ` (${st.stats.join(" | ")})` : "";
        lines.push(`${stepNum}. ${marker}${st.name || "Passiva #" + st.id}${stats}`);
      });
    } else if (Array.isArray(mt.pathOrder) && mt.pathOrder.length) {
      mt.pathOrder.forEach((nid, i) => {
        const nd = idxMap ? idxMap.get(Number(nid)) : null;
        const name = (nd && nd.name) || `Nó #${nid}`;
        const isTarget = state.selectedPassiveIds && state.selectedPassiveIds.has(Number(nid));
        lines.push(`${i + 1}. ${isTarget ? "★ [ALVO] " : ""}${name}`);
      });
    } else {
      lines.push("- Nenhuma passiva na rota atual.");
    }

    const respecIds = Array.isArray(mt.removedIds) && mt.removedIds.length
      ? mt.removedIds
      : state.removedPassiveIds
        ? Array.from(state.removedPassiveIds)
        : [];
    if (respecIds.length) {
      const respecNames = respecIds.map((nid) => {
        const nd = idxMap ? idxMap.get(Number(nid)) : null;
        return (nd && nd.name) || `Nó #${nid}`;
      });
      lines.push(`Respec marcado (${respecIds.length}): ${respecNames.join(", ")}`);
    }
    lines.push("");

    // 4. Key Uniques
    lines.push("[4] UNIQUES-CHAVE RECOMENDADOS:");
    const rawUniques = meta && Array.isArray(meta.keyUniques) ? meta.keyUniques : [];
    const parsedUniques = rawUniques.map(normalizeUniqueEntry).filter(Boolean);
    if (parsedUniques.length) {
      parsedUniques.forEach((uq) => {
        const slotTxt = uq.slot ? `[${uq.slot}] ` : "";
        const reasonTxt = uq.reason ? ` — ${uq.reason}` : "";
        lines.push(`- ${slotTxt}${uq.name}${reasonTxt}`);
      });
    } else {
      lines.push("- Nenhum unique-chave listado para este meta.");
    }

    return lines.join("\n");
  }

  async function copyChecklistToClipboard() {
    const text = buildChecklistText();
    if (!text) {
      showToast("Carregue uma build primeiro para copiar o checklist.", true);
      return;
    }

    try {
      if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
        await navigator.clipboard.writeText(text);
        showToast("✓ Checklist da build copiado para a área de transferência!");
        return;
      }
    } catch (_) {
      // Fallback to execCommand below
    }

    try {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      ta.style.top = "-9999px";
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand("copy");
      document.body.removeChild(ta);
      if (ok) {
        showToast("✓ Checklist da build copiado para a área de transferência!");
      } else {
        showToast("Não foi possível copiar automaticamente.", true);
      }
    } catch (_) {
      showToast("Erro ao acessar a área de transferência.", true);
    }
  }

  function renderTreeNetBalanceAndButton() {
    const titleEl = document.getElementById("treeRouteTitle");
    const searchInput = document.getElementById("treeSearchInput");
    const miniTreeBox = titleEl ? titleEl.closest(".minitree-box") : null;
    if (!miniTreeBox || !searchInput || !searchInput.parentElement) return;

    let toolbar = document.getElementById("poe2TreeToolbar");
    if (!toolbar) {
      toolbar = document.createElement("div");
      toolbar.id = "poe2TreeToolbar";
      toolbar.className = "poe2-tree-toolbar";

      const badge = document.createElement("span");
      badge.id = "poe2NetPointsBadge";
      badge.className = "poe2-net-badge is-zero";

      const btn = document.createElement("button");
      btn.type = "button";
      btn.id = "poe2CopyChecklistBtn";
      btn.className = "poe2-copy-btn";
      btn.textContent = "📋 Copiar Checklist da Build";
      btn.addEventListener("click", copyChecklistToClipboard);

      toolbar.appendChild(badge);
      toolbar.appendChild(btn);
      searchInput.parentElement.insertAdjacentElement("beforebegin", toolbar);
    }

    const badgeEl = document.getElementById("poe2NetPointsBadge");
    if (badgeEl) {
      const { newPts, respecPts, netPts } = computePassiveBalance();
      const netStr = netPts > 0 ? `+${netPts}` : `${netPts}`;
      badgeEl.textContent = `+${newPts} novos pts | -${respecPts} respec = ${netStr} pts líquidos`;
      badgeEl.classList.remove("is-positive", "is-negative", "is-zero");
      if (netPts > 0) badgeEl.classList.add("is-positive");
      else if (netPts < 0) badgeEl.classList.add("is-negative");
      else badgeEl.classList.add("is-zero");
    }
  }

  // ===== 4. COMBAT ROTATION & KEY UNIQUES CARD IN #scr-char =====
  function normalizeRotationStep(item) {
    if (item === null || item === undefined) return null;
    if (typeof item === "string") {
      const txt = item.trim().replace(/^\d+\.\s*/, "");
      return txt ? { title: "", detail: txt } : null;
    }
    if (typeof item === "object") {
      const title = String(item.skill || item.title || item.name || item.label || "").trim();
      const detail = String(
        item.action || item.desc || item.description || item.detail || item.text || item.note || item.reason || ""
      ).trim().replace(/^\d+\.\s*/, "");
      if (!title && !detail) return null;
      return { title, detail };
    }
    return null;
  }

  function inferStepKeybind(stepText, stepIdx, meta, mode) {
    const t = String(stepText || "").toLowerCase();
    const mainSk = (meta && meta.mainSkill ? meta.mainSkill : "").toLowerCase();
    const bossSk = (meta && meta.bossSkill ? meta.bossSkill : "").toLowerCase();

    const isBuffOrStealth = /(shroud|stealth|cry|curse|mark|flammability|conductivity|offering|parry|ghost dance|wind dancer|tempest|barrage|engage)/.test(t);
    const isTrapOrSetup = /(trap|orb|wall|flame wall|bell|totem)/.test(t);
    const isMoveOrDodge = /(dash|esquiva|dodge|whirling|flicker|leap|sprint|corra|recue|backflip|salte)/.test(t);
    const isMain = mainSk && t.includes(mainSk);
    const isBoss = bossSk && t.includes(bossSk);

    if (mode === "kbm") {
      if (isMain) return "RMB (Botão Dir.)";
      if (isBoss) return "Q";
      if (isTrapOrSetup) return stepIdx === 0 ? "E" : "R";
      if (isBuffOrStealth) return stepIdx <= 1 ? "T" : "MMB (Scroll)";
      if (isMoveOrDodge) return "Espaço / W";
      const fallbacks = ["E", "RMB (Botão Dir.)", "Q", "R"];
      return fallbacks[stepIdx % fallbacks.length];
    }

    // Controle Steam (X/Quadrado, Y/Triângulo, RB/R1, RT/R2, LT+X, L3/L5, L4/R4)
    if (isMain) return "RT (R2) / X";
    if (isBoss) return "Y (Triângulo)";
    if (isTrapOrSetup) return stepIdx === 0 ? "RB (R1)" : "LT + X";
    if (isBuffOrStealth) return stepIdx <= 1 ? "LT + Y" : "LB (L1)";
    if (isMoveOrDodge) return "B / L3 (L5)";
    const padFallbacks = ["RB (R1)", "RT (R2)", "LT + X", "Y (Triângulo)"];
    return padFallbacks[stepIdx % padFallbacks.length];
  }

  const SKILL_TOOLTIPS_PT = {
    "parry": { role: "Bloqueio / Postura (Aparar)", desc: "Prepara sua espada para aparar o próximo golpe e retaliar, deixando o inimigo vulnerável." },
    "engage": { role: "Golpe • Retorno (Consome Parry)", desc: "Desfere uma estocada com empurrão e atordoamento; ao atingir um inimigo aparado, explode em área e gera 1 Carga de Frenesi." },
    "charged slash": { role: "Principal • Raio & Área", desc: "Corte frontal que converte dano físico em Raio e dispara projéteis elétricos." },
    "sword slash": { role: "DPS Contínuo • Espada", desc: "Golpe rápido de espada; dispara ondas de choque, sangue ou discos de areia conforme a postura." },
    "bloodied blade": { role: "Canalizado • Sangue & Golpe", desc: "Avança girando em dois cortes; ao atingir um alvo aparado, consome a penalidade com corte extra." },
    "haemorrhage": { role: "Explosão de Bleed", desc: "Série de três cortes estendidos que abrem feridas e amplificam dano em alvos sangrando." },
    "sand scour": { role: "Canalizado • Areia & Stun", desc: "Recua lançando areia ao cortar para a frente, Cegando inimigos e causando Atordoamento Pesado." },
    "viper strike": { role: "Principal • Veneno", desc: "Dash corpo-a-corpo que aplica veneno concentrado no alvo." },
    "pestilent volley": { role: "Clear • Gas Cloud", desc: "Salta para trás atirando adagas que detonam nuvens tóxicas em alvos envenenados." },
    "shroud": { role: "Stealth & Ambush", desc: "Entra em furtividade preparando crítico garantido / bônus de emboscada." },
    "freezing trap": { role: "Armadilha • Freeze", desc: "Congela e desacelera chefes e packs com segurança." },
    "shrapnel trap": { role: "Armadilha • Burst", desc: "Detona estilhaços físicos causando dano extra e atordoamento." },
    "herald of thunder": { role: "Aura de Espírito • Raio", desc: "Invoca raios automáticos ao abater inimigos eletrificados." },
    "herald of plague": { role: "Aura de Espírito • Veneno", desc: "Espalha o veneno para inimigos próximos ao matar um alvo." },
    "herald of blood": { role: "Aura de Espírito • Sangue", desc: "Faz inimigos sangrando explodirem ao morrer." },
    "lacerate": { role: "Principal • Bleed", desc: "Corte duplo focado em causar Sangramento agravado." },
    "puncture": { role: "Boss • Bleed Pesado", desc: "Estocada única de altíssimo Bleeding para derreter chefes." },
    "volcano": { role: "Principal • Fogo & Área", desc: "Cria um vulcão que cospe projéteis flamejantes contínuos no grupo e chefes." },
    "lightning bolt": { role: "Spell • Raio & Choque", desc: "Dispara um raio concentrado de alto dano elétrico ideal para aplicar Shock." },
    "thunderstorm": { role: "Tempestade • Área", desc: "Conjura nuvem elétrica contínua causando dano e eletrificação em área." },
    "tornado": { role: "Controle • Elemental", desc: "Redemoinho móvel que absorve elementos e causa dano contínuo no caminho." },
    "entangle": { role: "Natureza • Controle", desc: "Prende os inimigos em raízes reduzindo velocidade e causando dano físico/chaos." },
    "spell totem": { role: "Totem • Suporte", desc: "Totem que conjura automaticamente suas magias enquanto você se movimenta." },
    "apocalypse": { role: "Ultimate • Shaman", desc: "Libera tempestade apocalíptica dos elementos acumulados em combate." },
    "furious slam": { role: "Urso • Impacto em Área", desc: "Golpe sísmico pesado em forma de Urso que esmaga packs inteiros." },
    "maul": { role: "Urso • Boss & Rage", desc: "Patada brutal gerando Rage e causando alto dano físico corpo a corpo." },
    "pounce": { role: "Lobo • Aproximação", desc: "Salto ágil até o alvo iniciando a rotação em forma de Lobo." },
    "rampage": { role: "Urso • Avanço Contínuo", desc: "Investida devastadora atropelando grupos de inimigos." },
    "lunar assault": { role: "Lobo • Gelo & Golpe", desc: "Combo rápido com dano de Cold e cortes lunares." },
    "align fate": { role: "Oracle • Buff Cósmico", desc: "Alinha ataques e magias para amplificar o burst da build." },
  };

  function collectKnownSkills(state) {
    const candidates = [];
    const pushCand = (item) => {
      if (!item || !item.name) return;
      if (!candidates.some((x) => x.name.toLowerCase() === item.name.toLowerCase())) {
        candidates.push(item);
      }
    };
    const rows = (state && state.skillsPanel && state.skillsPanel.rows) || [];
    rows.forEach((r) => pushCand({
      name: r.activeSkill,
      color: r.color || "dex",
      sprite: r.sprite || null,
      iconUrl: r.iconUrl || null,
      tags: r.tagString || r.gemType || "",
      level: r.level || null,
    }));
    const core = (state && state.skillsPanel && state.skillsPanel.coreSkillsEnriched) || [];
    core.forEach((c) => pushCand({
      name: c.name,
      color: c.color || "dex",
      sprite: c.sprite || null,
      iconUrl: c.iconUrl || null,
      tags: c.tagString || c.gemType || "",
      level: null,
    }));
    const missing = (state && state.skillsPanel && state.skillsPanel.missingCoreSkillsEnriched) || [];
    missing.forEach((c) => pushCand({
      name: c.name,
      color: c.color || "dex",
      sprite: c.sprite || null,
      iconUrl: c.iconUrl || null,
      tags: c.tagString || c.gemType || "",
      level: null,
    }));
    return candidates;
  }

  function findSkillInfoForText(state, meta, text) {
    const low = String(text || "").toLowerCase();
    const candidates = collectKnownSkills(state);
    // Match pelo skill que aparece primeiro no texto (ou nome mais longo)
    candidates.sort((a, b) => {
      const ia = low.indexOf((a.name || "").toLowerCase());
      const ib = low.indexOf((b.name || "").toLowerCase());
      if (ia !== -1 && ib !== -1 && ia !== ib) return ia - ib;
      return b.name.length - a.name.length;
    });
    let matched = candidates.find((c) => c.name && low.includes(c.name.toLowerCase())) || null;
    const tipKey = (matched && SKILL_TOOLTIPS_PT[matched.name.toLowerCase()])
      ? matched.name.toLowerCase()
      : Object.keys(SKILL_TOOLTIPS_PT)
          .filter((k) => low.includes(k))
          .sort((a, b) => low.indexOf(a) - low.indexOf(b) || b.length - a.length)[0];
    const tip = tipKey ? SKILL_TOOLTIPS_PT[tipKey] : null;
    if (!matched && tipKey) {
      matched = { name: tipKey, color: "str", sprite: null, iconUrl: null, tags: tip.role, level: null };
    }
    return { matched, tip };
  }

  function renderInlineSkillChip(info, displayText, bind) {
    const tip = SKILL_TOOLTIPS_PT[(info.name || "").toLowerCase()] || null;
    const ttTags = [info.level ? `Nv. ${info.level}` : "", info.tags || "", tip ? tip.role : ""].filter(Boolean).join(" • ");
    const ttDesc = (tip && tip.desc) || "";
    let iconInner;
    if (info.iconUrl) {
      iconInner = `<img src="${esc(info.iconUrl)}" alt="${esc(info.name || "")}">`;
    } else if (info.sprite) {
      const scale = 22 / Math.max(info.sprite.w || 49, 1);
      const dw = Math.round((info.sprite.w || 49) * scale);
      const dh = Math.round((info.sprite.h || 49) * scale);
      iconInner = `<span style="width:${dw}px;height:${dh}px;display:inline-block;overflow:hidden;flex-shrink:0;"><span class="passive-sprite" style="width:${info.sprite.w}px;height:${info.sprite.h}px;background-position:-${info.sprite.x}px -${info.sprite.y}px;transform-origin:0 0;transform:scale(${scale.toFixed(3)});display:block;"></span></span>`;
    } else {
      iconInner = esc((info.name || "?").slice(0, 2).toUpperCase());
    }
    return `<span class="poe2-inline-skill"
                  data-tt-title="${esc(info.name || displayText)}"
                  data-tt-tags="${esc(ttTags)}"
                  data-tt-desc="${esc(ttDesc)}"
                  data-tt-gain="${esc(bind ? "Botão sugerido: " + bind : "")}"
                  onmouseenter="event.stopPropagation();if(typeof triggerSlotTooltip==='function')triggerSlotTooltip(event,this)"
                  onmousemove="if(typeof movePoE2Tooltip==='function')movePoE2Tooltip(event)"
                  onmouseleave="if(typeof hidePoE2Tooltip==='function')hidePoE2Tooltip()"><strong class="poe2-inline-skill-name">${esc(displayText)}</strong><span class="poe2-inline-skill-icon ${esc(info.color || "dex")}">${iconInner}</span></span>`;
  }

  function renderRotationTextWithInlineIcons(text, state, bind) {
    const raw = String(text || "");
    if (!raw) return "";
    const candidates = collectKnownSkills(state);
    if (!candidates.length) return esc(raw);

    const byLow = new Map();
    candidates.forEach((c) => byLow.set(c.name.toLowerCase(), c));
    const namesSorted = Array.from(byLow.values())
      .map((c) => c.name)
      .filter((n) => n.length >= 3)
      .sort((a, b) => b.length - a.length);
    if (!namesSorted.length) return esc(raw);

    const escapedPat = namesSorted.map((n) => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|");
    const rx = new RegExp(`\\b(${escapedPat})\\b`, "gi");
    let out = "";
    let lastIdx = 0;
    let m;
    while ((m = rx.exec(raw)) !== null) {
      if (m.index > lastIdx) out += esc(raw.slice(lastIdx, m.index));
      const matchedName = m[0];
      const info = byLow.get(matchedName.toLowerCase());
      out += info ? renderInlineSkillChip(info, matchedName, bind) : esc(matchedName);
      lastIdx = m.index + matchedName.length;
    }
    if (lastIdx < raw.length) out += esc(raw.slice(lastIdx));
    return out;
  }

  function renderSkillMiniBadge(info, fallbackLabel) {
    if (!info) return "";
    if (info.iconUrl) {
      return `<div class="poe2-rot-skill-icon ${esc(info.color || "dex")}"><img src="${esc(info.iconUrl)}" alt="${esc(info.name || "")}"></div>`;
    }
    let sp;
    if (info.sprite) {
      const scale = 32 / Math.max(info.sprite.w || 49, 1);
      const dw = Math.round((info.sprite.w || 49) * scale);
      const dh = Math.round((info.sprite.h || 49) * scale);
      sp = `<span style="width:${dw}px;height:${dh}px;display:inline-block;overflow:hidden;flex-shrink:0;"><span class="passive-sprite" style="width:${info.sprite.w}px;height:${info.sprite.h}px;background-position:-${info.sprite.x}px -${info.sprite.y}px;transform-origin:0 0;transform:scale(${scale.toFixed(3)});display:block;"></span></span>`;
    } else {
      sp = esc((fallbackLabel || info.name || "?").slice(0, 2).toUpperCase());
    }
    return `<div class="poe2-rot-skill-icon ${esc(info.color || "dex")}">${sp}</div>`;
  }

  function buildFullKeybindMap(state, meta, mode) {
    const rows = (state && state.skillsPanel && state.skillsPanel.rows) || [];
    const mainSkill = (state && state.build && state.build.mainSkill) || (meta && meta.mainSkill) || "Skill Principal";
    const otherSkills = rows
      .map((r) => r.activeSkill)
      .filter((name) => name && name.toLowerCase() !== mainSkill.toLowerCase() && !/(dagger stab|default)/i.test(name));

    if (mode === "kbm") {
      const binds = [
        { action: "Mover / Interagir", key: "LMB (Botão Esq.)" },
        { action: mainSkill, key: "RMB (Botão Dir.)" },
        { action: otherSkills[0] || (meta && meta.bossSkill) || "Skill Boss / Clear", key: "Q" },
        { action: otherSkills[1] || "Trap / Setup / Orb", key: "E" },
        { action: otherSkills[2] || "Buff / Maldição / Cry", key: "R" },
        { action: otherSkills[3] || "Stealth / Mobilidade", key: "T" },
        { action: "Esquiva / Corrida (segurar)", key: "Espaço" },
        { action: "Frasco Vida / Mana", key: "1 / 2" },
      ];
      return binds;
    }

    return [
      { action: mainSkill, key: "RT (R2) / X" },
      { action: otherSkills[0] || (meta && meta.bossSkill) || "Skill Boss / Clear", key: "Y (Triângulo)" },
      { action: otherSkills[1] || "Trap / Setup / Orb", key: "RB (R1)" },
      { action: otherSkills[2] || "Buff / Stealth / Cry", key: "LT + Y" },
      { action: otherSkills[3] || "Skill Auxiliar 2", key: "LT + X" },
      { action: "Esquiva / Corrida (segurar)", key: "B / L3 (ou L5)" },
      { action: "Frasco de Vida", key: "L4 (D-Pad ⬅)" },
      { action: "Frasco de Mana", key: "R4 (D-Pad ➡)" },
      { action: "2ª Barra de Skills (Hold)", key: "LT (ou R5)" },
    ];
  }

  function renderMouseSvg(side) {
    const lFill = side === "left" ? "#f4c96b" : "#3a3022";
    const rFill = side === "right" ? "#f4c96b" : "#3a3022";
    const mFill = side === "mid" ? "#f4c96b" : "#8a7554";
    return `<svg width="13" height="16" viewBox="0 0 14 18" style="vertical-align:middle;"><rect x="1" y="1" width="12" height="16" rx="6" fill="#18130d" stroke="#b88f4c" stroke-width="1.3"/><path d="M1 7 A6 6 0 0 1 7 1 L7 8 L1 8 Z" fill="${lFill}"/><path d="M7 1 A6 6 0 0 1 13 7 L13 8 L7 8 Z" fill="${rFill}"/><rect x="6" y="3" width="2" height="4" rx="1" fill="${mFill}"/></svg>`;
  }

  function renderInputGlyphHtml(bindStr, mode) {
    const raw = String(bindStr || "").trim();
    if (!raw) return "";

    if (mode === "kbm") {
      const parts = raw.split(/\s*\/\s*/);
      return `<span class="poe2-glyph-seq">${parts
        .map((p) => {
          const low = p.toLowerCase();
          if (low.includes("lmb")) return `<span class="kbm-cap">${renderMouseSvg("left")} Esq</span>`;
          if (low.includes("rmb")) return `<span class="kbm-cap">${renderMouseSvg("right")} Dir</span>`;
          if (low.includes("mmb")) return `<span class="kbm-cap">${renderMouseSvg("mid")} Scroll</span>`;
          if (low.includes("espaço")) return `<span class="kbm-cap">␣ Espaço</span>`;
          return `<span class="kbm-cap">${esc(p)}</span>`;
        })
        .join('<span class="poe2-glyph-plus">/</span>')}</span>`;
    }

    // Controle Steam: tokens ricos com ícones de face, bumpers, triggers, analógico e paddles
    const tokens = raw.split(/\s*(\+|\/|\(|\))\s*/).filter((t) => t && t.trim() && t !== "(" && t !== ")");
    const rendered = tokens.map((tok) => {
      const u = tok.trim().toUpperCase();
      if (u === "+") return `<span class="poe2-glyph-plus">+</span>`;
      if (u === "/") return `<span class="poe2-glyph-plus">/</span>`;
      if (u === "A") return `<span class="gpad-face btn-a" title="A / X (PS)">A</span>`;
      if (u === "B") return `<span class="gpad-face btn-b" title="B / Círculo (PS)">B</span>`;
      if (u === "X") return `<span class="gpad-face btn-x" title="X / Quadrado (PS)">X</span>`;
      if (u === "Y") return `<span class="gpad-face btn-y" title="Y / Triângulo (PS)">Y</span>`;
      if (u === "TRIÂNGULO") return `<span class="gpad-face btn-y" title="Triângulo">△</span>`;
      if (u === "QUADRADO") return `<span class="gpad-face btn-x" title="Quadrado">□</span>`;
      if (u === "CÍRCULO") return `<span class="gpad-face btn-b" title="Círculo">○</span>`;
      if (u === "RB" || u === "R1" || u === "LB" || u === "L1") return `<span class="gpad-bumper">${esc(u)}</span>`;
      if (u === "RT" || u === "R2" || u === "LT" || u === "L2") return `<span class="gpad-trigger">${esc(u)}</span>`;
      if (u === "L3" || u === "R3") return `<span class="gpad-stick">${esc(u)}</span>`;
      if (u === "L4" || u === "L5" || u === "R4" || u === "R5") return `<span class="gpad-paddle">${esc(u)}</span>`;
      if (u.startsWith("OU ")) {
        const sub = u.slice(3).trim();
        if (["L4", "L5", "R4", "R5"].includes(sub)) return `<span class="poe2-glyph-plus">ou</span><span class="gpad-paddle">${esc(sub)}</span>`;
      }
      return `<span class="gpad-bumper" style="border-color:#6d604b;color:#dcd2bf;">${esc(tok.trim())}</span>`;
    });
    return `<span class="poe2-glyph-seq">${rendered.join("")}</span>`;
  }

  window.setPoe2InputMode = function setPoe2InputMode(mode) {
    if (mode !== "kbm" && mode !== "controller") return;
    activeInputMode = mode;
    try {
      localStorage.setItem("poe2_advisor_input_mode", mode);
    } catch (_) {}
    renderMetaCombatAndUniquesCard();
  };

  function renderMetaCombatAndUniquesCard() {
    const simToggles = document.getElementById("simTogglesContainer");
    const simCard = simToggles ? simToggles.closest(".card") : null;
    const rightCol = simCard ? simCard.parentElement : document.querySelector("#scr-char .grid-personagem > div:nth-child(2)");
    if (!rightCol) return;

    let card = document.getElementById("poe2MetaGuideCard");
    if (!card) {
      card = document.createElement("div");
      card.id = "poe2MetaGuideCard";
      card.className = "card poe2-meta-guide-card";
      if (simCard && simCard.parentElement === rightCol) {
        simCard.insertAdjacentElement("afterend", card);
      } else {
        rightCol.appendChild(card);
      }
    }

    const state = getAppState();
    const { match, meta } = getActiveMeta();
    if (!meta) {
      card.innerHTML = `
        <h2><span>Rotação de Combate &amp; Uniques-Chave</span><span class="pill">Meta</span></h2>
        <div class="muted">Carregue uma build para visualizar a rotação de combate, teclas e controle Steam recomendados.</div>
      `;
      return;
    }

    const rawRotation = Array.isArray(meta.combatRotation) ? meta.combatRotation : [];
    const rotationSteps = rawRotation.map(normalizeRotationStep).filter(Boolean);

    const rawUniques = Array.isArray(meta.keyUniques) ? meta.keyUniques : [];
    const uniques = rawUniques.map(normalizeUniqueEntry).filter(Boolean);

    const isPad = activeInputMode === "controller";
    const rotationHtml = rotationSteps.length
      ? `<div class="poe2-rotation-list">${rotationSteps
          .map(
            (st, idx) => {
              const fullTxt = `${st.title} ${st.detail}`;
              const bind = inferStepKeybind(fullTxt, idx, meta, activeInputMode);
              const { matched, tip } = findSkillInfoForText(state, meta, fullTxt);
              const ttTitle = matched ? matched.name : `Passo ${idx + 1}`;
              const ttTags = [matched && matched.level ? `Nv. ${matched.level}` : "", matched && matched.tags ? matched.tags : "", tip ? tip.role : ""].filter(Boolean).join(" • ");
              const ttDesc = (tip && tip.desc) || st.detail || "";
              return `
          <div class="poe2-rotation-step"
               data-tt-title="${esc(ttTitle)}"
               data-tt-tags="${esc(ttTags)}"
               data-tt-desc="${esc(ttDesc)}"
               data-tt-gain="${esc("Botão sugerido: " + bind)}"
               onmouseenter="if(typeof triggerSlotTooltip==='function')triggerSlotTooltip(event,this)"
               onmousemove="if(typeof movePoE2Tooltip==='function')movePoE2Tooltip(event)"
               onmouseleave="if(typeof hidePoE2Tooltip==='function')hidePoE2Tooltip()">
            <div class="poe2-step-badge">${idx + 1}</div>
              ${matched ? renderSkillMiniBadge(matched, matched.name) : ""}
            <div class="poe2-step-body">
              ${st.title ? `<span class="poe2-step-title">${esc(st.title)}:</span>` : ""}
              <span>${renderRotationTextWithInlineIcons(st.detail || st.title, state, bind)}</span>
              ${tip ? `<div><span class="poe2-rot-skill-tag">${esc(matched ? matched.name : "")} • ${esc(tip.role)} — ${esc(tip.desc)}</span></div>` : ""}
            </div>
            <span style="margin-left:auto;flex-shrink:0;" title="${esc(bind)}">${renderInputGlyphHtml(bind, activeInputMode)}</span>
          </div>`;
            }
          )
          .join("")}</div>`
      : `<div class="muted" style="font-size:12px;">
          ${meta.playstyle ? esc(meta.playstyle) : "Nenhuma rotação passo-a-passo cadastrada para esta build meta."}
        </div>`;

    const bindMap = buildFullKeybindMap(state, meta, activeInputMode);
    const bindGridHtml = `
      <div class="poe2-bind-grid">
        ${bindMap
          .map((b) => {
            const { matched, tip } = findSkillInfoForText(state, meta, b.action);
            const ttTags = [matched && matched.tags ? matched.tags : "", tip ? tip.role : ""].filter(Boolean).join(" • ");
            const ttDesc = (tip && tip.desc) || `Ação recomendada no botão ${b.key}`;
            return `
          <div class="poe2-bind-chip"
               data-tt-title="${esc(b.action)}"
               data-tt-tags="${esc(ttTags)}"
               data-tt-desc="${esc(ttDesc)}"
               data-tt-gain="${esc("Atalho: " + b.key)}"
               onmouseenter="if(typeof triggerSlotTooltip==='function')triggerSlotTooltip(event,this)"
               onmousemove="if(typeof movePoE2Tooltip==='function')movePoE2Tooltip(event)"
               onmouseleave="if(typeof hidePoE2Tooltip==='function')hidePoE2Tooltip()">
            ${matched ? renderSkillMiniBadge(matched, b.action) : ""}
            <span class="poe2-bind-action" title="${esc(b.action)}">${esc(b.action)}</span>
            <span style="flex-shrink:0;" title="${esc(b.key)}">${renderInputGlyphHtml(b.key, activeInputMode)}</span>
          </div>`;
          })
          .join("")}
      </div>
      ${
        isPad
          ? `<div class="poe2-steam-tip"><strong>Dica Steam Input:</strong> Mapeie <strong>L3</strong> (ou <strong>L5</strong>) → <code>B/Círculo</code> para correr/esquivar sem tirar o dedão do analógico; <strong>L4</strong> → <code>D-Pad ⬅</code> (Vida); <strong>R4</strong> → <code>D-Pad ➡</code> (Mana); <strong>R5</strong> → <code>LT/L2</code> (2ª barra de skills).</div>`
          : `<div class="poe2-steam-tip"><strong>Dica Teclado &amp; Mouse:</strong> Deixe sua skill principal no <strong>Botão Direito (RMB)</strong>, setup/armadilhas em <strong>Q / E / R</strong> próximas ao dedão/indicador e <strong>Espaço</strong> para Esquiva/Corrida rápida.</div>`
      }
    `;

    const uniquesHtml = uniques.length
      ? `<div class="poe2-uniques-grid">${uniques
          .map(
            (uq) => `
          <div class="poe2-unique-item">
            <div class="poe2-unique-name">${uq.slot ? `[${esc(uq.slot)}] ` : ""}${esc(uq.name)}</div>
            ${uq.reason ? `<div class="poe2-unique-reason">${esc(uq.reason)}</div>` : ""}
          </div>`
          )
          .join("")}</div>`
      : `<div class="muted" style="font-size:12px;">Nenhum unique obrigatório listado — priorize itens raros alinhados aos status da build.</div>`;

    const matchBadge = match && match.matchPct !== undefined ? `${match.matchPct}% Match` : meta.tier ? `Tier ${meta.tier}` : "Meta";

    card.innerHTML = `
      <h2>
        <span>Rotação de Combate, Teclas &amp; Uniques</span>
        <span class="pill purple">${esc(matchBadge)}</span>
      </h2>
      <div class="poe2-meta-subtitle">Plano ativo: <strong style="color:var(--gold);">${esc(meta.name || "Meta Build")}</strong></div>
      <div class="poe2-rot-header">
        <div class="poe2-subhead">⚔ Rotação de Combate</div>
        <div class="poe2-input-switch" role="group" aria-label="Modo de controle">
          <button type="button" class="poe2-input-btn ${!isPad ? "active" : ""}" onclick="setPoe2InputMode('kbm')">⌨ Teclado &amp; Mouse</button>
          <button type="button" class="poe2-input-btn ${isPad ? "active" : ""}" onclick="setPoe2InputMode('controller')">🎮 Controle Steam</button>
        </div>
      </div>
      ${rotationHtml}
      <div class="poe2-subhead" style="margin-top:12px;">${isPad ? "🎮 Melhor Combinação de Botões (Controle Steam)" : "⌨ Teclas Recomendadas (Teclado & Mouse)"}</div>
      ${bindGridHtml}
      <div class="poe2-subhead">✦ Uniques-Chave Recomendados</div>
      ${uniquesHtml}
    `;
  }

  // ===== 5. GAME STATUS INDICATOR PILL (/api/status) =====
  function getOrCreateGameStatusPill() {
    const hudRight = document.querySelector("header.hud-bar .hud-right");
    if (!hudRight) return null;

    let pill = document.getElementById("poe2GameStatusPill");
    if (!pill) {
      pill = document.createElement("div");
      pill.id = "poe2GameStatusPill";
      pill.className = "poe2-game-pill is-stopped";
      pill.title = "Verificando status do Path of Exile 2...";
      pill.innerHTML = `<span class="poe2-status-dot"></span><span class="poe2-status-text">Verificando PoE 2...</span>`;
      hudRight.insertBefore(pill, hudRight.firstChild);
    }
    return pill;
  }

  function ensureGameStatusPill() {
    const pill = getOrCreateGameStatusPill();
    if (pill && lastLiveGame) {
      applyLiveGameToPill(lastLiveGame);
    }
    return pill;
  }

  function applyLiveGameToPill(lg) {
    const pill = getOrCreateGameStatusPill();
    if (!pill) return;
    const running = Boolean(lg && lg.gameRunning);
    pill.classList.toggle("is-running", running);
    pill.classList.toggle("is-stopped", !running);
    const textEl = pill.querySelector(".poe2-status-text");
    if (textEl) {
      textEl.textContent = running ? "PoE 2 Aberto" : "PoE 2 Fechado";
    }
    const details = [];
    details.push(running ? "Path of Exile 2 em execução" : "Path of Exile 2 não detectado");
    if (lg && lg.currentArea) details.push(`Área: ${lg.currentArea}`);
    if (lg && lg.latestLevel) details.push(`Nível no log: ${lg.latestLevel}`);
    pill.title = details.join(" • ");
  }

  function updateGameStatusFromData(data) {
    if (!data || typeof data !== "object") return;
    hasSeenStatusResponse = true;
    lastLiveGame = data.liveGame || {};
    applyLiveGameToPill(lastLiveGame);
  }
  window.updateGameStatusFromData = updateGameStatusFromData;

  function installStatusInterceptor() {
    // Leitura direta via window.__lastStatusData e fetch direto sem res.clone() (evita race condition)
    if (window.__lastStatusData) {
      updateGameStatusFromData(window.__lastStatusData);
    }
  }

  // ===== SAFE FUNCTION WRAPPERS =====
  function wrapGlobalFn(fnName, afterHook) {
    const orig = window[fnName];
    if (typeof orig !== "function" || orig.__poe2Wrapped) return;
    const wrapped = function (...args) {
      const result = orig.apply(this, args);
      if (result && typeof result.then === "function") {
        return result.then((val) => {
          try {
            afterHook(args, val);
          } catch (err) {
            console.error(`[PoE2 Enhancements] ${fnName} hook error:`, err);
          }
          return val;
        });
      }
      try {
        afterHook(args, result);
      } catch (err) {
        console.error(`[PoE2 Enhancements] ${fnName} hook error:`, err);
      }
      return result;
    };
    wrapped.__poe2Wrapped = true;
    window[fnName] = wrapped;
  }

  function initEnhancements() {
    installStatusInterceptor();
    ensureGameStatusPill();
    ensureTreeQuickChips();
    renderTreeNetBalanceAndButton();
    renderGlassOrbsHud();
    renderMetaCombatAndUniquesCard();

    wrapGlobalFn("renderTopHud", () => {
      renderGlassOrbsHud();
      ensureGameStatusPill();
    });

    wrapGlobalFn("renderPassiveTreeScreen", () => {
      ensureTreeQuickChips();
      renderTreeNetBalanceAndButton();
    });

    wrapGlobalFn("renderSimulatorAndToggles", () => {
      renderMetaCombatAndUniquesCard();
    });

    wrapGlobalFn("renderAllScreens", () => {
      ensureGameStatusPill();
      renderGlassOrbsHud();
      ensureTreeQuickChips();
      renderTreeNetBalanceAndButton();
      renderMetaCombatAndUniquesCard();
    });

    wrapGlobalFn("refreshStatus", () => {
      ensureGameStatusPill();
    });

    // Buscar /api/status diretamente (sem res.clone) caso __lastStatusData ainda não exista
    if (!hasSeenStatusResponse && typeof window.fetch === "function") {
      window.fetch("/api/status")
        .then((r) => (r && r.ok ? r.json() : null))
        .then((d) => { if (d) updateGameStatusFromData(d); })
        .catch(() => {});
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initEnhancements);
  } else {
    initEnhancements();
  }
})();
