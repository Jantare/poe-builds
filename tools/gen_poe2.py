"""Gera poe2/spark-comet.html (guia da build do AP) e poe2/checklist.html.
Uso: python3 -I tools/gen_poe2.py
O código do PoB fica em data/pob/poe2-ap-spark-comet.txt (copiado do guia do AnimePrincess no Mobalytics, 9/12/2026)."""
import base64, html, os, re, zlib
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POB = os.path.join(ROOT, 'data', 'pob', 'poe2-ap-spark-comet.txt')
e = html.escape

code = open(POB).read().strip()
xml = zlib.decompress(base64.urlsafe_b64decode(code + '=' * (-len(code) % 4))).decode()
R = ET.fromstring(xml)

NOMES = {'Act 1': 'Ato 1', 'Act 2': 'Ato 2', 'Act 3': 'Ato 3', 'Act 4': 'Ato 4', 'Act 5': 'Ato 5', 'Act 6': 'Ato 6',
         'Endgame - Spark Swap': 'Mapas: Spark', 'Endgame - CoA Comet': 'Mapas: Comet'}
SET2 = {'Frost Bomb', 'Elemental Weakness', 'Sigil of Power', 'Mana Tempest'}
AURA = {'Mana Remnants', 'Siphon Elements', 'Arctic Armour', 'Cast on Elemental Ailment'}

# Pontos da árvore por etapa (tirados do PoB do guia, árvore 0.5; ver poe2/GUIA_AP_SPARK_COMET.md)
PONTOS = {
 'Ato 1': (['Stripped Defences (Exposure tira +5% de resistência)', 'Raw Power, Potent Incantation, Elemental Force, Practiced Signs', 'O resto: spell damage, elemental damage e cast speed'],
           'Potent Incantation + 3× spell damage', 'Stripped Defences + 2× Exposure Effect + elemental damage'),
 'Ato 2': (['<b>Ascendância: Constant Gale</b> (Arcane Surge permanente)', '<b>Secrets of the Orb</b> (3º Orb, obrigatório)', 'Empowering Infusions, Overexposure, Open Mind (mana regen)', '1º socket de jewel'],
           'Empowering Infusions + duração de infusão + 2× dano com infusão', 'Overexposure (30% de Exposure) + 3× área de magia'),
 'Ato 3': (['<b>Ascendância: Storm\'s Recollection</b> (remnants reaparecem)', 'Stormcharged, All Natural, Stormbreaker, Sacrificial Blood'],
           'Stormbreaker + Breaking Point + chance de ailment', 'Roil (área) + duração'),
 'Ato 4': (['Pure Energy (ES + Int), Anticipation (Seal mais rápido)', '3× penetração elemental, cast speed'],
           '3× penetração elemental + elemental damage', 'Chronomancy + duração'),
 'Ato 5': (['Dampening Shield (ES + ailment threshold)'],
           'Echoing Frost, Echoing Flames e Echoing Thunder', 'Lingering Horror + duração'),
 'Ato 6': (['<b>Elemental Equilibrium</b> (keystone: o Orb dá infusão de frio para a Spark)', '2º socket de jewel'],
           'Alternating Current + 3× shock e mana regen', 'Master of Hexes + 3× efeito de curse'),
 'Mapas: Spark': (['<b>Ascendância: Shaper of Storms e Strike Twice</b> (+2 nós de chance de shock)', 'Branching Bolts; ES: Melding, Insightfulness, Illuminated Crown', 'Sai Anticipation e os nós de Seal'],
           'igual ao ato 6', 'igual ao ato 6'),
 'Mapas: Comet': (['<b>Respec de ~35 pontos</b>: saem Secrets of the Orb, Branching Bolts, Empowering Infusions, Potent Incantation, Master of Hexes, Illuminated Crown, Sacrificial Blood', 'Entram freeze: Inescapable Cold, Thin Ice, Heavy Frost, Climate Change, Affliction Enforcer', 'ES e mana: Enhanced Barrier, Ether Flow, Preservation', '<b>Chaos Inoculation</b> (só com ~4k de ES) e 3º jewel'],
           'Endless Blizzard (+1 nível de frio), Glaciation, Chilled to the Bone + 5× cold damage', 'Lingering Whispers + 3× duração de curse'),
}

