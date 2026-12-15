# PoE 2 Build Advisor — Interactive HUD & DPS Optimizer

<p align="center">
  <strong>Um HUD local estilo Path of Exile 2 que lê sua build atual do Path of Building 2, compara com builds meta da internet, traça o caminho exato na Árvore de Passivas e calcula as melhores gemas, armas e botões (Teclado & Controle Steam) para máximo DPS.</strong>
</p>

<p align="center">
  <img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-d4a657?style=for-the-badge&logo=python&logoColor=white" />
  <img alt="Zero Dependencies" src="https://img.shields.io/badge/Depend%C3%AAncias-Zero%20(Stdlib)-4de39c?style=for-the-badge" />
  <img alt="Path of Exile 2" src="https://img.shields.io/badge/Path%20of%20Exile%202-1.0%20Compatible-c99b49?style=for-the-badge" />
  <img alt="GGG ToS Safe" src="https://img.shields.io/badge/GGG%20ToS-100%25%20Seguro-5aa9ff?style=for-the-badge" />
</p>

---

## Principais Recursos

### 1. Tela de Personagem, Paperdoll & Diagnóstico Inteligente (`1`)
- **Paperdoll com os 10 slots de equipamento** usando os ícones reais do jogo (`Arma 1`, `Arma 2`, `Elmo`, `Armadura`, `Luvas`, `Botas`, `Amuleto`, `Anéis`, `Cinto`), bordas por raridade e tooltip completo ao passar o mouse.
- **Orbes de vidro de Vida / Energy Shield / Mana** no HUD + indicador ao vivo **`PoE 2 Aberto / Fechado`** e leitura da área/nível atual via `Client.txt`.
- **Simulador Antes ➜ Depois em tempo real:** clique em qualquer recomendação (gemas, skills, passivas individuais ou upgrade de arma) para ligar/desligar e ver seu DPS recalculado na hora.
- **Rotação de Combate + Teclas / Controle Steam:** botão instantâneo para alternar entre **`⌨ Teclado & Mouse`** e **`🎮 Controle Steam`** (incluindo mapeamento otimizado para `L3`, `L4`, `L5`, `R4`, `R5` no Steam Input) + Uniques-chave recomendados.

### 2. Painel de Habilidades Estilo In-Game (`2`)
- Visual idêntico ao painel de gemas do **Path of Exile 2** com cores reais de atributo (**FOR**, **DES**, **INT**).
- Encaixes pontilhados dourados indicam exatamente **quais gemas de suporte colocar** — clique direto no encaixe para simular o ganho de DPS e atualizar a contagem de capacidade (`FOR / DES / INT`).

### 3. Árvore de Passivas Interativa & Roteiro Passo-a-Passo (`3`)
- Usa os arquivos reais da árvore do PoE 2 (`TreeData/1_0/tree.lua` + `skills.webp` + arte de fundo da sua classe) com cache em disco (`< 150 ms`).
- **Mini Árvore com Zoom & Pan (arraste + scroll):** clique em qualquer nó para traçar o menor caminho conectado (`1, 2, 3...`) até seus alvos ou simular **Respec** em nós já alocados.
- **Roteiro passo-a-passo**, **busca instantânea**, **filtros rápidos** (`Poison`, `Dagger`, `Crit`, `Attack Speed`, etc.), **balanço líquido de pontos** e botão **Copiar Checklist da Build**.

### 4. Comparador Meta & PoB vs PoB (`4`)
- Catálogo com **17+ builds meta do PoE 2** (Shadow, Ranger, Monk, Sorceress, Mercenary, Warrior, Witch, Huntress, Duelist) com linha de progressão (*Campanha → Early Maps → Endgame*).
- Cole códigos PoB ou links `https://pobb.in/...` do **poe.ninja**, **Maxroll** ou **Mobalytics** para comparar árvore nó a nó, arma e gemas faltantes.

