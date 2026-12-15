"""
Base de conhecimento de builds meta do Path of Exile 2, linhas de desenvolvimento
(Campanha -> Early Maps -> Endgame), motor de comparação (PoB vs Meta / PoB vs PoB)
e recomendador de skills e gemas de suporte de maior DPS para a arma/build local.
"""

from __future__ import annotations

from typing import Any


META_BUILDS: list[dict[str, Any]] = [
    {
        "id": "shadow-viper-strike-assassin",
        "name": "Viper Strike / Pestilent Volley Assassin (Poison Crit)",
        "className": "Shadow",
        "ascendancy": "Assassin",
        "weaponTypes": ["Dagger"],
        "affinities": ["physical", "chaos", "poison", "crit", "attack_speed", "melee"],
        "tier": "S",
        "playstyle": "Stealth (Shroud) -> dash com Viper Strike para aplicar veneno pesado -> backflip com Pestilent Volley explodindo Gas Clouds + derreter bosses com Crítico/Veneno",
        "mainSkill": "Viper Strike",
        "bossSkill": "Pestilent Volley",
        "coreSkills": ["Viper Strike", "Pestilent Volley", "Shroud", "Herald of Plague", "Viper's Bite", "Whirling Blades"],
        "idealSupports": {
            "Viper Strike": [
                {"name": "Escalating Poison", "mult": 1.28, "reason": "Aumenta a magnitude do veneno a cada stack — núcleo de DPS do Viper Strike"},
                {"name": "Deadly Ailments", "mult": 1.30, "reason": "+30% More Damage with Ailments — maior multiplicador puro para Poison DoT"},
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed — empilha veneno muito mais rápido antes de expirar"},
                {"name": "Unbound Ailments", "mult": 1.24, "reason": "Aumenta duração e magnitude do veneno em bosses"},
                {"name": "Blade Eruption", "mult": 1.22, "reason": "Explosão adicional de lâminas excelente no early/mid game"},
            ],
            "Pestilent Volley": [
                {"name": "Multishot", "mult": 1.32, "reason": "Lança projéteis extras para detonar mais Gas Clouds no pack inteiro"},
                {"name": "Exploit Weakness", "mult": 1.26, "reason": "Multiplica o dano ao consumir/interagir com alvos já envenenados"},
                {"name": "Deadly Ailments", "mult": 1.30, "reason": "Aumenta muito o dano do veneno espalhado pelas nuvens de gás"},
            ],
        },
        "weaponPriorities": [
            "Duas Adagas rápidas (Daggers / Crone Knife -> Cinquedea no endgame) com alto Physical Damage",
            "Increased Attack Speed % e +Critical Hit Chance % local (escala Assassin)",
            "Added Physical / Chaos Damage to Attacks e Poison Magnitude / DoT Multiplier",
            "Evite misturar dano elemental puro (Fire/Cold/Light) se focar 100% em Poison — Poison escala com Physical + Chaos!",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Combo Shroud (Stealth) -> Viper Strike (Escalating Poison + Blade Eruption) -> Pestilent Volley (Multishot) para limpar packs; priorize Adagas com alto Physical Damage"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Ativar Herald of Plague + Viper's Bite (Necrotic Poison), trocar suportes para Deadly Ailments + Martial Tempo, pegar nós de Dagger/Poison/Evasion+ES"},
            {"stage": "Endgame (Lv 78+)", "focus": "Dual Cinquedea com alto Phys/Crit/Impale + Cospri's Will + escalar First Blood / Bloodstalker / Dark Fortune no Assassin"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Assassin&skills=Viper+Strike",
            "maxroll": "https://maxroll.gg/poe2/build-guides",
            "mobalytics": "https://mobalytics.gg/poe-2/builds",
        },
        "combatRotation": [
            "1. Ative Shroud (Stealth) antes de engajar o pack ou boss para garantir dano crítico inicial",
            "2. Dê dash com Viper Strike para empilhar veneno pesado e ativar Gas Clouds",
            "3. Dê backflip com Pestilent Volley explodindo as Gas Clouds em cadeia",
            "4. Em bosses, mantenha Viper's Bite ativo e reaplique Shroud no cooldown",
        ],
        "keyUniques": [
            {"name": "Cospri's Will", "reason": "Permite que maldições ignorem Hexproof e garante Poison extra em alvos amaldiçoados"},
            {"name": "Snakebite", "reason": "Aumenta fortemente o dano e duração de Poison por Frenzy Charge acumulada"},
            {"name": "Ming's Heart", "reason": "Adiciona enorme porcentagem de dano físico extra como Chaos para escalar Poison"},
        ],
    },
    {
        "id": "shadow-infiltrator-poison-traps",
        "name": "Poison Dagger & Traps Infiltrator",
        "className": "Shadow",
        "ascendancy": "Infiltrator",
        "weaponTypes": ["Dagger"],
        "affinities": ["physical", "chaos", "poison", "cold", "crit", "attack_speed"],
        "tier": "S",
        "playstyle": "Super fluido para leveling e mapas densos: combina Shroud, Viper Strike, Pestilent Volley e Traps (Freezing/Shrapnel Trap) com controle total da luta",
        "mainSkill": "Viper Strike",
        "bossSkill": "Pestilent Volley",
        "coreSkills": ["Viper Strike", "Pestilent Volley", "Shroud", "Freezing Trap", "Shrapnel Trap", "Herald of Plague"],
        "idealSupports": {
            "Viper Strike": [
                {"name": "Escalating Poison", "mult": 1.28, "reason": "Escala o veneno progressivamente nos golpes"},
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed — muito mais fluido no melee"},
                {"name": "Deadly Ailments", "mult": 1.30, "reason": "+30% More Poison Damage"},
                {"name": "Blade Eruption", "mult": 1.22, "reason": "Excelente burst em área durante a campanha"},
            ],
        },
        "weaponPriorities": [
            "Adagas rápidas com alto Physical Damage + Attack Speed",
            "Chaos/Poison Magnitude e Critical Hit Chance %",
            "Evasion + Energy Shield nos equipamentos defensivos",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Usar Freezing Trap para controle + Shroud -> Viper Strike -> Pestilent Volley (Multishot) para limpar rápido"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Pegar Expert Planning e Leave No Trace no Infiltrator + Herald of Plague para explosões em cadeia"},
            {"stage": "Endgame (Lv 78+)", "focus": "Adagas endgame com alto pDPS/Chaos + Viper's Bite para derreter bosses pinnacle"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Infiltrator&skills=Viper+Strike",
            "maxroll": "https://maxroll.gg/poe2/build-guides",
            "mobalytics": "https://mobalytics.gg/poe-2/builds",
        },
        "combatRotation": [
            "1. Lance Freezing Trap para travar e resfriar o grupo ou boss",
            "2. Use Shroud para ganhar Stealth e entre com Viper Strike aplicando veneno",
            "3. Solte Shrapnel Trap no pé do alvo para burst físico/veneno simultâneo",
            "4. Finalize com Pestilent Volley detonando Gas Clouds e ativando Herald of Plague",
        ],
        "keyUniques": [
            {"name": "Snakebite", "reason": "Escala velocidade de ataque e magnitude de Poison com Frenzy Charges"},
            {"name": "Ming's Heart", "reason": "Converte parte do poder físico em Chaos extra massivo para Poison"},
            {"name": "Ghostwrithe", "reason": "Excelente sobrevivência convertendo parte da Vida em Energy Shield para Infiltrator"},
        ],
    },
    {
        "id": "deadeye-lightning-arrow",
        "name": "Lightning Arrow Deadeye",
        "className": "Ranger",
        "ascendancy": "Deadeye",
        "weaponTypes": ["Bow"],
        "affinities": ["lightning", "elemental", "projectile", "crit", "attack_speed"],
        "tier": "S",
        "playstyle": "Clear ultrarrápido de mapa + single-target explosivo com Lightning Rod",
        "mainSkill": "Lightning Arrow",
        "bossSkill": "Lightning Rod",
        "coreSkills": ["Lightning Arrow", "Lightning Rod", "Herald of Thunder", "Wind Dancer", "Orb of Storms", "Voltaic Mark"],
        "idealSupports": {
            "Lightning Arrow": [
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed — maior escalador de DPS constante com arco"},
                {"name": "Primal Armament", "mult": 1.25, "reason": "+25% More Weapon Elemental Damage — multiplica direto o eDPS do arco"},
                {"name": "Lightning Infusion", "mult": 1.22, "reason": "Adiciona 25% do dano como Lightning extra (ótimo sinergia com Shock)"},
                {"name": "Innervate", "mult": 1.20, "reason": "Gera dano flat de Lightning ao matar inimigos com Shock"},
                {"name": "Ambush", "mult": 1.18, "reason": "Aumenta muito a chance de Crítico no primeiro hit para one-shot em packs"},
            ],
            "Lightning Rod": [
                {"name": "Scattershot", "mult": 1.35, "reason": "Dispara 3 rods de uma vez para detonação em cadeia no boss"},
                {"name": "Concentrated Effect", "mult": 1.30, "reason": "+30% More Area Damage em bosses"},
                {"name": "Lightning Infusion", "mult": 1.22, "reason": "Multiplica o burst de raio das explosões"},
                {"name": "Primal Armament", "mult": 1.25, "reason": "Escala direto com o dano elemental do arco"},
            ],
        },
        "weaponPriorities": [
            "Alto eDPS / pDPS (Dualstring Bow com +1 Projectile implícito)",
            "Added Lightning / Cold Damage to Attacks",
            "Increased Physical Damage % + Flat Physical (converte para Lightning)",
            "Attack Speed % e +Level of Projectile Skills (no Quiver/Arco)",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Arco com alto flat Physical/Lightning + Lightning Arrow + Lightning Rod + Martial Tempo"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Trocar para Dualstring Bow, ativar Herald of Thunder + Wind Dancer, fechar 75% resistências elementais"},
            {"stage": "Endgame (Lv 78+)", "focus": "Escalar Crítico + Quiver com +2 Projectile Skills + Tailwind / Gathering Winds + Cast on Shock / Boss burst"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Deadeye&skills=Lightning+Arrow",
            "maxroll": "https://maxroll.gg/poe2/build-guides/lightning-arrow-deadeye-build-guide",
            "mobalytics": "https://mobalytics.gg/poe-2/builds/lightning-arrow-deadeye",
        },
        "combatRotation": [
            "1. Dispare Lightning Arrow em movimento para limpar a tela com Herald of Thunder",
            "2. Em elites/bosses, aplique Voltaic Mark e coloque Orb of Storms próximo ao alvo",
            "3. Plante 2 a 3 cargas de Lightning Rod aos pés do boss",
            "4. Atire Lightning Arrow sobre os Lightning Rods para detonar raios em cadeia",
        ],
        "keyUniques": [
            {"name": "Widowhail", "reason": "Multiplica absurdamente os bônus de um Quiver endgame (+Projectile Skills e Flat Damage)"},
            {"name": "Thief's Torment", "reason": "Resolve 100% de Life e Mana on Hit para spam contínuo em mapas"},
            {"name": "Headhunter", "reason": "Rouba modificadores de monstros raros acelerando exponencialmente o clear em mapas"},
        ],
    },
    {
        "id": "invoker-ice-strike",
        "name": "Ice Strike / Tempest Flurry Invoker",
        "className": "Monk",
        "ascendancy": "Invoker",
        "weaponTypes": ["Quarterstaff"],
        "affinities": ["cold", "lightning", "physical", "crit", "attack_speed", "freeze", "melee"],
        "tier": "S",
        "playstyle": "Melee ágil com Freeze constante, Herald of Ice explosivo e Bell derretendo bosses",
        "mainSkill": "Ice Strike",
        "bossSkill": "Tempest Bell",
        "coreSkills": ["Ice Strike", "Tempest Bell", "Herald of Ice", "Herald of Thunder", "Charged Staff", "Ghost Dance"],
        "idealSupports": {
            "Ice Strike": [
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed — acelera stacks de Combo e Freeze"},
                {"name": "Primal Armament", "mult": 1.25, "reason": "+25% More Weapon Elemental Damage após conversão de físico para Cold"},
                {"name": "Cold Infusion", "mult": 1.22, "reason": "Ganha 25% do dano como Cold extra — explode packs com Herald of Ice"},
                {"name": "Crescent Slash", "mult": 1.18, "reason": "Excelente multiplicador melee para clear e DPS"},
                {"name": "Heft", "mult": 1.20, "reason": "+30% More Maximum Physical Damage — enorme se seu Quarterstaff tiver alto pDPS"},
            ],
            "Tempest Bell": [
                {"name": "Rage", "mult": 1.22, "reason": "Gera Rage instantâneo batendo no sino (+30% More Attack Damage em full Rage)"},
                {"name": "Overabundance", "mult": 1.35, "reason": "Permite manter 2 sinos simultâneos em bosses"},
                {"name": "Close Combat", "mult": 1.25, "reason": "+25% More Melee Damage de perto"},
                {"name": "Ruthless", "mult": 1.20, "reason": "Aumenta muito o Stun/Freeze e burst do sino"},
            ],
        },
        "weaponPriorities": [
            "Quarterstaff com altíssimo pDPS (Ice Strike converte 80% do físico em Cold)",
            "Critical Hit Chance % local (base do Quarterstaff passa de 11-14% crit!)",
            "Attack Speed % e Added Cold / Lightning Damage",
            "+Level of All Melee Skills",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Quarterstaff físico + Ice Strike + Tempest Bell + Herald of Ice"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Adicionar Charged Staff + Combat Frenzy para Power Charges automáticas e Evasion/ES híbrido"},
            {"stage": "Endgame (Lv 78+)", "focus": "Quarterstaff 500+ pDPS com Crit local + Sunder My Enemies (ignora res elemental no crit) + double Herald chain"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Invoker&skills=Ice+Strike",
            "maxroll": "https://maxroll.gg/poe2/build-guides/ice-strike-invoker-build-guide",
            "mobalytics": "https://mobalytics.gg/poe-2/builds/ice-strike-invoker",
        },
        "combatRotation": [
            "1. Mantenha Charged Staff ativo consumindo Power Charges para dano extra de raio",
            "2. Avance com Ice Strike para congelar packs e explodir tudo via Herald of Ice",
            "3. Em bosses, posicione Tempest Bell assim que acumular Combo",
            "4. Golpeie o Tempest Bell com Ice Strike gerando Rage e ondas de choque elementais",
        ],
        "keyUniques": [
            {"name": "Polcirkeln", "reason": "Permite que inimigos Chilled estilhacem como se estivessem Frozen, multiplicando o clear do Herald of Ice"},
            {"name": "Ingenuity", "reason": "Amplifica enormemente os bônus de Anéis com Flat Cold/Lightning e Resistências"},
            {"name": "Hand of Wisdom and Action", "reason": "Escala Attack Speed e Flat Lightning Damage por Dexterity e Intelligence"},
        ],
    },
    {
        "id": "stormweaver-spark-archmage",
        "name": "Spark Archmage Stormweaver",
        "className": "Sorceress",
        "ascendancy": "Stormweaver",
        "weaponTypes": ["Wand", "Staff", "Focus"],
        "affinities": ["lightning", "spell", "mana_stack", "shock", "crit"],
        "tier": "S",
        "playstyle": "Enche a tela de projéteis elétricos escalando dano massivo via Mana Máxima (Archmage)",
        "mainSkill": "Spark",
        "bossSkill": "Orb of Storms",
        "coreSkills": ["Spark", "Archmage", "Flame Wall", "Orb of Storms", "Conductivity", "Mana Tempest"],
        "idealSupports": {
            "Spark": [
                {"name": "Arcane Tempo", "mult": 1.25, "reason": "+25% More Cast Speed — principal multiplicador de DPS de Spark"},
                {"name": "Acceleration", "mult": 1.22, "reason": "+40% Projectile Speed — faz os Sparks ricochetearem e acertarem muito mais vezes"},
                {"name": "Persistence", "mult": 1.24, "reason": "+40% More Skill Effect Duration — mais tempo vivo = mais hits por cast"},
                {"name": "Pierce", "mult": 1.20, "reason": "Atravessa inimigos multiplicando o dano em grupos e salas fechadas"},
                {"name": "Controlled Destruction", "mult": 1.25, "reason": "+25% More Spell Damage (excelente antes de virar build Crit)"},
            ],
        },
        "weaponPriorities": [
            "+3 a +5 Level of All Lightning Spell Skills (Wand ou Staff)",
            "Increased Spell Damage % + Increased Lightning Damage %",
            "Cast Speed % e +Maximum Mana / Mana Regeneration",
            "Focus com +2 Spell Skills, Energy Shield alto e Mana",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Spark + Flame Wall + Orb of Storms; priorize +Level of Lightning Skills na Wand"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Ativar Archmage (Spirit) + Mind over Matter / Eldritch Battery e empilhar Mana em todos os itens"},
            {"stage": "Endgame (Lv 78+)", "focus": "3500+ Mana, Wand +5 Lightning Skills, Cast on Shock + Lightning Conduit para deletar bosses"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Stormweaver&skills=Spark",
            "maxroll": "https://maxroll.gg/poe2/build-guides/spark-archmage-stormweaver-build-guide",
            "mobalytics": "https://mobalytics.gg/poe-2/builds/spark-stormweaver",
        },
        "combatRotation": [
            "1. Posicione Flame Wall à sua frente para adicionar dano extra aos projéteis de Spark",
            "2. Conjure Spark continuamente inundando salas e corredores com ricochetes",
            "3. Em bosses, aplique Conductivity e solte Orb of Storms + Mana Tempest",
            "4. Dispare Spark de dentro da Mana Tempest para multiplicador máximo de Archmage",
        ],
        "keyUniques": [
            {"name": "Everlasting Gaze", "reason": "Converte parte da Mana Máxima em Energy Shield base, criando EHP gigantesco com Mind over Matter"},
            {"name": "Dream Fragments", "reason": "Garante +20% Maximum Mana e imunidade a Freeze/Chill"},
            {"name": "Kitoko's Current", "reason": "Faz dano de Lightning causar Electrocute, travando bosses com segurança"},
        ],
    },
    {
        "id": "mercenary-galvanic-crossbow",
        "name": "Galvanic Shards / Shockburst Crossbow",
        "className": "Mercenary",
        "ascendancy": "Witchhunter",
        "weaponTypes": ["Crossbow"],
        "affinities": ["lightning", "physical", "elemental", "projectile", "shock", "attack_speed"],
        "tier": "A+",
        "playstyle": "Estilo shooter: limpa mapas com Galvanic Shards e derrete bosses com Shockburst Rounds",
        "mainSkill": "Galvanic Shards",
        "bossSkill": "Shockburst Rounds",
        "coreSkills": ["Galvanic Shards", "Shockburst Rounds", "Herald of Thunder", "Plasma Blast", "Voltaic Mark"],
        "idealSupports": {
            "Galvanic Shards": [
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed — dispara e recarrega muito mais rápido"},
                {"name": "Lightning Infusion", "mult": 1.22, "reason": "Converte/adiciona dano Lightning extra para maximizar os raios em cadeia"},
                {"name": "Primal Armament", "mult": 1.25, "reason": "+25% More Weapon Elemental Damage"},
                {"name": "Innervate", "mult": 1.18, "reason": "Buff constante de dano flat Lightning ao limpar packs"},
                {"name": "Fork", "mult": 1.16, "reason": "Dobra a cobertura de projéteis em mapas densos"},
            ],
            "Shockburst Rounds": [
                {"name": "Fresh Clip", "mult": 1.30, "reason": "Multiplicador massivo de dano ao recarregar o Crossbow"},
                {"name": "Concentrated Effect", "mult": 1.30, "reason": "+30% More Area Damage nos pulsos de Shock"},
                {"name": "Lightning Penetration", "mult": 1.24, "reason": "Penetra resistência elétrica de bosses"},
            ],
        },
        "weaponPriorities": [
            "Crossbow com alto pDPS + flat Lightning Damage",
            "Attack Speed % / Reload Speed %",
            "+Level of Projectile Skills e Elemental Damage with Attacks %",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Crossbow com maior dano físico/lightning + Galvanic Shards para clear e High Velocity / Explosive Grenade"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Combo Plasma Blast (aplica Shock alto) -> Shockburst Rounds no boss + Herald of Thunder"},
            {"stage": "Endgame (Lv 78+)", "focus": "Crossbow 600+ DPS, +Projectile Skills em luvas/amuleto, escalar Shock Magnitude e Crit"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Witchhunter&skills=Galvanic+Shards",
            "maxroll": "https://maxroll.gg/poe2/build-guides/galvanic-shards-witchhunter-build-guide",
            "mobalytics": "https://mobalytics.gg/poe-2/builds/galvanic-shards-witchhunter",
        },
        "combatRotation": [
            "1. Limpe corredores e packs usando Galvanic Shards com arcos elétricos em cadeia",
            "2. Em elites/bosses, aplique Voltaic Mark para amplificar Shock",
            "3. Dispare Plasma Blast carregado para aplicar um Shock altíssimo no chefe",
            "4. Troque para Shockburst Rounds e descarregue o pente para derreter o boss",
        ],
        "keyUniques": [
            {"name": "The Three Dragons", "reason": "Permite variar o controle de grupo com Freeze via dano elétrico ou combinações elementais"},
            {"name": "Kitoko's Current", "reason": "Adiciona Electrocute ao seu dano elétrico, imobilizando chefes"},
            {"name": "Ingenuity", "reason": "Maximiza Flat Lightning/Physical e Attack Speed vindos dos anéis"},
        ],
    },
    {
        "id": "titan-stampede-hammer",
        "name": "Stampede / Hammer of the Gods Titan",
        "className": "Warrior",
        "ascendancy": "Titan",
        "weaponTypes": ["Two Hand Mace", "One Hand Mace"],
        "affinities": ["physical", "melee", "fire", "bleed"],
        "tier": "A+",
        "playstyle": "Slams pesados com Aftershocks em área, Stun constante e one-shot de bosses com Hammer of the Gods",
        "mainSkill": "Stampede",
        "bossSkill": "Hammer of the Gods",
        "coreSkills": ["Stampede", "Hammer of the Gods", "Seismic Cry", "Infernal Cry", "Herald of Ash", "Boneshatter"],
        "idealSupports": {
            "Stampede": [
                {"name": "Heft", "mult": 1.22, "reason": "+30% More Maximum Physical Damage — absurdo em Maças 2H"},
                {"name": "Brutality", "mult": 1.28, "reason": "+28% More Physical Damage puro (use se não estiver convertendo para Fire)"},
                {"name": "Aftershock", "mult": 1.25, "reason": "Chance de repetir o Slam em área (sinergia direta com Titan)"},
                {"name": "Martial Tempo", "mult": 1.25, "reason": "Deixa o ataque muito mais fluido e seguro"},
                {"name": "Devastate", "mult": 1.18, "reason": "Quebra a armadura inimiga no Heavy Stun amplificando todo dano físico"},
            ],
            "Hammer of the Gods": [
                {"name": "Fist of War", "mult": 1.35, "reason": "Ancestral Boost gigante para o impacto único do martelo"},
                {"name": "Hourglass", "mult": 1.35, "reason": "+40% More Damage em skills com cooldown"},
                {"name": "Heft", "mult": 1.22, "reason": "Eleva o teto de dano físico do golpe"},
            ],
        },
        "weaponPriorities": [
            "Two Hand Mace com altíssimo Physical DPS (pDPS)",
            "+Level of All Melee Skills (escala insanamente Hammer of the Gods)",
            "Increased Physical Damage % + Flat Physical + Stun Buildup",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Rolling Slam + Boneshatter + Herald of Ash com a Maça 2H de maior dano físico"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Migrar para Stampede + Aftershocks e Giant's Blood (se tiver Força suficiente para 2H + Escudo)"},
            {"stage": "Endgame (Lv 78+)", "focus": "Maça 2H 700+ pDPS com +6/+7 Melee Skills, Infernal Cry + Seismic Cry antes do Hammer of the Gods"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Titan&skills=Stampede",
            "maxroll": "https://maxroll.gg/poe2/build-guides/stampede-titan-build-guide",
            "mobalytics": "https://mobalytics.gg/poe-2/builds/stampede-titan",
        },
        "combatRotation": [
            "1. Avance pelos packs com Stampede deixando Aftershocks que explodem via Herald of Ash",
            "2. Finalize raros atordoados com Boneshatter para onda de choque em área",
            "3. Em bosses, use Seismic Cry + Infernal Cry para empoderar o próximo golpe",
            "4. Desça Hammer of the Gods no boss com Heavy Stun para dano massivo",
        ],
        "keyUniques": [
            {"name": "Svalinn", "reason": "Dobra a chance efetiva de Block (Lucky Block) ao usar Giant's Blood com Escudo"},
            {"name": "Kaom's Heart", "reason": "Concede +1000 de Vida Máxima caso priorize tanque puro sem slots de peitoral"},
            {"name": "Hrimnor's Hymn", "reason": "Excelente maça única para leveling de Slams com Aftershocks extras"},
        ],
    },
    {
        "id": "infernalist-arsonist-minions",
        "name": "Skeletal Arsonist / Frost Mage Infernalist",
        "className": "Witch",
        "ascendancy": "Infernalist",
        "weaponTypes": ["Sceptre", "Focus", "Shield"],
        "affinities": ["minion", "fire", "cold", "spell"],
        "tier": "S",
        "playstyle": "Exército de lacaios bombardeando a tela com segurança total enquanto você usa Flame Wall e Pain Offering",
        "mainSkill": "Skeletal Arsonist",
        "bossSkill": "Raging Spirits",
        "coreSkills": ["Skeletal Arsonist", "Raging Spirits", "Flame Wall", "Pain Offering", "Flammability", "Hellhound"],
        "idealSupports": {
            "Skeletal Arsonist": [
                {"name": "Scattershot", "mult": 1.35, "reason": "Cada Arsonist lança 3 bombas por ataque — triplica cobertura e overlap"},
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed dos lacaios"},
                {"name": "Fire Infusion", "mult": 1.22, "reason": "Mais dano de fogo puro nas explosões"},
                {"name": "Feeding Frenzy", "mult": 1.25, "reason": "+30% More Minion Damage (lacaios ficam agressivos)"},
                {"name": "Concentrated Effect", "mult": 1.28, "reason": "Maior dano em área para derreter bosses"},
            ],
        },
        "weaponPriorities": [
            "Sceptre com +3 a +5 Level of All Minion Skills (stat #1 de DPS!)",
            "Increased Spirit % / Flat Spirit (permite mais Arsonists ativos)",
            "Allies in your Presence deal % Increased Damage / Attack Speed",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Skeletal Arsonist + Raging Spirits via Flame Wall + Sceptre com +Minion Levels"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Subir Spirit para 250+, ativar Pain Offering e Grim Feast / Energy Shield alto"},
            {"stage": "Endgame (Lv 78+)", "focus": "Sceptre +4/+5 Minion Skills + Spirit 400+ + Amuleto +3 Minion Skills + Trenchtimbre/Shield"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Infernalist&skills=Skeletal+Arsonist",
            "maxroll": "https://maxroll.gg/poe2/build-guides/skeletal-arsonist-infernalist-build-guide",
            "mobalytics": "https://mobalytics.gg/poe-2/builds/arsonist-infernalist",
        },
        "combatRotation": [
            "1. Mantenha seus Skeletal Arsonists e Hellhound invocados automaticamente",
            "2. Conjure Flame Wall no caminho dos inimigos para invocar Raging Spirits",
            "3. Aplique Flammability nos grupos resistentes e chefes",
            "4. Ative Pain Offering sobre um esqueleto para dar Attack/Cast Speed absurdo ao exército",
        ],
        "keyUniques": [
            {"name": "Trenchtimbre", "reason": "Concede +1 a +3 Level of All Minion Skills na offhand multiplicando o dano dos lacaios"},
            {"name": "Oaksworn", "reason": "Escudo excelente com +50 Spirit e Chaos Resistance para escalar mais Arsonists"},
            {"name": "Ventor's Gamble", "reason": "Pode rolar Spirit alto, Vida e Resistências para fechar mais invocações"},
        ],
    },
    {
        "id": "amazon-lightning-spear",
        "name": "Lightning Spear Amazon",
        "className": "Huntress",
        "ascendancy": "Amazon",
        "weaponTypes": ["Spear", "Buckler"],
        "affinities": ["lightning", "elemental", "projectile", "crit", "attack_speed", "physical"],
        "tier": "S",
        "playstyle": "Clear absurdamente amplo arremessando lanças elétricas que se dividem com Frenzy Charges e Crit massivo",
        "mainSkill": "Lightning Spear",
        "bossSkill": "Storm Lance",
        "coreSkills": ["Lightning Spear", "Storm Lance", "Herald of Thunder", "Combat Frenzy", "Volt", "Barrage"],
        "idealSupports": {
            "Lightning Spear": [
                {"name": "Volt", "mult": 1.32, "reason": "Carrega a lança ao se mover e faz encadear raios — obrigatório na build"},
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed"},
                {"name": "Primal Armament", "mult": 1.25, "reason": "+25% More Weapon Elemental Damage"},
                {"name": "Lightning Infusion", "mult": 1.22, "reason": "Multiplica o dano elétrico base da lança"},
                {"name": "Bullseye", "mult": 1.20, "reason": "Escala Accuracy -> Critical Strike Chance com a passiva da Amazon"},
            ],
        },
        "weaponPriorities": [
            "Spear com altíssimo Accuracy Rating (Amazon converte excesso de Accuracy em Crit!)",
            "Alto pDPS / Lightning eDPS + Attack Speed %",
            "Critical Hit Chance % local e +Level of Projectile/Melee Skills",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Spear com bom flat damage + Lightning Spear + Volt + Combat Frenzy"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Empilhar Accuracy na Spear e luvas para ativar Critical Strike da Amazon + Herald of Thunder"},
            {"stage": "Endgame (Lv 78+)", "focus": "Spear com 500+ Accuracy e Crit alto + Tangletongue ou Spear Rara top-tier + Storm Lance boss killer"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Amazon&skills=Lightning+Spear",
            "maxroll": "https://maxroll.gg/poe2/build-guides/lightning-spear-amazon-build-guide",
            "mobalytics": "https://mobalytics.gg/poe-2/builds/lightning-spear-amazon",
        },
        "combatRotation": [
            "1. Movimente-se pelo mapa para carregar Volt e arremesse Lightning Spear nos packs",
            "2. Consuma Frenzy Charges do Combat Frenzy para lanças dividirem e limparem a tela",
            "3. Em bosses, ative Barrage para multiplicar os projéteis do próximo ataque",
            "4. Crave Storm Lance no chefe para gerar pulsos elétricos contínuos com Shock",
        ],
        "keyUniques": [
            {"name": "Tangletongue", "reason": "Lança única com Crítico altíssimo e bifurcação de golpes críticos, perfeita para Amazon"},
            {"name": "Lycosidae", "reason": "Dobra o Accuracy Rating e garante acertos críticos com a passiva da Amazon"},
            {"name": "Beacon of Azis", "reason": "Ignora resistências elementais em acertos críticos para burst máximo em bosses"},
        ],
    },
    {
        "id": "shadow-crit-flicker-blade",
        "name": "Crit Flicker Strike / Blade Assassin",
        "className": "Shadow",
        "ascendancy": "Assassin",
        "weaponTypes": ["Dagger", "One Hand Sword", "Quarterstaff"],
        "affinities": ["physical", "cold", "lightning", "crit", "attack_speed", "melee"],
        "tier": "A+",
        "playstyle": "Teletransporte veloz entre inimigos com Flicker Strike consumindo Charges e burst crítico letal em chefes",
        "mainSkill": "Flicker Strike",
        "bossSkill": "Whirling Blades",
        "coreSkills": ["Flicker Strike", "Whirling Blades", "Combat Frenzy", "Herald of Ice", "Assassin's Mark", "Wind Dancer"],
        "idealSupports": {
            "Flicker Strike": [
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed — acelera a cadeia de saltos e DPS"},
                {"name": "Close Combat", "mult": 1.25, "reason": "+25% More Melee Damage — sempre ativo pois Flicker cola no alvo"},
                {"name": "Supercritical", "mult": 1.26, "reason": "Multiplica o bônus de Dano Crítico no Assassin"},
                {"name": "Primal Armament", "mult": 1.25, "reason": "Escala dano elemental convertido/adicionado na arma"},
                {"name": "Heft", "mult": 1.20, "reason": "Eleva o teto de dano físico dos acertos críticos"},
            ],
            "Whirling Blades": [
                {"name": "Martial Tempo", "mult": 1.25, "reason": "Ataque giratório muito mais rápido em single-target"},
                {"name": "Supercritical", "mult": 1.26, "reason": "Explode o dano crítico contra chefes"},
                {"name": "Close Combat", "mult": 1.25, "reason": "+25% More Melee Damage colado no boss"},
            ],
        },
        "weaponPriorities": [
            "Adaga ou Espada com +Critical Hit Chance % local alto (10%+) e Crit Damage Bonus",
            "Alto pDPS / Elemental DPS com Attack Speed %",
            "+Level of All Melee Skills e Added Physical / Cold Damage",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Leveling com Whirling Blades + Herald of Ice priorizando Adagas de alto Crit e Attack Speed"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Integrar Combat Frenzy / Charge Infusion para sustentar Flicker Strike nos mapas"},
            {"stage": "Endgame (Lv 78+)", "focus": "Dual Adagas ou Espada endgame de Crit máximo + Assassin's Mark + Power/Frenzy Charge stacking"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Assassin&skills=Flicker+Strike",
            "maxroll": "https://maxroll.gg/poe2/build-guides",
            "mobalytics": "https://mobalytics.gg/poe-2/builds",
        },
        "combatRotation": [
            "1. Mantenha Herald of Ice e Wind Dancer ativos para clear explosivo e evasão",
            "2. Gere Charges iniciais com Whirling Blades ou congelamentos do Combat Frenzy",
            "3. Segure Flicker Strike para teleportar pelo mapa deletando packs em cadeia",
            "4. Em bosses, aplique Assassin's Mark e finalize com Whirling Blades nos intervalos de Charge",
        ],
        "keyUniques": [
            {"name": "Polcirkeln", "reason": "Garante shatter em área no Herald of Ice mesmo em alvos apenas Chilled"},
            {"name": "Maligaro's Virtuosity", "reason": "Fixa seu Critical Damage Bonus em valor altíssimo liberando nós na árvore"},
            {"name": "Headhunter", "reason": "Sinergia extrema com a velocidade de teletransporte do Flicker Strike em mapas"},
        ],
    },
    {
        "id": "pathfinder-poisonous-concoction",
        "name": "Poisonous Concoction Pathfinder",
        "className": "Ranger",
        "ascendancy": "Pathfinder",
        "weaponTypes": ["Bow", "Quiver"],
        "affinities": ["poison", "chaos", "physical", "projectile", "attack_speed"],
        "tier": "S",
        "playstyle": "Arremessa frascos tóxicos com proliferação de veneno gratuita pela Pathfinder e mobilidade extrema",
        "mainSkill": "Poisonous Concoction",
        "bossSkill": "Vine Arrow",
        "coreSkills": ["Poisonous Concoction", "Vine Arrow", "Herald of Plague", "Despair", "Withering Presence", "Wind Dancer"],
        "idealSupports": {
            "Poisonous Concoction": [
                {"name": "Scattershot", "mult": 1.32, "reason": "Arremessa 3 frascos por vez multiplicando o overlap de explosões no alvo"},
                {"name": "Deadly Ailments", "mult": 1.30, "reason": "+30% More Poison Damage — núcleo de escala do DoT"},
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed nos arremessos"},
                {"name": "Unbound Ailments", "mult": 1.24, "reason": "Aumenta duração e magnitude do veneno em chefes"},
                {"name": "Escalating Poison", "mult": 1.28, "reason": "Cada frasco seguido fortalece o veneno acumulado"},
            ],
            "Vine Arrow": [
                {"name": "Persistence", "mult": 1.24, "reason": "Mantém as vinhas envenenando e aplicando Chaos DoT por mais tempo"},
                {"name": "Concentrated Effect", "mult": 1.28, "reason": "Aumenta o dano concentrado sobre o boss"},
            ],
        },
        "weaponPriorities": [
            "Widowhail + Quiver com +2 Level of Projectile Skills e alto Attack Speed %",
            "Flat Chaos/Physical Damage to Attacks e Critical Hit Chance no Quiver",
            "Nós de Poison Magnitude, Chaos Damage e Flask Charges na árvore",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Vine Arrow + Poisonburst Arrow até liberar Poisonous Concoction na Ascendência"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Equipar Widowhail + Quiver +2 Projectile Skills e ativar Contagious Contamination na Pathfinder"},
            {"stage": "Endgame (Lv 78+)", "focus": "Quiver 300%+ efetivo via Widowhail, Withering Presence e +Level de Gemas Chaos/Projectile"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Pathfinder&skills=Poisonous+Concoction",
            "maxroll": "https://maxroll.gg/poe2/build-guides/poisonous-concoction-pathfinder-build-guide",
            "mobalytics": "https://mobalytics.gg/poe-2/builds/poisonous-concoction-pathfinder",
        },
        "combatRotation": [
            "1. Mantenha Withering Presence e Herald of Plague ligados para Wither e proliferação",
            "2. Arremesse Poisonous Concoction nos packs para espalhar o maior Poison para toda a tela",
            "3. Em bosses, aplique Despair e plante Vine Arrow aos pés do chefe",
            "4. Continue spamando Poisonous Concoction enquanto se move aproveitando a mobilidade da Pathfinder",
        ],
        "keyUniques": [
            {"name": "Widowhail", "reason": "Multiplica em até 250%+ os stats do Quiver, escalando absurdamente Poisonous Concoction"},
            {"name": "Snakebite", "reason": "Adiciona Poison extra e aumenta muito o dano por Frenzy Charge"},
            {"name": "Ming's Heart", "reason": "Gera dano Chaos massivo que alimenta diretamente o Poison"},
        ],
    },
    {
        "id": "acolyte-chayula-chaos",
        "name": "Chaos Strike / Mantra Acolyte of Chayula",
        "className": "Monk",
        "ascendancy": "Acolyte of Chayula",
        "weaponTypes": ["Quarterstaff"],
        "affinities": ["chaos", "physical", "poison", "crit", "attack_speed", "melee"],
        "tier": "A",
        "playstyle": "Converte ataques rápidos de Quarterstaff em dano Chaos puro com Flames of Chayula e Energy Shield Leech",
        "mainSkill": "Tempest Flurry",
        "bossSkill": "Mantra of Destruction",
        "coreSkills": ["Tempest Flurry", "Hand of Chayula", "Mantra of Destruction", "Withering Presence", "Ghost Dance", "Tempest Bell"],
        "idealSupports": {
            "Tempest Flurry": [
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed — gera Combo e drena ES muito rápido"},
                {"name": "Close Combat", "mult": 1.25, "reason": "+25% More Melee Damage de perto"},
                {"name": "Heft", "mult": 1.22, "reason": "Eleva o dano físico base antes do ganho extra como Chaos"},
                {"name": "Supercritical", "mult": 1.26, "reason": "Multiplica o burst crítico com Flames of Chayula"},
                {"name": "Deadly Ailments", "mult": 1.25, "reason": "Forte se optar pela variante Chaos Poison"},
            ],
            "Mantra of Destruction": [
                {"name": "Concentrated Effect", "mult": 1.30, "reason": "Amplifica o estouro de dano Chaos ao gastar Combo"},
                {"name": "Chaos Mastery", "mult": 1.20, "reason": "+1 Level nas gemas de Chaos"},
            ],
        },
        "weaponPriorities": [
            "Quarterstaff com alto pDPS (base física alimenta o dano extra como Chaos)",
            "Critical Hit Chance % local e Attack Speed %",
            "+Level of All Melee Skills e Chaos/Physical Damage",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Tempest Flurry + Tempest Bell físico antes de desbloquear Chayula's Gift e Flames of Chayula"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Pegar Reality Rending + Instant Mana/ES Leech com Chaos Resistance máxima"},
            {"stage": "Endgame (Lv 78+)", "focus": "Quarterstaff 550+ pDPS + Hand of Chayula aplicando Despair/Withering Touch automaticamente"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Acolyte+of+Chayula",
            "maxroll": "https://maxroll.gg/poe2/build-guides",
            "mobalytics": "https://mobalytics.gg/poe-2/builds",
        },
        "combatRotation": [
            "1. Inicie o combate com Hand of Chayula para aplicar Marks e Maldições no dash",
            "2. Ataque com Tempest Flurry recolhendo Flames of Chayula para buff de Chaos",
            "3. Ao acumular Combo no boss, ative Mantra of Destruction + Tempest Bell",
            "4. Continue golpeando o sino mantendo o Leech constante de Mana e Energy Shield",
        ],
        "keyUniques": [
            {"name": "Ming's Heart", "reason": "Adiciona imensa porcentagem de Physical como Extra Chaos Damage"},
            {"name": "Original Sin", "reason": "Converte todo dano elemental em Chaos, unificando a escala com Withering Presence"},
            {"name": "Ghostwrithe", "reason": "Excelente pool de Energy Shield com bônus de Chaos Resistance"},
        ],
    },
    {
        "id": "chronomancer-frost-comet",
        "name": "Frostbolt / Comet Chronomancer",
        "className": "Sorceress",
        "ascendancy": "Chronomancer",
        "weaponTypes": ["Wand", "Staff", "Focus"],
        "affinities": ["cold", "freeze", "spell", "crit"],
        "tier": "A+",
        "playstyle": "Controla o tempo congelando tudo com Frostbolt/Frost Wall e derrubando Cometas devastadores com Reset de Cooldown",
        "mainSkill": "Frostbolt",
        "bossSkill": "Comet",
        "coreSkills": ["Frostbolt", "Comet", "Frost Wall", "Hypothermia", "Cast on Freeze", "Time Freeze"],
        "idealSupports": {
            "Frostbolt": [
                {"name": "Arcane Tempo", "mult": 1.25, "reason": "+25% More Cast Speed — mais projéteis e Freeze imediato"},
                {"name": "Scattershot", "mult": 1.32, "reason": "Dispara 3 esferas de gelo cobrindo toda a largura da tela"},
                {"name": "Cold Penetration", "mult": 1.24, "reason": "Ignora resistência de gelo de elites e chefes"},
                {"name": "Controlled Destruction", "mult": 1.25, "reason": "+25% More Spell Damage no início da progressão"},
            ],
            "Comet": [
                {"name": "Concentrated Effect", "mult": 1.30, "reason": "+30% More Area Damage no impacto do Cometa"},
                {"name": "Spell Echo", "mult": 1.30, "reason": "Faz o Cometa cair duas vezes em sequência"},
                {"name": "Supercritical", "mult": 1.26, "reason": "Escala o dano crítico massivo da queda"},
            ],
        },
        "weaponPriorities": [
            "Wand ou Staff com +3 a +5 Level of All Cold Spell Skills",
            "Increased Spell Damage % + Cold Damage % + Cast Speed %",
            "Critical Hit Chance for Spells % e Energy Shield no Focus",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Frostbolt + Cold Snap + Frost Wall para travar corredores e bosses"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Integrar Cast on Freeze + Comet e Time Freeze na Chronomancer para controle absoluto"},
            {"stage": "Endgame (Lv 78+)", "focus": "Wand +5 Cold Skills + Cooldown Reset / Temporal Rift + duplo Comet Crítico"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Chronomancer&skills=Comet",
            "maxroll": "https://maxroll.gg/poe2/build-guides",
            "mobalytics": "https://mobalytics.gg/poe-2/builds",
        },
        "combatRotation": [
            "1. Dispare Frostbolt para resfriar e congelar packs ativando Cast on Freeze",
            "2. Levante Frost Wall sobre bosses grandes para estourar cristais de gelo",
            "3. Aplique Hypothermia e ative Time Freeze para travar o chefe por segundos inteiros",
            "4. Conjure Comet manualmente aproveitando o reset de cooldown da Chronomancer",
        ],
        "keyUniques": [
            {"name": "Atziri's Disdain", "reason": "Garante Energy Shield extra baseado na Vida para tanque híbrido"},
            {"name": "Dream Fragments", "reason": "Imunidade a Freeze/Chill e grande reserva de Mana para spam de Comet"},
            {"name": "Lifesprig", "reason": "Excelente varinha de leveling (+Spell Skills e regeneração ao conjurar)"},
        ],
    },
    {
        "id": "gemling-stat-stacker",
        "name": "Attribute Stacker Tempest Flurry Gemling",
        "className": "Mercenary",
        "ascendancy": "Gemling Legionnaire",
        "weaponTypes": ["Quarterstaff", "Crossbow"],
        "affinities": ["lightning", "cold", "physical", "attribute_stack", "attack_speed", "crit", "melee"],
        "tier": "S",
        "playstyle": "Empilha Strength, Dexterity e Intelligence ao extremo para transformar atributos em Attack Speed, AoE e dano absurdo",
        "mainSkill": "Tempest Flurry",
        "bossSkill": "Tempest Bell",
        "coreSkills": ["Tempest Flurry", "Tempest Bell", "Herald of Thunder", "Herald of Ice", "Charged Staff", "Blink"],
        "idealSupports": {
            "Tempest Flurry": [
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed — multiplicado pela Dexterity"},
                {"name": "Primal Armament", "mult": 1.25, "reason": "+25% More Elemental Damage em cima do Flat Lightning da HOWA"},
                {"name": "Close Combat", "mult": 1.25, "reason": "+25% More Melee Damage colado no alvo"},
                {"name": "Lightning Infusion", "mult": 1.22, "reason": "Amplifica ainda mais a base elétrica gigante"},
                {"name": "Supercritical", "mult": 1.26, "reason": "Escala Crítico endgame quando atingir 35%+ Crit"},
            ],
            "Tempest Bell": [
                {"name": "Overabundance", "mult": 1.35, "reason": "Permite manter 2 sinos simultâneos derretendo qualquer boss"},
                {"name": "Rage", "mult": 1.22, "reason": "Mantém Rage no máximo durante a luta"},
                {"name": "Close Combat", "mult": 1.25, "reason": "+25% More Melee Damage no sino"},
            ],
        },
        "weaponPriorities": [
            "Pillar of the Caged God (escala Weapon Damage, AoE e Attack Speed por atributo!)",
            "Itens com +All Attributes, +Strength, +Dexterity e +Intelligence",
            "Anéis com Flat Lightning/Cold + % Attributes (Astramentis / Ingenuity)",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Usar Pillar of the Caged God desde cedo com atributos nos anéis e amuleto"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Pegar Gem Studded e Adaptive Capability no Gemling Legionnaire; dobrar bônus de atributos"},
            {"stage": "Endgame (Lv 78+)", "focus": "Hand of Wisdom and Action (HOWA) + Morior Invictus + Astramentis + Ingenuity"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Gemling+Legionnaire&skills=Tempest+Flurry",
            "maxroll": "https://maxroll.gg/poe2/build-guides/stat-stacking-gemling-legionnaire-build-guide",
            "mobalytics": "https://mobalytics.gg/poe-2/builds/attribute-stacker-gemling",
        },
        "combatRotation": [
            "1. Deslize pelo mapa segurando Tempest Flurry em velocidade extrema",
            "2. Deixe Herald of Ice + Herald of Thunder limparem telas inteiras em cadeia",
            "3. Mantenha Charged Staff ativo para alcance e dano elétrico adicional",
            "4. Em bosses, solte dois Tempest Bells e bata neles deletando a barra de vida em segundos",
        ],
        "keyUniques": [
            {"name": "Pillar of the Caged God", "reason": "Converte Strength em Weapon Damage, Intelligence em AoE e Dexterity em Attack Speed"},
            {"name": "Hand of Wisdom and Action", "reason": "Adiciona Flat Lightning massivo por Intelligence e Attack Speed por Dexterity"},
            {"name": "Morior Invictus", "reason": "Armadura com % Attributes e Resistências escalando pelos Soul Cores"},
        ],
    },
    {
        "id": "warbringer-totem-armour-break",
        "name": "Ancestral Totem & Armour Break Warbringer",
        "className": "Warrior",
        "ascendancy": "Warbringer",
        "weaponTypes": ["Two Hand Mace", "One Hand Mace", "Shield"],
        "affinities": ["physical", "melee", "fire", "totem", "armour_break"],
        "tier": "A+",
        "playstyle": "Quebra a armadura inimiga a zero (ou negativo) com Warbringer enquanto Ancestral Totems esmagam tudo automaticamente",
        "mainSkill": "Shockwave Totem",
        "bossSkill": "Ancestral Warrior Totem",
        "coreSkills": ["Shockwave Totem", "Ancestral Warrior Totem", "Seismic Cry", "Sunder", "Armour Breaker", "Herald of Ash"],
        "idealSupports": {
            "Shockwave Totem": [
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed das pulsações dos totens"},
                {"name": "Brutality", "mult": 1.28, "reason": "+28% More Physical Damage puro"},
                {"name": "Concentrated Effect", "mult": 1.28, "reason": "Aumenta muito o dano em área dos slams do totem"},
                {"name": "Splinter", "mult": 1.22, "reason": "Quebra armadura continuamente amplificando o dano físico"},
                {"name": "Font of Rage", "mult": 1.22, "reason": "Gera Rage ao redor dos totens"},
            ],
            "Ancestral Warrior Totem": [
                {"name": "Heft", "mult": 1.22, "reason": "Eleva o teto de dano físico dos golpes do totem ancestral"},
                {"name": "Overabundance", "mult": 1.35, "reason": "Permite invocar mais totens simultâneos no boss"},
            ],
        },
        "weaponPriorities": [
            "Duas Maças ou Maça + Escudo com +5 a +7 Level of All Melee Skills (escala absurdo o dano base dos Totens!)",
            "Increased Physical Damage % e +Strength nos equipamentos",
            "Increased Attack Speed % (afeta velocidade dos totens)",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Shockwave Totem + Rolling Slam usando Maça com +Level of Melee Skills"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Pegar Answered Call + Anvil's Weight no Warbringer para Armour Break negativo"},
            {"stage": "Endgame (Lv 78+)", "focus": "Dual Maça 2H (Giant's Blood) com +7 Melee Skills cada (+14 total!) para totens imparáveis"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Warbringer&skills=Shockwave+Totem",
            "maxroll": "https://maxroll.gg/poe2/build-guides/totem-warbringer-build-guide",
            "mobalytics": "https://mobalytics.gg/poe-2/builds/totem-warbringer",
        },
        "combatRotation": [
            "1. Posicione 2 a 3 Shockwave Totems à frente enquanto avança com segurança",
            "2. Use Seismic Cry sem cooldown (passiva do Warbringer) para detonar corpos e gerar poder",
            "3. Em chefes, invoque Ancestral Warrior Totem com Sunder encaixado",
            "4. Aplique Armour Breaker para levar a armadura do boss a valores negativos",
        ],
        "keyUniques": [
            {"name": "Svalinn", "reason": "Maximiza a sobrevivência com Lucky Block usando Giant's Blood"},
            {"name": "Idol of Uldurn", "reason": "Permite +1 Totem máximo ativo e recupera vida ao invocá-los"},
            {"name": "The Anvil", "reason": "Amuleto clássico para Block capado e defesa sólida contra chefes"},
        ],
    },
    {
        "id": "blood-mage-crit-spell",
        "name": "Bonestorm / Detonate Dead Crit Blood Mage",
        "className": "Witch",
        "ascendancy": "Blood Mage",
        "weaponTypes": ["Wand", "Staff", "Focus", "Sceptre"],
        "affinities": ["physical", "fire", "chaos", "spell", "crit"],
        "tier": "S",
        "playstyle": "Usa Vida e Blood Remnants como combustível para magias físicas/fogo com Crítico base altíssimo da Blood Mage",
        "mainSkill": "Bonestorm",
        "bossSkill": "Detonate Dead",
        "coreSkills": ["Bonestorm", "Detonate Dead", "Bone Cage", "Vulnerability", "Grim Feast", "Sacrifice"],
        "idealSupports": {
            "Bonestorm": [
                {"name": "Arcane Tempo", "mult": 1.25, "reason": "+25% More Cast Speed — carrega os projéteis de osso muito mais rápido"},
                {"name": "Scattershot", "mult": 1.32, "reason": "Multiplica o número de lanças disparadas por canalização"},
                {"name": "Supercritical", "mult": 1.26, "reason": "Aproveita os 15% base Crit da Blood Mage para dano massivo"},
                {"name": "Brutality", "mult": 1.28, "reason": "+28% More Physical Damage nos projéteis de osso"},
            ],
            "Detonate Dead": [
                {"name": "Concentrated Effect", "mult": 1.30, "reason": "+30% More Area Damage na explosão de cadáveres"},
                {"name": "Spell Echo", "mult": 1.30, "reason": "Detona duas vezes seguidas para burst imediato"},
                {"name": "Supercritical", "mult": 1.26, "reason": "Crítico base alto da Blood Mage faz o dano da explosão escalar exponencialmente"},
            ],
        },
        "weaponPriorities": [
            "Wand ou Sceptre com +3 a +5 Level of All Physical/Spell Skills",
            "Critical Hit Chance for Spells % e Critical Damage Bonus %",
            "Cast Speed % e alta Vida Máxima / Energy Shield nos defensivos",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Bonestorm + Bone Cage com foco em Spell Physical Damage e +Level of Spell Skills"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Pegar Sunder the Flesh (15% Base Spell Crit) e Vitality Siphon (10% Spell Life Leech)"},
            {"stage": "Endgame (Lv 78+)", "focus": "Combinar Crit Damage Bonus 400%+ com Detonate Dead + Sacrifice de lacaios em chefes"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Blood+Mage",
            "maxroll": "https://maxroll.gg/poe2/build-guides",
            "mobalytics": "https://mobalytics.gg/poe-2/builds",
        },
        "combatRotation": [
            "1. Prenda e elimine grupos iniciais com Bone Cage recolhendo Blood Remnants (Overlife)",
            "2. Canalize e solte Bonestorm perfurando packs e aplicando estilhaços críticos",
            "3. Aplique Vulnerability no chefe para derrubar sua armadura física",
            "4. Exploda cadáveres ou lacaios sacrificados com Detonate Dead para burst letal",
        ],
        "keyUniques": [
            {"name": "Atziri's Disdain", "reason": "Transforma sua enorme Vida da Blood Mage em Energy Shield extra para Overlife + ES"},
            {"name": "Rathpith Globe", "reason": "Escala Spell Damage e Spell Crit em função da sua Vida Máxima"},
            {"name": "Ghostwrithe", "reason": "Amplia muito o pool de Energy Shield combinando perfeitamente com Grim Feast"},
        ],
    },
    {
        "id": "duelist-sword-bleed",
        "name": "Lacerate / Puncture Sword Bleed Duelist",
        "className": "Duelist",
        "ascendancy": "Gladiator",
        "weaponTypes": ["One Hand Sword", "Two Hand Sword", "Shield", "Buckler"],
        "affinities": ["physical", "bleed", "melee", "attack_speed", "crit"],
        "tier": "A+",
        "playstyle": "Cortes precisos de Espada que aplicam Bleed agravado com explosões de sangue em área e bloqueio sólido",
        "mainSkill": "Lacerate",
        "bossSkill": "Puncture",
        "coreSkills": ["Lacerate", "Puncture", "Herald of Blood", "Vulnerability", "Leap Slam", "Blood Rage"],
        "idealSupports": {
            "Lacerate": [
                {"name": "Deadly Ailments", "mult": 1.30, "reason": "+30% More Damage with Ailments — maior multiplicador de Sangramento"},
                {"name": "Brutality", "mult": 1.28, "reason": "+28% More Physical Damage puro escalando o hit base do Bleed"},
                {"name": "Deep Cuts", "mult": 1.28, "reason": "Aumenta drasticamente a magnitude de Bleeding em golpes de espada"},
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed para reposicionamento ágil"},
                {"name": "Lacerate", "mult": 1.26, "reason": "Garante alta chance e bônus de Bleed"},
            ],
            "Puncture": [
                {"name": "Deep Cuts", "mult": 1.28, "reason": "Amplifica o Bleed de single-target massivo em chefes"},
                {"name": "Deadly Ailments", "mult": 1.30, "reason": "+30% More Bleed DoT"},
                {"name": "Heft", "mult": 1.22, "reason": "Eleva o dano físico máximo para gerar o maior Bleed possível"},
            ],
        },
        "weaponPriorities": [
            "Espada (1H ou 2H) com altíssimo Physical Damage (Bleed escala pelo maior hit físico!)",
            "Increased Physical Damage % + Flat Physical + Bleeding Magnitude",
            "Attack Speed % e +Level of All Melee Skills",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Espada com alto dano físico bruto + Lacerate + Herald of Blood para limpar packs"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Fechar 100% Chance to Bleed e nós de Aggravated Bleeding + Block/Armour"},
            {"stage": "Endgame (Lv 78+)", "focus": "Espada endgame 600+ pDPS + Puncture agravado + explosões de sangue em mapas densos"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?skills=Lacerate",
            "maxroll": "https://maxroll.gg/poe2/build-guides",
            "mobalytics": "https://mobalytics.gg/poe-2/builds",
        },
        "combatRotation": [
            "1. Entre no pack com Leap Slam e mantenha Blood Rage ativo",
            "2. Corte os inimigos com Lacerate detonando grupos em cadeia via Herald of Blood",
            "3. Em bosses, aplique Vulnerability e acerte um Puncture carregado",
            "4. Agrave o Bleed mantendo pressão constante enquanto bloqueia ataques pesados",
        ],
        "keyUniques": [
            {"name": "Jack, the Axe", "reason": "Referência clássica para builds de Bleed com Thirst for Blood e dano físico consistente"},
            {"name": "Haemophilia", "reason": "Faz inimigos sangrando explodirem ao morrer e dá bônus direto de Bleed Damage"},
            {"name": "Ryslatha's Coil", "reason": "Aumenta muito o dano físico máximo, elevando drasticamente o teto do Bleed"},
        ],
    },
    {
        "id": "duelist-lightning-charged-slash",
        "name": "Charged Slash / Sword Slash Duelist (Espada & Raio)",
        "className": "Duelist",
        "ascendancy": "Duelist",
        "weaponTypes": ["One Hand Sword", "Two Hand Sword", "Buckler", "Shield"],
        "affinities": ["lightning", "physical", "melee", "attack_speed", "crit", "bleed"],
        "tier": "S",
        "playstyle": "Combate ágil com Parry + Engage, Cortes elétricos com Charged Slash e burst rápido com Sword Slash / Bloodied Blade",
        "mainSkill": "Charged Slash",
        "bossSkill": "Sword Slash",
        "coreSkills": ["Charged Slash", "Sword Slash", "Bloodied Blade", "Parry", "Engage", "Sand Scour", "Haemorrhage", "Herald of Thunder"],
        "idealSupports": {
            "Charged Slash": [
                {"name": "Martial Tempo", "mult": 1.25, "reason": "+25% More Attack Speed — acelera muito o combo frontal e o giro preparado"},
                {"name": "Primal Armament", "mult": 1.25, "reason": "+25% More Weapon Elemental Damage — multiplica os 75% de conversão para Raio"},
                {"name": "Lightning Infusion", "mult": 1.22, "reason": "Adiciona 25% do dano como Lightning extra nos projéteis propagados"},
                {"name": "Close Combat", "mult": 1.25, "reason": "+25% More Melee Damage de curta distância"},
                {"name": "Innervate", "mult": 1.20, "reason": "Bônus de dano elétrico contínuo após eletrificar os inimigos"},
            ],
            "Sword Slash": [
                {"name": "Heft", "mult": 1.22, "reason": "Eleva o dano físico máximo da espada"},
                {"name": "Ruthless", "mult": 1.23, "reason": "Cada 3º golpe causa dano e atordoamento massivos"},
                {"name": "Rage", "mult": 1.20, "reason": "Gera Fúria a cada golpe aumentando dano físico e velocidade"},
                {"name": "Momentum", "mult": 1.18, "reason": "Bônus de Attack Speed ao atacar sem mover ou após dash"},
            ],
        },
        "weaponPriorities": [
            "Espada de Uma Mão ou Duas Mãos com alto dano Físico + Lightning Damage",
            "Increased Attack Speed % (escala Sword Slash e Charged Slash)",
            "Critical Hit Chance % e +Level of Melee Skills",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Use Engage + Parry para abrir luta, Sword Slash para DPS base e Charged Slash + Martial Tempo para limpar packs eletrificados"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Ativar Herald of Thunder + fechar 75% resistências + buscar Espadas com alto pDPS e Attack Speed"},
            {"stage": "Endgame (Lv 78+)", "focus": "Escalar Crítico + Eletrificação (Shock) + Primal Armament / Supercritical para derreter bosses"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Duelist",
            "maxroll": "https://maxroll.gg/poe2/build-guides",
            "mobalytics": "https://mobalytics.gg/poe-2/builds",
        },
        "combatRotation": [
            "1. Entre no grupo com Engage ou bloqueie com Parry para preparar a postura",
            "2. Dispare Charged Slash para eletrocutar e propagar projéteis de raio em área",
            "3. Aplique Bloodied Blade / Haemorrhage nos alvos mais resistentes para dano contínuo",
            "4. Finalize o boss com sequência rápida de Sword Slash aproveitando o Shock ativo",
        ],
        "keyUniques": [
            {"name": "Starkonja's Head", "reason": "Ótima combinação de Destreza, Evasão, Vida e Critical Hit Chance para Duelista"},
            {"name": "Belly of the Beast", "reason": "Forte camada de Vida máxima e Armadura/Evasão para combate melee"},
            {"name": "Headhunter / Rare Stygian", "reason": "Cinto com Vida e Resistências para fechar cap elemental no endgame"},
        ],
    },
    {
        "id": "druid-shaman-elemental-spell",
        "name": "Volcano / Lightning Bolt Shaman Druid (Talismã Elemental)",
        "className": "Druid",
        "ascendancy": "Shaman",
        "weaponTypes": ["Talisman", "Staff", "Wand", "Focus"],
        "affinities": ["lightning", "fire", "elemental", "spell", "cast_speed", "totem"],
        "tier": "S",
        "playstyle": "Combina Magias Elementais da Natureza (Volcano + Lightning Bolt + Thunderstorm) com Talismã ou Cajado elemental",
        "mainSkill": "Volcano",
        "bossSkill": "Lightning Bolt",
        "coreSkills": ["Volcano", "Lightning Bolt", "Thunderstorm", "Tornado", "Entangle", "Spell Totem", "Apocalypse"],
        "idealSupports": {
            "Lightning Bolt": [
                {"name": "Arcane Tempo", "mult": 1.25, "reason": "+25% More Cast Speed — dispara raios com muito mais frequência"},
                {"name": "Lightning Infusion", "mult": 1.22, "reason": "Amplifica fortemente o dano de Raio base do Talismã"},
                {"name": "Controlled Destruction", "mult": 1.25, "reason": "+25% More Spell Damage direto nos golpes elétricos"},
                {"name": "Innervate", "mult": 1.20, "reason": "Adiciona dano Lightning extra após eletrificar inimigos"},
            ],
            "Volcano": [
                {"name": "Concentrated Effect", "mult": 1.28, "reason": "+30% More Area Damage nas erupções do vulcão em chefes"},
                {"name": "Fire Infusion", "mult": 1.22, "reason": "Escala o dano de Fogo das bolas de magma"},
                {"name": "Spell Echo", "mult": 1.30, "reason": "Repete a conjuração cobrindo a arena de vulcões e projéteis"},
                {"name": "Persistence", "mult": 1.18, "reason": "Aumenta a duração do Volcano mantendo dano contínuo em área"},
            ],
        },
        "weaponPriorities": [
            "Talismã (Changeling/Nettle/Cinderbark Talisman) ou Cajado Elemental com +Level of All Spell/Elemental Skills",
            "Increased Spell Damage % e Lightning / Fire Damage to Spells",
            "Increased Cast Speed %, Mana Regeneration e Espírito para Totens",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Use Volcano no chão + Lightning Bolt para limpar packs rápido com Talismã inicial; libere Thunderstorm no Ato 2+"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Ascenda para Shaman, conecte Spell Totem + Tornado para dano passivo contínuo e feche 75% resistências"},
            {"stage": "Endgame (Lv 78+)", "focus": "Ative Apocalypse do Shaman + Talismã/Cajado +4/+5 Níveis de Spell e escale Crítico Elemental"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Shaman",
            "maxroll": "https://maxroll.gg/poe2/build-guides",
            "mobalytics": "https://mobalytics.gg/poe-2/builds",
        },
        "combatRotation": [
            "1. Posicione Volcano no centro do grupo ou embaixo do boss para erupções contínuas de fogo",
            "2. Dispare Lightning Bolt para causar Shock e explodir alvos à distância",
            "3. Invoque Thunderstorm e Tornado para manter tempestade elemental ativa na arena",
            "4. Use Spell Totem e Apocalypse nos chefes para multiplicar o burst elemental",
        ],
        "keyUniques": [
            {"name": "Lifesprig", "reason": "Excelente +Level of Spell Skills e regeneração de vida por cast no início da campanha"},
            {"name": "Oaksworn", "reason": "Escudo / Offhand defensivo forte com Vida e Espírito caso use combo 1 mão"},
            {"name": "Seed of Cataclysm", "reason": "Escala Crítico e dano Elemental de Magias para Shaman no endgame"},
        ],
    },
    {
        "id": "druid-oracle-shapeshift",
        "name": "Furious Slam / Maul Shapeshift Oracle (Urso & Lobo)",
        "className": "Druid",
        "ascendancy": "Oracle",
        "weaponTypes": ["Talisman", "Quarterstaff", "Two Hand Mace"],
        "affinities": ["physical", "melee", "fire", "lightning", "slam", "stun", "crit"],
        "tier": "S",
        "playstyle": "Metamorfose corpo a corpo com Talismã alternando formas de Urso (Furious Slam/Maul) e Lobo (Pounce/Lunar Assault)",
        "mainSkill": "Furious Slam",
        "bossSkill": "Maul",
        "coreSkills": ["Furious Slam", "Maul", "Pounce", "Rampage", "Lunar Assault", "Savage Fury", "Align Fate"],
        "idealSupports": {
            "Furious Slam": [
                {"name": "Fist of War", "mult": 1.32, "reason": "Amplifica massivamente o impacto em área do Urso"},
                {"name": "Aftershock", "mult": 1.26, "reason": "Gera réplica sísmica multiplicando o DPS em área"},
                {"name": "Heavy Swing", "mult": 1.24, "reason": "+25% More Physical Melee Damage"},
            ],
            "Maul": [
                {"name": "Close Combat", "mult": 1.25, "reason": "+25% More Melee Damage de curta distância"},
                {"name": "Heft", "mult": 1.22, "reason": "Aumenta o dano físico máximo dos golpes de garra"},
            ],
        },
        "weaponPriorities": [
            "Talismã de alto dano Físico + Critical Hit Chance (escala habilidades de Urso/Lobo)",
            "Increased Attack Speed % e Rage / Stun Buildup",
            "Armadura + Energy Shield para sobrevivência híbrida de Druida",
        ],
        "progression": [
            {"stage": "Campanha (Lv 1-50)", "focus": "Use Pounce para pular nos inimigos e Furious Slam / Maul em forma de Urso"},
            {"stage": "Early Maps (Lv 50-78)", "focus": "Ascenda para Oracle, ative Align Fate + Rampage e feche resistências elementais"},
            {"stage": "Endgame (Lv 78+)", "focus": "Talismã endgame físico/crítico + Savage Fury para derreter chefes pinnacle"},
        ],
        "links": {
            "poeNinja": "https://poe.ninja/poe2/builds?class=Oracle",
            "maxroll": "https://maxroll.gg/poe2/build-guides",
            "mobalytics": "https://mobalytics.gg/poe-2/builds",
        },
        "combatRotation": [
            "1. Inicie o combate avançando com Pounce para aplicar marca e gerar ímpeto",
            "2. Esmague grupos e chefes com Furious Slam em forma de Urso",
            "3. Alterne Maul e Lunar Assault para sustentar Rage e dano elemental/físico",
            "4. Ative Savage Fury + Align Fate nos momentos de burst em bosses",
        ],
        "keyUniques": [
            {"name": "Wanderlust", "reason": "Velocidade de movimento e imunidade a Chill/Freeze na campanha"},
            {"name": "Ingenuity", "reason": "Amplifica o poder dos anéis no endgame do Oracle"},
            {"name": "Headhunter", "reason": "Clear speed extremo em mapas densos"},
        ],
    },
]


# Catálogo de recomendações de gemas de suporte por perfil de arma/dano
SUPPORT_CATALOG: list[dict[str, Any]] = [
    {"name": "Deadly Ailments", "tags": ["poison", "chaos", "bleed", "dagger", "attack"], "mult": 1.30, "desc": "+30% More Damage with Ailments (top #1 para Poison)"},
    {"name": "Escalating Poison", "tags": ["poison", "chaos", "dagger", "melee"], "mult": 1.28, "desc": "Escala a magnitude de Poison a cada hit"},
    {"name": "Unbound Ailments", "tags": ["poison", "chaos", "bleed", "ignite"], "mult": 1.24, "desc": "Aumenta duração e magnitude de Ailments"},
    {"name": "Martial Tempo", "tags": ["attack", "physical", "elemental", "lightning", "cold", "fire", "melee", "projectile", "dagger"], "mult": 1.25, "desc": "+25% More Attack Speed"},
    {"name": "Primal Armament", "tags": ["elemental", "lightning", "cold", "fire", "attack"], "mult": 1.25, "desc": "+25% More Weapon Elemental Damage"},
    {"name": "Heft", "tags": ["physical", "attack", "melee"], "mult": 1.22, "desc": "+30% More Maximum Physical Damage"},
    {"name": "Brutality", "tags": ["physical", "attack", "melee", "bleed"], "mult": 1.28, "desc": "+28% More Physical Damage (sem dano elemental)"},
    {"name": "Lightning Infusion", "tags": ["lightning", "attack", "projectile", "melee"], "mult": 1.22, "desc": "+25% dano ganho como Lightning"},
    {"name": "Cold Infusion", "tags": ["cold", "attack", "freeze", "melee"], "mult": 1.22, "desc": "+25% dano ganho como Cold"},
    {"name": "Fire Infusion", "tags": ["fire", "attack", "ignite", "minion"], "mult": 1.22, "desc": "+25% dano ganho como Fire"},
    {"name": "Arcane Tempo", "tags": ["spell", "lightning", "cold", "fire", "mana_stack"], "mult": 1.25, "desc": "+25% More Cast Speed"},
    {"name": "Controlled Destruction", "tags": ["spell", "mana_stack"], "mult": 1.25, "desc": "+25% More Spell Damage (não-crit)"},
    {"name": "Concentrated Effect", "tags": ["melee", "spell", "fire", "minion", "lightning"], "mult": 1.30, "desc": "+30% More Area Damage em bosses"},
    {"name": "Close Combat", "tags": ["melee", "physical", "cold"], "mult": 1.25, "desc": "+25% More Melee Damage de perto"},
    {"name": "Innervate", "tags": ["lightning", "shock", "projectile"], "mult": 1.19, "desc": "Flat Lightning Damage ao matar inimigos com Shock"},
    {"name": "Ambush", "tags": ["crit", "attack", "projectile", "melee"], "mult": 1.20, "desc": "Huge Crit Chance contra inimigos Full Life"},
    {"name": "Supercritical", "tags": ["crit", "attack", "spell"], "mult": 1.26, "desc": "+100% More Critical Damage Bonus (excelente se Crit >= 35%)"},
    {"name": "Feeding Frenzy", "tags": ["minion"], "mult": 1.28, "desc": "+30% More Minion Damage"},
    {"name": "Scattershot", "tags": ["projectile", "minion", "spell"], "mult": 1.32, "desc": "Dispara projéteis extras (+overlap/clear)"},
    {"name": "Fresh Clip", "tags": ["crossbow", "projectile"], "mult": 1.30, "desc": "Multiplicador massivo de dano ao recarregar Crossbow"},
    {"name": "Lacerate", "tags": ["bleed", "physical", "sword", "axe", "melee"], "mult": 1.26, "desc": "+50% Chance to Inflict Bleeding e mais dano de Bleed"},
    {"name": "Deep Cuts", "tags": ["bleed", "physical", "melee"], "mult": 1.28, "desc": "Aumenta drasticamente a magnitude de Bleeding em hits pesados"},
    {"name": "Cold Penetration", "tags": ["cold", "spell", "freeze"], "mult": 1.24, "desc": "Penetra resistência a Cold de chefes"},
    {"name": "Spell Echo", "tags": ["spell", "cold", "lightning", "fire", "chaos"], "mult": 1.30, "desc": "Repete a magia automaticamente aumentando o DPS por cast"},
    {"name": "Inevitable Critical", "tags": ["crit", "spell", "attack"], "mult": 1.24, "desc": "Escala chance de Crítico progressivamente até acertar um Crit"},
    {"name": "Font of Rage", "tags": ["totem", "physical", "melee"], "mult": 1.22, "desc": "Totens geram Rage e amplificam dano físico"},
    {"name": "Splinter", "tags": ["armour_break", "physical", "melee", "totem"], "mult": 1.22, "desc": "Quebra Armadura inimiga rapidamente ampliando dano físico"},
]


def compare_build_with_meta(local_build: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Compara a build local do jogador com o catálogo de builds meta do PoE 2,
    calculando % de match, etapa atual na linha de desenvolvimento e gap analysis.
    """
    weapon = local_build.get("primaryWeapon") or {}
    weapon_type = weapon.get("weaponType")
    weapon_affinities = set(weapon.get("affinities") or [])

    offhand = local_build.get("offhand") or {}
    offhand_type = offhand.get("weaponType")
    offhand_affinities = set(offhand.get("affinities") or [])
    combined_affinities = weapon_affinities | offhand_affinities

    local_class = (local_build.get("className") or "").lower()
    local_asc = (local_build.get("ascendancy") or "").lower()
    local_level = int(local_build.get("level") or 1)
    local_main = (local_build.get("mainSkill") or "").lower()
    local_supports_lower = {s.lower() for s in (local_build.get("mainSupports") or [])}
    all_local_skills = {
        sg.get("activeSkill", "").lower()
        for sg in (local_build.get("skillGroups") or [])
        if sg.get("activeSkill")
    }

    comparisons: list[dict[str, Any]] = []
    for meta in META_BUILDS:
        score = 0.0
        reasons: list[str] = []

        # 1. Classe / Ascendência (peso dominante para nunca recomendar outra classe acima da classe real)
        same_class = False
        if local_asc and local_asc == meta["ascendancy"].lower():
            score += 42
            same_class = True
            reasons.append(f"Mesma Ascendência ({meta['ascendancy']})")
        elif local_class and local_class == meta["className"].lower():
            score += 36
            same_class = True
            reasons.append(f"Mesma Classe ({meta['className']})")
        else:
            reasons.append(f"Outra Classe ({meta['className']})")

        # 2. Tipo de arma / offhand / dual-wield (até 26 pts)
        primary_match = bool(weapon_type and weapon_type in meta["weaponTypes"])
        offhand_match = bool(offhand_type and offhand_type in meta["weaponTypes"])
        if primary_match and offhand_match:
            score += 26
            if offhand_type == weapon_type:
                reasons.append(f"Dual-Wield compatível ({weapon_type} + {offhand_type})")
            else:
                reasons.append(f"Combo de armas compatível ({weapon_type} + {offhand_type})")
        elif primary_match:
            score += 26
            reasons.append(f"Arma compatível ({weapon_type})")
        elif offhand_match:
            score += 18
            reasons.append(f"Offhand compatível ({offhand_type})")
        elif not weapon_type and not offhand_type:
            score += 8

        # 3. Afinidades de dano da arma e offhand (até 16 pts)
        meta_aff = set(meta["affinities"])
        if combined_affinities and meta_aff:
            overlap_aff = combined_affinities & meta_aff
            aff_ratio = len(overlap_aff) / max(1, min(len(combined_affinities), len(meta_aff)))
            score += round(16 * aff_ratio, 1)
            if overlap_aff:
                reasons.append("Sinergia de dano: " + ", ".join(sorted(overlap_aff)))

        # 4. Skills em comum (peso alto quando o jogador já usa as skills da build!)
        meta_core_lower = {s.lower() for s in meta["coreSkills"]}
        matched_skills = all_local_skills & meta_core_lower
        if local_main in (meta["mainSkill"].lower(), meta["bossSkill"].lower()):
            score += 14
            reasons.append(f"Skill Principal compatível ({local_build.get('mainSkill')})")
        if matched_skills:
            score += min(18, len(matched_skills) * 7.5)
            reasons.append("Skills usadas na build: " + ", ".join(sorted(matched_skills)).title())

        match_pct = min(99, max(5, round(score)))

        # Determinar estágio na linha de desenvolvimento
        if local_level < 50:
            current_stage_idx = 0
        elif local_level < 78:
            current_stage_idx = 1
        else:
            current_stage_idx = 2

        # Gap analysis: suportes recomendados que faltam na skill principal
        ideal_for_main = meta["idealSupports"].get(meta["mainSkill"], [])
        missing_supports = [
            sup for sup in ideal_for_main if sup["name"].lower() not in local_supports_lower
        ]
        missing_core_skills = [
            sk for sk in meta["coreSkills"] if sk.lower() not in all_local_skills
        ]

        # Estimar ganho de DPS ao equipar os suportes faltantes (até 3 slots de upgrade)
        est_dps_gain_pct = 0.0
        if missing_supports:
            mult_acc = 1.0
            for sup in missing_supports[:2]:
                # Ganho líquido aproximado vs suporte genérico de ~1.12x
                mult_acc *= max(1.04, sup["mult"] / 1.10)
            est_dps_gain_pct = round((mult_acc - 1.0) * 100, 1)

        comparisons.append(
            {
                "meta": meta,
                "sameClass": same_class,
                "matchPct": match_pct,
                "reasons": reasons,
                "currentStageIndex": current_stage_idx,
                "missingSupports": missing_supports,
                "missingCoreSkills": missing_core_skills,
                "estimatedDpsGainPct": est_dps_gain_pct,
            }
        )

    has_same_class = any(c["sameClass"] for c in comparisons)
    comparisons.sort(
        key=lambda c: (c["sameClass"] if has_same_class else True, c["matchPct"]),
        reverse=True,
    )
    return comparisons


def compare_two_pob_builds(local_build: dict[str, Any], target_build: dict[str, Any]) -> dict[str, Any]:
    """
    Compara a build local do jogador diretamente contra uma build real importada da internet
    (código PoB do poe.ninja / Maxroll / Mobalytics / pobb.in).
    """
    local_nodes = set(local_build.get("passiveNodes") or [])
    target_nodes = set(target_build.get("passiveNodes") or [])

    shared_nodes = local_nodes & target_nodes
    missing_nodes = target_nodes - local_nodes
    extra_nodes = local_nodes - target_nodes
    tree_overlap_pct = (
        round((len(shared_nodes) / len(target_nodes)) * 100, 1) if target_nodes else 0.0
    )

    local_supports = {s.lower(): s for s in (local_build.get("mainSupports") or [])}
    target_supports = {s.lower(): s for s in (target_build.get("mainSupports") or [])}
    missing_supports = [v for k, v in target_supports.items() if k not in local_supports]
    shared_supports = [v for k, v in target_supports.items() if k in local_supports]

    local_skills = {
        sg["activeSkill"].lower(): sg["activeSkill"]
        for sg in (local_build.get("skillGroups") or [])
        if sg.get("activeSkill")
    }
    target_skills = {
        sg["activeSkill"].lower(): sg["activeSkill"]
        for sg in (target_build.get("skillGroups") or [])
        if sg.get("activeSkill")
    }
    missing_skills = [v for k, v in target_skills.items() if k not in local_skills]

    local_dps = local_build.get("stats", {}).get("dps", 0.0)
    target_dps = target_build.get("stats", {}).get("dps", 0.0)
    dps_ratio_pct = round((local_dps / target_dps) * 100, 1) if target_dps > 0 else 0.0

    local_w = local_build.get("primaryWeapon") or {}
    target_w = target_build.get("primaryWeapon") or {}
    weapon_dps_diff = round((target_w.get("totalDps", 0.0) - local_w.get("totalDps", 0.0)), 1)

    # Score geral de aderência
    score = 0.0
    if (local_build.get("ascendancy") or "").lower() == (target_build.get("ascendancy") or "").lower():
        score += 20
    elif (local_build.get("className") or "").lower() == (target_build.get("className") or "").lower():
        score += 12
    if (local_build.get("mainSkill") or "").lower() == (target_build.get("mainSkill") or "").lower():
        score += 25
    if target_supports:
        score += 25 * (len(shared_supports) / len(target_supports))
    score += 30 * (tree_overlap_pct / 100.0)

    return {
        "matchPct": round(min(100.0, score), 1),
        "treeOverlapPct": tree_overlap_pct,
        "sharedNodesCount": len(shared_nodes),
        "missingNodesCount": len(missing_nodes),
        "extraNodesCount": len(extra_nodes),
        "sharedSupports": shared_supports,
        "missingSupports": missing_supports,
        "missingSkills": missing_skills,
        "dpsComparison": {
            "localDps": local_dps,
            "targetDps": target_dps,
            "ratioPct": dps_ratio_pct,
        },
        "weaponComparison": {
            "localWeapon": local_w.get("name") or "Sem arma",
            "targetWeapon": target_w.get("name") or "Sem arma",
            "localWeaponDps": local_w.get("totalDps", 0.0),
            "targetWeaponDps": target_w.get("totalDps", 0.0),
            "dpsDiff": weapon_dps_diff,
        },
    }


def recommend_best_skills_for_weapon(weapon: dict[str, Any], current_supports: list[str] | None = None) -> dict[str, Any]:
    """
    Dado o perfil de uma arma (do PoB ou colada com Ctrl+C do jogo),
    calcula quais skills ativas e gemas de suporte entregam o MAIOR DPS para essa arma específica.
    """
    w_type = weapon.get("weaponType")
    affinities = set(weapon.get("affinities") or [])
    is_spell_weapon = w_type in ("Wand", "Staff", "Focus") or "spell" in affinities
    is_minion_weapon = w_type == "Sceptre" or "minion" in affinities

    if w_type == "Talisman":
        affinities.add("talisman")
        affinities.add("elemental")
        affinities.add("spell")
    elif not is_spell_weapon and not is_minion_weapon:
        affinities.add("attack")
    if w_type == "Crossbow":
        affinities.add("crossbow")
        affinities.add("projectile")
    elif w_type == "Bow":
        affinities.add("projectile")
    elif w_type in (
        "Quarterstaff",
        "Two Hand Mace",
        "One Hand Mace",
        "Dagger",
        "One Hand Sword",
        "Two Hand Sword",
        "One Hand Axe",
        "Two Hand Axe",
        "Claw",
        "Spear",
        "Flail",
    ):
        affinities.add("melee")
        if w_type == "Dagger":
            affinities.add("dagger")
        elif w_type in ("One Hand Sword", "Two Hand Sword"):
            affinities.add("sword")
        elif w_type in ("One Hand Axe", "Two Hand Axe"):
            affinities.add("axe")

    # Ranquear builds/skills compatíveis com essa arma
    recommended_skills: list[dict[str, Any]] = []
    for meta in META_BUILDS:
        compat = 0
        if w_type and w_type in meta["weaponTypes"]:
            compat += 55
        elif not w_type:
            compat += 20

        overlap = affinities & set(meta["affinities"])
        compat += len(overlap) * 12

        if compat >= 45:
            # Estimar índice de DPS relativo combinando o DPS da arma e multiplicadores das gemas
            base_dps = weapon.get("totalDps", 0.0) or 250.0
            supports = meta["idealSupports"].get(meta["mainSkill"], [])
            total_mult = 1.0
            for s in supports[:4]:
                total_mult *= s["mult"]
            projected_index = round(base_dps * total_mult, 1)

            recommended_skills.append(
                {
                    "skill": meta["mainSkill"],
                    "bossSkill": meta["bossSkill"],
                    "buildName": meta["name"],
                    "ascendancy": meta["ascendancy"],
                    "matchScore": min(99, compat),
                    "synergyTags": sorted(overlap),
                    "idealSupports": supports,
                    "projectedDpsIndex": projected_index,
                    "links": meta["links"],
                }
            )

    recommended_skills.sort(key=lambda r: (r["matchScore"], r["projectedDpsIndex"]), reverse=True)

    # Ranquear gemas de suporte individuais de maior multiplicador para essa arma
    cur_set = {s.lower() for s in (current_supports or [])}
    top_supports: list[dict[str, Any]] = []
    for sup in SUPPORT_CATALOG:
        overlap = affinities & set(sup["tags"])
        if not overlap:
            continue
        score = sup["mult"] + (len(overlap) * 0.04)
        top_supports.append(
            {
                "name": sup["name"],
                "multiplier": sup["mult"],
                "gainPct": round((sup["mult"] - 1.0) * 100),
                "desc": sup["desc"],
                "matchedTags": sorted(overlap),
                "alreadyEquipped": sup["name"].lower() in cur_set,
                "_score": score,
            }
        )
    top_supports.sort(key=lambda x: x["_score"], reverse=True)
    for item in top_supports:
        item.pop("_score", None)

    return {
        "weaponType": w_type or "Desconhecida",
        "affinities": sorted(affinities),
        "recommendedSkills": recommended_skills[:4],
        "topSupports": top_supports[:8],
    }