NOTAS = {
 'Ato 1': 'Spark desde a primeira área. Contagion limpa pack, Flame Wall dá fogo para a Spark que atravessa, Frost Bomb debaixo do boss. <b>Sem Volcano.</b> No fim do ato, a 1ª gema Tier 5 vira <b>Orb of Storms</b> (o Unleash sai da Spark e vai para o Orb; o Contagion sai) e a 2ª vira <b>Ember Fusillade</b>.',
 'Ato 2': 'Combo: clica o Orb (3 Orbs), <b>segura</b> o Ember para carregar (os Orbs atiram) e solta. Entram Elemental Weakness e Mana Tempest (aperta e sai do círculo).',
 'Ato 3': 'Sigil of Power num Chiming Staff no set 2 (opcional por enquanto). Arctic Armour se sobrar Spirit. Suportes de duração do Ember viram II.',
 'Ato 4': '<b>Overabundance II no Orb</b>: o Orb é muito do dano.',
 'Ato 5': 'Firestorm (opcional, buffado na 1.0): joga no boss e continua castando.',
 'Ato 6': 'Siphon Elements. No fim do ato, Elemental Equilibrium e a Spark volta.',
 'Mapas: Spark': 'Orb no botão esquerdo, Spark no direito. <b>Orb sem Controlled Destruction</b>: o crítico do Orb gera Mana Remnants no boss.',
 'Mapas: Comet': 'Antes: Shaper of Storms pego, Call of the Brotherhood, fogo extra (Desert Rune), Spirit 160 e qualidade no CoEA.',
}

def stages():
    out = []
    for ss in R.iter('SkillSet'):
        rows = []
        for sk in ss.iter('Skill'):
            gs = sk.findall('Gem')
            if not gs:
                continue
            main = gs[0].get('nameSpec'); sup = [g.get('nameSpec') for g in gs[1:]]
            slot = sk.get('slot') or ''
            if slot.startswith('Weapon'):
                continue  # skills que vêm da arma (Freezing Shards, Sigil do cajado)
            rows.append((main, sup))
        out.append((NOMES.get(ss.get('title'), ss.get('title')), rows))
    return out

def tag(main):
    if main in AURA: return '<span class="pill">Spirit · 2 sets</span>'
    if main in SET2: return '<span class="pill warn">set 2</span>'
    return '<span class="pill ok">set 1</span>'

def stage_html(i, name, rows):
    prev = {} if i == 0 else dict(STAGES[i - 1][1])
    trs = []
    for main, sup in rows:
        novo = main not in prev
        s = ', '.join(('<b>%s</b>' % e(x)) if (main in prev and x not in prev[main]) else e(x) for x in sup) or '<span class="sub">sem suporte</span>'
        nv = ' <span class="pill new">nova</span>' if novo and i else ''
        trs.append(f'<tr><td>{e(main)}{nv}<br>{tag(main)}</td><td>{s}</td></tr>')
    pts, s1, s2 = PONTOS[name]
    li = ''.join(f'<li>{p}</li>' for p in pts)
    return f'''<details class="craft"{" open" if i == 0 else ""}><summary><b>{e(name)}</b></summary><div class="craft-body">
<p>{NOTAS[name]}</p>
<div class="tbl fit"><table class="split"><colgroup><col style="width:34%"><col style="width:66%"></colgroup><thead><tr><th>Gema</th><th>Suportes (em negrito = novo nesta etapa)</th></tr></thead><tbody>{"".join(trs)}</tbody></table></div>
<h3>Pontos da árvore</h3><ul>{li}</ul>
<div class="why"><div><h3>Weapon set 1 (rosa)</h3><p>{s1}</p></div><div><h3>Weapon set 2 (verde)</h3><p>{s2}</p></div></div>
</div></details>'''