### 5. Analisador de Arma ao Vivo via `Ctrl+C` (`5`)
- Ligue **`Ctrl+C: ON`** no topo do app, passe o mouse sobre qualquer arma dentro do Path of Exile 2 e aperte `Ctrl+C`.
- O app calcula **pDPS, eDPS, cDPS, Total DPS**, compara com sua arma equipada e recomenda as skills e gemas de suporte com maior sinergia.

---

## Pré-requisitos

1. **Windows 10/11** com **Python 3.10+** instalado ([python.org](https://www.python.org/downloads/) — marque *"Add Python to PATH"*).
2. **Path of Building Community (PoE2)** instalado ([Releases oficiais no GitHub](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/releases)).
   - *Opcional:* o app também funciona sem o PoB 2 usando códigos PoB / `pobb.in`, modo Demo ou análise via `Ctrl+C` direto do jogo, mas os ícones oficiais e a árvore interativa usam os arquivos locais do PoB 2.

---

## Instalação Rápida

### 1. Clonar o repositório
```bash
git clone https://github.com/tassioplima/POE-2-Build-Advisor.git
cd POE-2-Build-Advisor
```

### 2. Iniciar o software local
Não precisa instalar pacotes (`pip install` não é necessário — **100% Python Standard Library**):

- **Modo fácil (Windows):** dê um clique duplo em **`Iniciar_PoE2_Advisor.bat`**.
- **Ou via terminal:**
  ```bash
  python server.py
  ```

O servidor iniciará localmente em **`http://127.0.0.1:18765`** e abrirá a interface automaticamente no seu navegador.

---

## Como Importar Seu Personagem do PoE 2 (100% Seguro)

1. Abra o **Path of Building (PoE2)** e clique em **New**.
2. Vá em **Import/Export Build** → **Authorize with Path of Exile** (OAuth oficial da GGG, somente leitura).
3. Selecione sua liga e personagem, clique em **Passive Tree and Jewels** e em **Items and Skills** (com *Delete existing* marcado caso esteja reaproveitando uma aba).
4. Aperte **`Ctrl+S`** para salvar a build.
5. O **PoE 2 Build Advisor** detecta e carrega sua build automaticamente via **Auto-Sync** sempre que você salvar no PoB 2!

---

## Segurança e Conformidade (Termos de Uso da GGG)

Este projeto foi construído respeitando integralmente os termos da **Grinding Gear Games**:
- **Zero leitura/injeção de memória RAM** do processo do jogo.
- **Zero automação de teclado/mouse ou macros** dentro do jogo.
- Comunicação **somente leitura** com arquivos `.xml` locais do PoB 2, área de transferência (`Ctrl+C` manual do usuário) e log público oficial `Client.txt`.
- Servidor web ligado exclusivamente em **`127.0.0.1`** (localhost), com validação estrita de rotas, restrição de leitura apenas às pastas de builds do PoB 2 e proteção contra *path traversal*.

---

## Estrutura do Projeto

```text
poe2-build-advisor/
├── server.py                  # Servidor HTTP local (REST API + assets PoB2 em cache)
├── parsers.py                 # Parser de XML do PoB 2, códigos base64/pobb.in, Ctrl+C e Client.txt
├── pob_assets.py              # Leitor de TreeData/Gems.lua, cache em disco e roteamento BFS na árvore
├── meta_builds.py             # Catálogo de builds meta, comparador e recomendador de DPS
├── Iniciar_PoE2_Advisor.bat   # Atalho de inicialização rápida no Windows
├── .gitignore                 # Ignora caches derivados, __pycache__ e arquivos pessoais
└── static/
    ├── index.html             # HUD principal (5 telas estilo Path of Exile 2)
    ├── app_enhancements.css   # Orbes, chips, checklist, rotação de combate e status do jogo
    └── app_enhancements.js    # Camada reativa para controles Steam/KBM, orbes e checklist
```

---

## Licença

Distribuído sob a licença MIT. Assets visuais e dados da árvore pertencem aos seus respectivos autores (Grinding Gear Games / Path of Building Community) e são lidos localmente da instalação do usuário, não sendo redistribuídos neste repositório.