STAGES = stages()
etapas = '\n'.join(stage_html(i, n, r) for i, (n, r) in enumerate(STAGES))

def rx(titulo, txt, desc):
    return f'<div class="rx"><div class="rxh"><b>{e(titulo)}</b><span class="sub">{e(desc)}</span></div><div class="rxrow"><code>{e(txt)}</code><button type="button" class="rxcopy" data-rx="{e(txt)}">Copiar</button></div></div>'

HEAD = '''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500&display=swap">
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/nav.js" defer></script>
<script src="../assets/pobview.js" defer></script>
<script src="../assets/pob.js" defer></script>
<style>.tbl table.split{{table-layout:fixed;width:100%;min-width:0}}.tbl table.split td,.tbl table.split th{{white-space:normal;overflow-wrap:anywhere}}.craft-body ul{{margin:4px 0 12px;padding-left:20px}}</style>
</head>
<body>
<header class="topbar"><div class="in">
  <a class="brand" href="../">PoE Builds</a>
  <div class="links"><a href="../">Início</a><a href="./">PoE 2</a><a href="spark-comet.html"{a1}>Spark Comet</a><a href="checklist.html">Checklist</a><a href="itens.html">Buscar itens</a><a href="../mercado/">Mercado</a><a href="../#poe1">PoE 1</a></div>
</div></header>
'''

page = HEAD.format(t='Spark Comet Stormweaver · PoE Builds', d='Guia em português da Spark Comet Stormweaver do AnimePrincess para o PoE 2 1.0: gemas e pontos de cada ato, troca para Spark e Cast on Elemental Ailment com Comet.', a1=' aria-current="page"') + f'''
<div class="wrap wide">
<header>
  <div class="eyebrow">Path of Exile 2 · 1.0 · Sorceress Stormweaver</div>
  <h1>Spark Comet Stormweaver</h1>
  <p class="lede">A build que vamos jogar na liga. Guia do <b>AnimePrincess</b> traduzido: campanha com Ember Fusillade + Orb of Storms, troca para Spark nos mapas e depois Comet automático com Cast on Elemental Ailment. Sem crítico.</p>
  <div class="tools">
    <button type="button" class="treelink" data-pob="../data/pob/poe2-ap-spark-comet.txt" aria-controls="pob-ap">Copiar código do PoB</button>
    <a class="treelink" href="checklist.html">Abrir o checklist</a>
  </div>
  <textarea class="pobbox" id="pob-ap" hidden readonly aria-label="Código do Path of Building"></textarea>
  <p class="pobhow">No Path of Building do PoE 2: <b>Import/Export Build</b> → cole o código → <b>Import</b>. O PoB tem 8 árvores e 8 conjuntos de gemas (Ato 1 a 6, Spark e Comet): troque no seletor de baixo. A árvore é a da 0.5, porque o PoB ainda não tem a da 1.0; confira os nomes no jogo.</p>
</header>
<nav class="sec" aria-label="Seções"><a href="#ideia">Ideia</a><a href="#sets">Weapon sets</a><a href="#etapas">Gemas e pontos</a><a href="#ascensao">Ascendância</a><a href="#extras">Quests</a><a href="#comet">Comet</a><a href="#equip">Equipamento</a><a href="#mana">Mana</a><a href="#boss">Boss</a><a href="#ferramentas">Regex</a></nav>

<section id="ideia"><h2>A ideia</h2><div class="why">
  <div><h3>3 Orbs num clique</h3><p>Orb of Storms com Unleash + limite da árvore + Overabundance. Toda magia lançada dentro do raio faz os Orbs atirarem raios em corrente.</p></div>
  <div><h3>Campanha: Ember + Orb</h3><p>Segura o Ember Fusillade para carregar: cada projétil faz os Orbs atirarem. Os Orbs viram infusão de raio, e o Ember solto encadeia.</p></div>
  <div><h3>Mapas: Spark</h3><p>Spark atira para todo lado, sem mirar. Com infusão de frio (Frost Bomb, Orb com Elemental Equilibrium, Siphon Elements) solta uma nova de Sparks.</p></div>
  <div><h3>Comet sozinho</h3><p>Call of the Brotherhood faz o raio virar frio (freeze), Shaper of Storms dá shock e o fogo extra dá ignite. Cada ailment dá energia e o CoEA solta o Comet.</p></div>
</div></section>

<section id="sets"><h2>Weapon sets (importante)</h2>
<div class="why">
  <div><h3>Set 1 · dano</h3><p>Ember Fusillade, Spark, Orb of Storms, Flame Wall, Firestorm, CoEA + Comet. <b>Só no set 1.</b> Pontos rosa: dano.</p></div>
  <div><h3>Set 2 · utilidade</h3><p>Frost Bomb, Elemental Weakness, Sigil of Power, Mana Tempest. <b>Só no set 2.</b> Pontos verdes: Exposure, curse, duração e área.</p></div>
  <div><h3>Auras</h3><p>Mana Remnants, Siphon Elements, Arctic Armour e CoEA nos <b>dois</b> sets.</p></div>
</div>
<p class="note">Cada ato dá 2 livros de weapon set, e cada livro dá 2 pontos. No set 2 vai um <b>Chiming Staff barato</b> por causa do Sigil of Power; o jogo troca de arma sozinho quando você usa a skill do outro set. Gaste o dinheiro na arma principal.</p>
</section>

<section id="etapas"><h2>Gemas e pontos por etapa</h2>
<p>Tirado do PoB do guia. É o alvo do <b>fim</b> de cada etapa: não se preocupe se faltar suporte no começo.</p>
<p class="note"><b>O Frost Bomb não pode ficar mais de 1–2 níveis abaixo</b> das gemas principais, senão o Exposure não entra no boss.</p>
<div class="crafts">
{etapas}
</div>
</section>

<section id="ascensao"><h2>Ascendância</h2>
<ol class="loop" style="list-style:none;padding:0;display:grid;gap:10px">
  <li class="act"><b>1. Constant Gale</b>: Arcane Surge permanente (mana e cast speed).</li>
  <li class="act"><b>2. Storm's Recollection</b>: os remnants reaparecem uma vez e são coletados de mais longe (mana e infusões).</li>
  <li class="act"><b>3. Shaper of Storms</b>: todo dano contribui para shock. <b>É a chave do anel</b>: pegue antes do Call of the Brotherhood.</li>
  <li class="act"><b>4. Strike Twice</b>: dois shocks ao mesmo tempo no inimigo.</li>
</ol>
</section>

<section id="extras"><h2>Quests e Jeweller's grátis</h2>
<div class="tbl fit"><table class="split"><colgroup><col style="width:30%"><col style="width:70%"></colgroup><thead><tr><th>Onde</th><th>Escolha</th></tr></thead><tbody>
<tr><td>Ato 2 · Valley of the Titans</td><td>30% increased Charm Charges gained</td></tr>
<tr><td>Ato 3 · Venom Crypts</td><td>25% increased Mana Regeneration Rate</td></tr>
<tr><td>Ato 4 · Tattoos</td><td>As 3 resistências</td></tr>
<tr><td>Ato 4 · Goddess of Justice</td><td>30% increased Mana Recovery from Flasks</td></tr>
<tr><td>Ato 4 · Shark Fin</td><td>Kaom's Lesson: 30% Armour, Evasion e Energy Shield</td></tr>
<tr><td>Ato 2 · Buried Shrines</td><td>1º encontro da mecânica: Lesser Jeweller's → no <b>Ember Fusillade</b></td></tr>
<tr><td>Ato 3 · Sandswept Marsh</td><td>Cesto no Orok Campsite: Lesser Jeweller's → no <b>Orb of Storms</b></td></tr>
<tr><td>Ato 4 · Ngakanu</td><td>1º encontro da mecânica: Greater Jeweller's → no <b>Orb of Storms</b></td></tr>
</tbody></table></div>
<p class="sub">Os lugares dos Jeweller's podem mudar na 1.0. Faça as quests opcionais: dão pontos, pontos de weapon set e Spirit (100 no fim da campanha).</p>
</section>

<section id="comet"><h2>Troca para Comet (Cast on Elemental Ailment)</h2>
<div class="why">
  <div><h3>Checklist da troca</h3><ul><li>Shaper of Storms pego</li><li>Call of the Brotherhood</li><li>Fogo extra: Desert Rune (18%) ou prefixo no cajado</li><li>Spirit 160: CoEA 100 + Siphon 30 + Mana Remnants 30</li><li>Qualidade no CoEA</li><li>Mana confortável</li></ul></div>
  <div><h3>Spirit</h3><p>Faltam <b>60 no equipamento</b>: peito com ~40 + Ventor's Gamble com 20 (também arruma resistência), ou corrupção de elmo, ou amuleto raro com Spirit.</p></div>
  <div><h3>A conta da energia</h3><p><b>Freeze = 10 por Monster Power</b>, shock = 1, ignite = 1 + conta pelo dano. Boss = 20 de Monster Power, então 1 freeze = 200. O Comet custa <b>240</b> (antes 300).</p></div>
  <div><h3>Pouco Comet?</h3><p>Confira se está congelando, dando shock e ignite. Suba nível e qualidade do CoEA, use Boundless Energy. Evite mapa com "increased Elemental Ailment Threshold".</p></div>
</div>
<p class="note"><b>Yoke of Suffering</b> (amuleto, opcional e barato): +20% de dano recebido por tipo de ailment; com os 3, são 60%. <b>Chaos Inoculation</b> com ~4k de ES (não precisa ser junto com o CoEA). Ao virar CI: <b>tire o Heavy Buffer</b> e confira se o flask de mana não tem mod que tira vida.</p>
</section>

<section id="equip"><h2>Equipamento</h2>
<div class="tbl fit"><table class="split"><colgroup><col style="width:26%"><col style="width:74%"></colgroup><thead><tr><th>Slot</th><th>Prioridade</th></tr></thead><tbody>
<tr><td>Cajado · campanha</td><td>Nível de todas as magias, cast speed, spell/elemental damage, gain as extra, nível de fogo/raio, mana regen</td></tr>
<tr><td>Cajado · Spark</td><td>Nível de magias/raio, spell/lightning damage, cast speed, gain as extra, mana regen</td></tr>
<tr><td>Cajado · Comet</td><td>Nível de magias, spell/<b>cold</b>/elemental, cast speed, <b>extra fire</b>, extra cold. Com o anel, frio vale mais que raio.</td></tr>
<tr><td>Runas da arma</td><td>Iron (spell damage 25–60%), Desert/Glacial/Storm (extra 12–18%). As mesmas runas em outras peças dão resistência.</td></tr>
<tr><td>Amuleto</td><td>Nível de magias, cast speed, spell damage, Spirit, ES, vida (antes do CI), mana regen</td></tr>
<tr><td>Peito e elmo</td><td>ES alto (Spirit no peito), resistência. São os slots que mais dão ES.</td></tr>
<tr><td>Luvas</td><td>ES, resistência</td></tr>
<tr><td>Botas</td><td><b>Movement speed</b>, ES, resistência</td></tr>
<tr><td>Anéis</td><td>Resistência, cast speed, dano de frio/raio, mana. Um vira Call of the Brotherhood; o outro arruma resistência/mana (ou Ventor's Gamble).</td></tr>
<tr><td>Cinto</td><td>Resistência, geração de charge de flask, slot de charm</td></tr>
<tr><td>Charms</td><td>Thawing, Stone, Grounding</td></tr>
<tr><td>Uniques baratos</td><td>Glowswarm (anel), Birthright Buckle (cinto), Luminous Pace e Wanderlust (botas), Lifesprig (arma), Goldrim (elmo), Threaded Light (off-hand). Nenhum é obrigatório.</td></tr>
</tbody></table></div>
<p class="note"><b>Buff de última hora (10/12, véspera da 1.0):</b> o mod <b>rúnico</b> do cajado dá até <b>99% more spell damage</b>, ou seja, dobra o dano com um mod só (perder 2 níveis de gema era ~20%). Também existe um prefixo híbrido com <b>40% more damage + mana</b>. Varinha chega a 60% more e foco a 20% more (80% no total, mas o foco dá ES e defesa): o AP continua recomendando <b>cajado</b> (todo o dinheiro numa peça só) e craftar no <b>Leakart</b>. Varinha + foco é opção quando tiver dinheiro sobrando.</p>
<p class="note"><b>1.0:</b> nível de gema virou prefixo e ficou menor; spell damage virou "more". Não fique só atrás de nível de gema. Na campanha, só o cajado importa de verdade: pegue cajado do chão e faça transmute → augment → regal.</p>
</section>

<section id="mana"><h2>Mana e anoint</h2><div class="why">
  <div><h3>Mana (alguns, não todos)</h3><p>Efficiency II, Mana Remnants com Abundant Remnants e Remnant Potency, qualidade no Mana Remnants, mana regen no equipamento e na árvore, Efficient Killing, Clarity II, Glowswarm ou Birthright Buckle, Zenith II acima de 90% de mana.</p></div>
  <div><h3>Anoint</h3><p>Conservative Casting (mana), Efficient Killing (mapa), Empowering Infusions (dano), Emboldened Avatar (ailments para o CoEA).</p></div>
</div></section>

<section id="boss"><h2>Rotação de boss</h2>
<p>Enquanto o boss está invulnerável na entrada: <b>Frost Bomb debaixo dele → Elemental Weakness → Sigil of Power → Firestorm → Mana Tempest</b>, e aí Orb + skill principal (Ember na campanha, Spark nos mapas; o Comet cai sozinho). Pack comum: só Orb + skill principal.</p>
</section>

<section id="ferramentas"><h2>Regex de vendedor e filtro</h2>
{rx('Regex rígido', r'"\d+% i.+mov|^\+.*ills$|taic|chim|oari|ttun|ipho"', 'cola na busca do vendedor')}
{rx('Regex mais amplo', r'"y: r|ch.+res|\d+% i.+mov|ell.*ge$|\d l.+da|^\+.*l sp.*ls$|^\+.*ng sp.*ls$|spiri|st spe|\d.+life|s: (am|ri|st)"', 'quando o equipamento estiver ruim')}
<p>O vendedor muda a cada nível: confira sempre (arma e <b>bota com movement speed</b>). Filtro: <b>AnimePrincess 1.0 Spellcaster Leveling</b> (siga no site de filtros; fica azul-claro nas opções do jogo). Raro com ES em azul-claro e cajado raro: pegue.</p>
</section>

<footer>Fonte: guia "[1.0] SPARK COMET Stormweaver" do AnimePrincess no Mobalytics (9/12/2026) e o vídeo do guia. Resumo em texto no repositório: <code>poe2/GUIA_AP_SPARK_COMET.md</code>.</footer>
</div>
</body></html>
'''
open(os.path.join(ROOT, 'poe2', 'spark-comet.html'), 'w', encoding='utf-8').write(page)
print('spark-comet ok', len(STAGES), 'etapas')
