# CLAUDE.md — contexto do projeto (leia antes de começar)

Este arquivo é lido automaticamente em toda sessão nova. Ele existe para ninguém precisar reler a conversa inteira.
**Quando terminar algo importante, atualize as seções "Estado atual" e "Pendências" deste arquivo e faça commit junto.**

## Quem é o usuário e como responder
- Joga **Path of Exile 1** (liga **3.30 Covens of Umbra**) e **Path of Exile 2** (prepara a **1.0, lançamento 11/12/2026**).
- **Responder sempre em português (Brasil)**, direto e prático. Fala informal; mensagens por voz chegam com erros de transcrição ("POI" = PoE, "Never5" = NeverSink, "ciborgue" = sirgog, "Covis" = Covens).
- Gosta de **farmar muitas Divines por hora**; mapeia rápido e **paga carry de Ubers no TFT** (The Forbidden Trove). Não precisa de build de boss.
- Conta PoE 1: `Hygopenido#4999`. **Nunca pedir, guardar ou mostrar o POESESSID.**
- Prefere coisas prontas para copiar (links de trade, regex completos, PoB) e páginas visuais no site.

## O repositório e o site
- Repo **`Jantare/poe-builds`** → site **https://jantare.github.io/poe-builds/** (GitHub Pages, branch `main`, raiz).
- Commits direto na `main`, mensagem em português. Testar antes de publicar (ver "Como testar").
- Páginas:
  - `index.html` (gerado): Mais seguras, Do YouTube (3.30), Apostas, ferramentas (Baú, Preço, Mercado), Farm.
  - `builds/*.html` (gerados): seguras = RF Chieftain, Earthshatter Berserker, Poison SRS Necro, Storm Burst Hierophant, Toxic Rain PF; YouTube = **Blight of Contagion Trickster** (Ky), EA Ballista Hierophant, Absolution Necro, Cyclone Necro, Animate Weapon Necro; apostas = Trickster ED, Trickster Fireball, Warden tinturas, Hierophant Ballista. **Spark (Trickster e Saboteur) foi removida** — não rendeu na liga.
  - Cada build: seção "Atualização 3.30" (`tools/updates_330.py`: dicts `U`, `NINJA` = popularidade no poe.ninja, `WARN` = avisos), árvore, **gemas estilo pobb.in** (`tools/pobview.py` + `assets/pobview.js`: seletor por ato, cor da gema, onde conseguir por classe — dados `data/gem_info.json` do exile-leveling, MIT), equipamento com **"Comprar pronto"** (`tools/trade.py` + `assets/trade.js`, liga padrão `Covens`).
  - `farm/`: página principal + uma por mecânica (`tools/gen_farm.py`, `tools/farm_content.py`). **Árvore do Atlas 3.30 oficial** desenhada com a arte da GGG (`tools/atlas_plan.py`, `tools/atlas_render.py`, `data/atlas/`). Seção **Combinações de farm** (6 combos: nosso Shrines → Legion → Ritual + Harvest leve; Shrines → Legion; sirgog 60 pontos; Legion + Beyond; Ritual + Harvest; POEGuy Blight + Ultimatum + Minério) e análise "Ainda vale a pena?" de 15/11.
  - `mercado/`: preços ao vivo do poe.ninja (mais caros, por farm, por categoria, **Gemas**). Dados em `https://raw.githubusercontent.com/Jantare/poe-builds/mercado-data/mercado.json`, gerados a cada 30 min pelo workflow `.github/workflows/mercado.yml` (`tools/fetch_prices.py`, ramo `mercado-data` com 1 commit só).
  - `bau/`: **Meu Baú** — `bau.py` vira `bau.exe` pelo workflow `bau-exe.yml` (release `bau-latest`, com autoteste no Windows). Valor do baú por aba + **verificador de preço** (Ctrl+C no item → preço do poe.ninja; `bau/precheck.py`). Ligas vêm da API oficial + poe.ninja; `CURRENT_LEAGUES` e `APP_VERSION` em `bau.py`.
  - `preco/`: guia do verificador do Baú + Awakened PoE Trade.
  - `craft/`: simulador de craft (Monte Carlo com pesos do PoB).
  - `poe2/`: **plano para o PoE 2 1.0** (ver abaixo).

## Como gerar e testar (cuidados)
- Builds: `python3 -I tools/gen_site.py <tree.json 3.29 do PoB> tools/spark-source.html`.
  **O gerador de árvore das Apostas não é determinístico.** Depois de gerar, restaurar do HEAD a `<section id="arvore">` das páginas trickster-ed, trickster-fireball, warden-tinturas e hierophant-ballista e os `data/pob/*.txt` delas (`git checkout HEAD -- …`), para não trocar árvores que o pessoal já copiou.
- Farm: `python3 -I tools/gen_farm.py` (determinístico).
- Testar com `python3 -m http.server` + Playwright (celular 390px e desktop 1280px): sem overflow horizontal, sem erro no console, links funcionando.
- PoB: códigos são base64url(zlib(XML)); raw do pobb.in em `https://pobb.in/<id>/raw`.

## Fontes de dados que funcionam
- **poe.ninja**: economia (`poe1/api/economy/exchange/current/overview?league=Covens&type=…`, `…/stash/current/item/overview…`) e **builds** em protobuf (`poe1/api/builds/<versão>/search?overview=covens&type=exp[&skills=Nome]`; versão em `poe1/api/data/index-state`; dicionários `poe1/api/builds/dictionary/<hash>` no formato "NDIC": tamanhos 1 byte + nomes). Dá para ver skills, classes e **nós do Atlas mais usados**.
- GGG: `pathofexile.com/api/leagues?type=main`, atlas/skill tree exports no GitHub (`grindinggear/*-export`).
- YouTube: busca funciona; **oEmbed** dá título/canal. Página do vídeo e descrições costumam ser bloqueadas na nuvem ("não sou robô").
- **Bloqueados na nuvem**: Mobalytics e trade oficial (Cloudflare), poebuilds.cc (fora da rede). Não contornar — pedir ao usuário o link do pobb.in/descrição, ou rodar a sessão no PC dele (Claude Desktop / `claude remote-control`).

## Estado atual (PoE 1 · Covens)
- Personagem: Spark não rendeu; Blight Trickster ele **não gostou** (página fica no site). Estava morrendo em T1. Recomendado: **RF Chieftain** (Pohx https://www.youtube.com/watch?v=QHdav1bFVls) ou **Static Strike Guardian** (Aleshxile https://www.youtube.com/watch?v=1lNHXQ8vxps). Ainda não decidiu.
- Farm: Legion com **Blood Feud = Maraketh** (Emblem ~1 div, Crystal ~45c). Ritual vale pelas **Omens of Fortune / Connections**. Threads baratas (usar, não vender). Maioria dos jogadores pega Shrines; Legion e Ritual com pouca concorrência.
- **Filtros** (fora do repo, no PC dele): `3.30_LeagueStart_Jantare`, `3.30_Fase2_Amarelos_Jantare`, `3.30_Fase3_Vermelhos_Jantare` — NeverSink 8.21.0a (3-Strict Cobalt) + personalizações do filtro antigo "3.29_marcaosoaresoficial". Para atualizar: aplicar as diferenças (liga/desliga, Show/Hide, estilo) entre o NeverSink 8.20.0b original e o filtro antigo sobre o NeverSink novo.

## PoE 2 (rumo à 1.0, 11/12/2026) — página `poe2/`
- **Notas OFICIAIS da 1.0 saíram em 7/12 às 22h de Brasília** (pathofexile2.com/community/post/683; o fórum e esse site dão 403 na nuvem, o usuário colou o texto). Lançamento: 11/12 às 16h de Brasília. Resumo na seção "Notas OFICIAIS" abaixo.
- Vídeo de classes da 1.0 do "P" (17 mil horas, colado em 5/12): o início de liga dele seria **Spark com Cast on Critical/Ailment, Orb of Storms e ES/CI numa Sorceress ou Witch**, exatamente o nosso Plano A. A Stormweaver é a escolha natural para elemental; a Disciple of Varashta é starter forte e barata (jinns); a Blood Mage também roda Spark crítico. No Knight: guard pelo block e Liberator's Chariot. No Infiltrator: totem que detona hazards.
- **Plano A: Spark Stormweaver** (Sorceress) — Spark desde a primeira área; endgame crítico + **Cast on Critical com Comet**, depois CI. Referência: guia da animeprincess (0.5.5). Ascendência: Constant Gale → Strike Twice → Shaper of Storms → Storm's Recollection. Risco: crítico sai da árvore na 1.0 (vem do equipamento).
- **Live do AP de 5/12** ("PoE 2 1.0 Prep | Spark League Start Practice + Campaign Secrets"; o print mostra o vídeo como watch?v=2anUdvQaV9E, conferir). É treino na 0.5.5, já nos interlúdios. No fim da campanha:
  - Spark limpa; o dano de boss vem do **Ember Fusillade** (nível 14, ~3.300 de DPS), com Flame Wall (os projéteis que atravessam ganham fogo), Frost Bomb (Exposure de frio), Orb of Storms (infusão de raio, ~990 de DPS) e Elemental Weakness.
  - O chat lembra do +2 no limite de skills elementais (Multiplying Squalls → mais Orbs).
  - O "Infuse Lady" que o usuário ouviu = Ember Fusillade.
  - No ato 3 (18:59 da live) a lista de gemas mostra Flame Wall, Frost Bomb, Orb of Storms, Ember Fusillade e Elemental Weakness, **sem Spark à vista**. Ou seja, na campanha o AP upa de **Ember Fusillade + Orb of Storms**, e a Spark (o título é "Spark League Start") deve entrar depois/nos mapas. Conferir no VOD.
  - Arma que ele olhou no vendedor (Servi, ato 3): Gelid Staff com 100% de spell damage, +154 de mana, 22% de cast speed e Freezing Shards.
  - Bate com a rota do TwXiaoJi (Frost Bomb + Orb of Storms → Ember Fusillade no boss).
- **Alternativa forte ao Plano A: Spark CoC numa Blood Mage (Witch).** O usuário já jogou de Blood Mage e quer voltar. Vídeos falam em nós buffados, mas oficialmente só está confirmado o rework (skills e curses novos, Corrupted Blood refeito, Exsanguinate volta, foco em bleed); os números saem nas notas. Argumento principal: o crítico sai da árvore, mas a Blood Mage tem crítico na ascendência (Sunder the Flesh = crítico base 15% nas magias; Gore Spike = dano crítico por vida), então deve sofrer menos com a mudança que a Stormweaver. Defesa: vida + Grasping Wounds + leech (Vitality Siphon, 20%) + Life Remnants. Na 0.5 a melhor Witch foi a Spark CoC Comet Blood Mage (NRV Gamer). Conferir nas notas se Sunder the Flesh continua.
- **Rota de campanha de referência (Sorceress):** TwXiaoJi, Lightning Warp Chronomancer, nível 1 → mapas em 3h50 (vídeo cs-vXLi9fyM; PoB poe.ninja/poe2/pob/2be37, que é bloqueado na nuvem). Planilhas públicas com gemas e árvore por ato: inglês `1AeqYa-PH4wiah0L0yea8wduxxtWrrfqi4FqwMgW6BGk`, chinês `1XuTa02kXcZwYEXVOi8aFNFD2e2mJ1WoZnvLsLwEESuc`. O conteúdo fica em imagens e caixas de texto: baixar com `export?format=xlsx` e ler `xl/drawings` e `xl/media`. Ordem das skills: Spark + Contagion/Frost Bomb (ato 1) → Essence Drain/Volcano → Ember Fusillade + Mana Tempest (ato 2) → Arc + Lightning Warp + Blasphemy (ato 3) → Ball Lightning (ato 4). Versão 0.x: conferir na 1.0.
- **Plano B mudando (3/12): o usuário gostou do Duelist.** A opção que estudamos é **Knight com Cyclone**:
  - Cyclone em Blood Stance com espada de duas mãos; o Squire leva uma lança com Blood Hunt; banner Vaal (cria blood ground, que o Cyclone puxa).
  - O Squire é forte e Rogers disse que, se ficar forte demais, só mexe na 1.1.
  - O Cyclone gasta ~49 de mana por segundo.
  - O combo de Buried Blades (sand) vai levar nerf.
  - O Master-at-Arms ainda não foi mostrado.
  - Nos playtests ele foi considerado muito forte ("strong"). O risco é nerf antes da 1.0: o Buried Blades já foi avisado; o resto só nas notas.
  - Fonte: https://poe2.evergamer.com/duelist-builds-for-1-0 e /knight.
- **Plano B antigo / C: Shadow (classe nova Dex/Int)** — tudo ainda é ideia até as notas da 1.0. A classe é adaga + stealth + armadilhas + Impale (não magia), então Shadow Spark ficou improvável; o mais forte nas demos foi **armadilhas** (Fire/Poison/Void Trap + Detonate + Contingency Plan, explodindo ao sair do stealth) com a adaga só para mover (Shroud, Viper Strike) no weapon swap.
  - Fontes: resumo da ExileCon dia 2 (https://pathofexile.gg/exilecon-2026-day-2) e Talkative Tri "ALL 21 PoE2 1.0 Shadow Skills" (vW0LN5QsU5A, demo da Tailândia; nomes das skills podem estar mal traduzidos).
  - Ranking das demos: 1 armadilhas, 2 veneno na adaga, 3 stealth, 4 adaga física/Sombras, 5 Blade Vortex (fraca). Eclipse (skill final) com dano baixo. Dúvida: armadilha é explosão — falta ver se limpa mapa rápido.
  - Fubgun ("The Fastest Class in 1.0", gEtYLH_XKjQ): os personagens das demos eram fracos (itens azuis, sem ascendência, 4 links), então no jogo de verdade o dano deve ser 2,5–3× maior. A **mobilidade** vem do Shroud, que reseta a recarga quando mata, num ciclo Shroud → ataque → Shroud. Stealth dá +3% de dano por ponto de Darkness (30 = +90%). Armadilhas são **ótimas em boss** (Impale com Cluster/Shrapnel → Electrocute Trap → Freezing Trap extrai), mas **fracas para limpar**; a única que limpa bem é a Null/Void Trap (caos, raio 3,2 m, aplica Engulfed in Darkness). A adaga tem boa área. Eclipse com equipamento é absurda (ele discorda do Tri). Conclusão para farmar mapa: adaga + Shroud parece melhor que armadilha pura.
  - Ainda não está na página `poe2/` (usuário preferiu esperar as notas).
- **Notícias até 3/12** (fonte boa e com links: https://poe2.evergamer.com/every-announced-1-0-change e as páginas "1-0-news-as-of-…"). Notas ainda não saíram.
  - **Crítico só nos itens**: sai da árvore. A árvore ganha "centenas de stats novos" e os jewels vão para dentro dos clusters.
  - **Suportes**: rebalanceados. Penetração de fogo, frio e raio vira um suporte só; o Chain não penaliza mais o primeiro hit; o Bleed support foi removido; dá para recortar suportes.
  - **Campanha**: Atos 5 e 6. Os Interlúdios saem da campanha e viram mapas, então a rota do TwXiaoJi muda. Poison dura ~6s.
  - **Atlas**: ~70 nós, uns 50 na primeira Pinnacle. A mecânica se joga direto do hub depois da quest.
  - **Liga Conquerors of Wraeclast**:
    - Exército do Varek com batalhas na campanha; suprimentos garantidos em toda área.
    - Tesouro do boss dá ouro e material de craft. O Reforging troca o mod escolhido por um aleatório já fractured; o Infused Blood adiciona mod específico.
    - Castelo no endgame com facção Karui, Ezomyte ou Maraketh, uma por conta na liga.
    - Até 3 comandantes rodam mapas sozinhos (ficam com o ouro).
    - Mais de 100 castelos compartilhados: segurar um dá rarity, e a facção ganha um bônus menor.
  - **Shadow**: ascendências Assassin (ainda sem detalhes) e Infiltrator (mostrada em 2/12). O Infiltrator tem Expert Planning: +1 uso de recarga em todas as skills e 30% de recuperação de recarga.
  - **Assassin vazado em 3/12** (não confirmado; prints de um post do r/PathOfExile2, organizados em https://vaal.tools/release-1-0/assassin/):
    - Soul Collector: 1 Killstreak por Power de inimigo morto.
    - Killstreak: bônus permanentes na área. 25 kills = +15% evasão/ES, 60 = 20 Reaper's Touch, 150 = inimigos Haunted, 250 = +8% velocidade de skill, 400 = Intimidate ao matar, 600 = até +40% de crítico, 1000 = Culling Strike em Unique. O contador reseta se ficar 8 segundos sem matar.
    - Reaper's Touch: até 100 cargas, que dão Culling Strike em normal/magic; +15% de dano em Unique.
    - Lethal Venom: veneno 30% mais rápido e Necrotic Poison.
    - Prospero's Blade: Soul Contracts; bosses únicos soltam Prospero's Coins (equipa 2).
    - Ascendância de mapear rápido: combina com o Plano B.
  - **De 3/12 a 5/12** (Rogers no playtest de Los Angeles, via P4wnyhof):
    - Shroud + Pounce vai levar nerf antes do lançamento.
    - O Hooded One recorta gemas de skill e de suporte por ouro.
    - A liga traz um item que sobe 1 tier de um mod nos níveis 1 a 30.
    - Os canalizados mantêm a stance (Blood Stance → Cyclone).
    - Facção pode ser trocada e não tem loot exclusivo; os castelos PvP vêm no fim do endgame.
    - Vídeos novos da GGG: hotswap controle/mouse, pausa ativa e couch co-op com duas contas.
    - Assassin e Master-at-Arms seguiam sem showcase em 6/12.
  - Ligas de 4 em 4 meses em 2027 (abril, agosto e dezembro). O lançamento deve ser 11/12 às 16h de Brasília (19:00 UTC, segundo a Microsoft Store).
- **Notas OFICIAIS (8/12): o que importa e o que difere do vazado:**
  - **Nerfs novos para o Plano A** (não estavam no vazado):
    - **Spark**: projéteis do mesmo cast só acertam o mesmo alvo a cada 1s (era 0,66s), ou seja, menos dano em boss.
    - **Cast on Critical**: tiraram um multiplicador escondido que dava energia demais.
    - **Arma de caster**: +nível de gema no cajado vai até +4 em todas (era +6) e +5 por tipo (era +7); varinha +3/+4 (era +4/+5); foco +1. Esses mods viraram **prefixo**. Os prefixos de spell damage e de dano por elemento viram "more damage", com valores menores (ainda não fechados), e virão sufixos novos.
    - **Critical Weakness** acumula até 10 (era 20).
    - **Orb of Storms** virou gema Tier 5 (era Tier 3): chega mais tarde na campanha.
  - **Buffs que o vazado não tinha:**
    - Infusions do Orb of Storms, Frost Bomb e Living Bomb são coletadas automaticamente a qualquer distância (bom para o combo Ember Fusillade).
    - Exposure -30% (era -20%).
    - Arc com mais dano (31–585 no nível 20, era 20–386).
    - Arcane Surge dura 8s; o suporte Arcane Surge ativa com 40% da mana gasta.
    - Elemental Weakness dura mais.
    - Chain não penaliza o primeiro hit.
    - Mysticism refeito: 15% more spell damage com ES cheio.
    - Find Weakness (ex-Ambush) aplica 5 Critical Weakness em inimigo com vida cheia.
    - Comet agora tem 2,4s de conjuração base (escala com cast speed; antes 1s + 1s fixo).
    - Idle Hands refeito: bonecos lançam as suas magias.
    - Midnight Braid dá Arcane Surge ao usar flask de mana.
    - Qualidade máxima de item 50%.
  - **Confirmado:**
    - Controlled Destruction 30%, Elemental Penetration, Charged Sparks (o II se chama **Polar Sparks**), Innervate, Supercritical 75%.
    - Pinpoint Critical e Inexorable Critical I/II não dropam mais.
    - Runas (a Tempest se chama **Storm Rune**), amuleto e anel, cast speed menor.
    - Crítico em luva; Seed of Cataclysm 25–40%; "of Unmaking" 35–40%.
    - Ember Fusillade com Gemling: **25%** less damage (o vazado dizia 20%).
  - **Blood Mage:** Gore Spike removido; **Dominion of Blood** (skill Dominate); Blood Barbs → Exsanguinate; **Sanguine Tides** (exige Vitality Siphon) → **Blood Reservoir**. Sunder the Flesh não é citado. **Stormweaver sem mudança.** Invoker buffado (15% de extra frio/raio).
  - **Charms:** máximo de 6 slots; cinto +1–2; **Rune of Liberation** na arma dá +1. A Legacy of Elevore perdeu o +1 slot. Pragmatism (peito) dá +1–3 slots, mas desliga os charms em troca dos bônus Wildwood. O Golden Charm não é citado.
  - **Ailments:** Poison **4s** (o vazado dizia 3s); Bleed com 30% de magnitude e 8s em monstro; Ignite 5s.
  - **Duelist, Shadow e ascendências novas:** só as listas de skills (Duelist: Cyclone, Engage, Eviscerate, Skewer, Worldcutter e outras; Shadow: Shroud, Weaver's Trap, Nightmare, Viper's Bite e outras). **Nenhum nó de Knight, Master at Arms, Assassin ou Infiltrator nas notas.**
  - **Shadow nas notas oficiais:**
    - Skills: Blade of Night, Blade Vortex, Cloak of Darkness, as armadilhas Cluster, Concussive, Electrocution, Fire, Freezing, Null, Poison e Weaver's Trap, Contingency Plan, Detonate, Duplicity, Eclipse, Ethereal Knives, Grim Bargain, Jagged Edge, Nightmare, Pestilent Volley, Scrap Collector, Shadow Assault, Shadow Extraction, Shroud, Viper's Bite, Viper Strike, Whirling Blades e Whispers of the Damned.
    - Keystone **Embrace the Night**: sem Spirit, Nightguard 100 +10 por nível, o dano sai primeiro do Nightguard e a reserva dura 5s.
    - **Hazards (armadilhas) mexidos**: só disparam armados, a duração só corre armada e não resetam ao rearmar. Rearm I virou Tier 1 (25% surpassing) e Rearm II 35%.
    - Suportes novos: Multitrap, Planned Fuse, Conceal, Beguiling, Resilient e Volatile Shades, Sharpened Blades, Blade Eruption, Impaling Blade I–III, Galvanising Blades, Gouge, Excision, Skitterbots.
    - **Poison 4s + Necrotic Poison** (não conta no limite de venenos); chance de poison e bleed **saiu da árvore**; Impale com no máximo 20 e explosão em alvo envenenado.
    - **Pounce nerfado** (0,35s de tempo de ataque adicional, uso mínimo de 0,5s); o Shroud não é citado.
    - Unique **Deathblow** agora dá **Reaper's Touch** (a mecânica que vazou do Assassin), o que reforça o vazamento. Gloomform cria Shades ao rolar.
  - **Endgame e ligas:**
    - Árvore do Atlas refeita com **75 pontos**, vindos de mapas com ícone da fortaleza e de quests.
    - Pinnacle de mecânica dá 3 pontos (confirmado).
    - Ritual: saem as **Omens of Chaotic Rarity, Quantity, Monsters e Effectiveness**.
    - Essence of the Breach dá +20% de qualidade máxima como mod fractured.
    - O Corrupted Precursor Beacon garante "of Unmaking".
    - Headhunter nerfado (confirmado). Interlúdios removidos.
    - O set dos desafios se chama Lordsworn.
- **Live do AP de 7/12 (antes das notas oficiais; transcrição colada pelo usuário):**
  - Campanha com Ember Fusillade + Orb of Storms, que é melhor no dia 1; ele vai fazer um guia de leveling alternativo. No endgame voltou para a **Spark**: mesmo num 4-link "feels a million times better", não precisa mirar, congela, e o Fusillade é glass cannon. Conclusão dele: "spark's better".
  - Árvore genérica de magia elemental serve para qualquer skill (Spark, Arc, Fusillade). Elemental Equilibrium converte a infusão de raio em frio, e com ela a Spark solta a nova de frio. Arc é viável, mas é preciso mirar (melhor no controle).
  - Gatilho: ele preferia **Cast on Elemental Ailment com o Adonia's Ego** (varinha única, nível 65: o buff Pinnacle of Power faz todo dano elemental aplicar todos os ailments) a CoC no começo. A alternativa é CoC com as luvas **Maligaro's Virtuosity** (anulam a penalidade de dano crítico de suportes como o Pinpoint Critical). O spell disparado seria o Comet.
  - Ritual é difícil antes do CI e dá uniques aleatórios. Para começar ele recomenda **Expedition** (escolhe a recompensa: gemas, suportes, jeweler's).
  - Não vai de Shadow ("todo mundo vai"). Achou a Infernalist interessante, mas teme o Dark Magus morrer. Disse que com o nerf vai ter menos gente de Sorc, então os itens ficam mais baratos.
- **E as notas oficiais pegaram exatamente isso** (live de 8/12 "RIP Adonia's Ego"): o Pinnacle of Power perdeu os +5s por Power Charge consumida (agora 12s fixos) e o **Pinpoint Critical não pode mais ser obtido**, o que enfraquece a rota Maligaro. Somam-se o nerf da Spark (1s por alvo) e o do CoC. Esperar a conclusão do AP.
  - A lista de nerfs e buffs que o AP montou na live de 8/12 (print): Adonia's Ego; nós de máximo de cargas removidos (sobra só +1 nos notables que davam +2, então fica mais difícil juntar Power Charges); "Spark +3 projéteis (era +4)" é **só a qualidade Gemling** e não afeta; Spark 1s por alvo; Pinpoint Critical; energia do CoC agora limitada a 100% do limite de ailment, no máximo o Monster Power do alvo por hit. Buffs: Comet, infusions coletadas sozinhas, Exposure.
- **VEREDITO DO AP (live de 8/12, já com as notas oficiais): "We're going Stormweaver 100%", com Spark + Comet via Cast on Elemental Ailment (CoEA). Plano A mantido nesse formato.**
  - A build é, nas palavras dele, "mais uma build de Comet que de Spark": a Spark (com o Orb of Storms) aplica os ailments, e o **CoEA dispara o Comet**. **Sem crítico** no orçamento baixo e médio (Controlled Destruction); CoC "ficou bem pior" no teste dele.
  - Peças-chave:
    - **anel Call of the Brotherhood** (unique comum: chance orb ou Ritual), que converte o dano de raio da Spark e do Orb em frio, então tudo congela;
    - nó da Stormweaver **"todo dano pode dar shock"** (Shaper of Storms), que soma shock ao freeze. É isso que faz a Stormweaver ser a única ascendência que fecha a conta;
    - "gain as extra fire" no cajado ou no Heart, para também dar ignite.
    - Custa quase nada. Alternativa: Ice Nova no lugar da Spark (não precisa do anel), na mesma árvore genérica.
  - Leveling: **Ember Fusillade + Orb of Storms** na campanha e Spark a partir dos mapas (o 5-link vai na Spark). Ice Nova também serve para upar.
  - Nerf de 1s da Spark: "exagerado", pega a Spark pura em arena pequena; o dano em boss vem do Comet. **Comet foi buffado** e continua o melhor spell para o gatilho. **Firestorm buffado** pode ser um botão de nuke (troca o Arcane Surge da ascendência); ele tende a ficar com o Arcane Surge. Shaper of Winter é ruim.
  - **Arc: correção.** Perdeu o multiplicador "more", então o ganho de dano base dá praticamente empate (~1%). Ele não gosta de Arc no teclado (é preciso mirar).
  - Luvas Maligaro: sem o Pinpoint Critical deixaram de ser prioridade. Usar luva defensiva; +2 de projétil é opcional.
  - Mapa: evitar o mod "monsters have increased Elemental Ailment Threshold" (diminui os Comets).
  - Endgame: Ritual fica bom **depois do CI**; antes disso, ir para Expedition para escolher recompensa. Abyss: mapas com quant para dropar Omens.
  - Infernalist descartada. O guia sai no Mobalytics em 9 ou 10/12, junto com um vídeo. Vai fazer um guia novo de craft de varinha.
- **Notas da 1.0 VAZADAS (7/12, Tencent/China, traduzidas em https://poe2db.tw/us/Version_1.0.0; nomes novos podem mudar, conferir com as oficiais):**
  - Blood Mage: **Gore Spike removido**; Sunder the Flesh não aparece (deve continuar). Novos: Blood Dominion (Domination: amaldiçoa área, inimigos viram aliados ao morrer), Blood Barbs → Exsanguinate, Tide of Blood (exige Vitality Siphon) → Blood Vessel. Stormweaver **sem mudanças** na lista.
  - Crítico sai da árvore (com exceções); nós de máximo de cargas removidos; Supercritical 75% (era 100%); **Pitiless/Pinpoint Critical não dropam mais**. Elemental Penetration substitui as 3 penetrações. Controlled Destruction 30% (era 25%). Empowered Spark I → Charged Spark (ao gerar Power Charge, as próximas 3 magias disparam Charged Spark); II → Arctic Spark.
  - Spark, Comet, Cast on Critical, Orb of Storms, Frost Bomb e Flame Wall **sem mudança base**. Ember Fusillade só mexe no efeito do Gemling (20% less damage).
  - Runas de cajado/varinha buffadas: Iron 25–60% spell damage (era 20–35%), Tempest/Desert/Glacial 12–18% extra (era 6–12%), Body +75 ES.
  - Flasks: passivas ~2× mais fortes; efeitos "durante o flask" viram duração fixa. Freeze/Pin podem ser consumidos várias vezes. Poison base 3s. Totens usam suas recargas e consomem Infusions.
  - Cyclone, Duelist (140 passivas novas), Knight e Master-at-Arms entram, sem detalhes de números; Shadow com 166 passivas e keystone Embrace the Night (sem Spirit, Nightguard). Headhunter **nerfado** (+10–20 Str/Dex, era 20–40).
  - Endgame: Pinnacle de mecânica dá 3 pontos de Atlas (era 6); menos mecânica aleatória no começo; runas dão 1/3 de rarity em normal. Ritual e Breach sem mudanças (22 passivas de Breach na área do Warrior).
- **Estratégia combinada em 7/12 (após o vazado):** campanha e começo de mapa com Spark **sem crítico**: runas Iron/Tempest no cajado, Controlled Destruction, Elemental Penetration, Innervate e Charged Spark. **Cast on Critical (CoC) vira etapa posterior**, quando houver crítico pelos itens: arma com crítico alto e "of Unmaking", luvas com chance de crítico, Seed of Cataclysm, Critical Weakness. O CoC continua no jogo; só fica mais caro de montar.
- **Leveling do usuário (treino na 0.5):** Ember Fusillade carregado pelo Orb of Storms, com uma arma montada para ele. Gostou e talvez continue na 1.0, porque o Controlled Destruction vem cedo. A visão dele: na 1.0 o CoC deixa de ser obrigatório para matar o boss do mapa.
- **Ordem do endgame que ele quer:** primeiro liberar o **anoint no amuleto** (que, segundo ele, sai das quests do Delirium); depois Ritual. O **boss final do Ritual é ruim de fazer com Spark**. No vazado, o pinnacle da mecânica passa a dar 3 pontos de Atlas (eram 6). Ele acha que a ascendência do Assassin vai trazer crítico; o vazamento já tem "até +40% de crítico" no Killstreak 600.
- **Nós das ascendências novas** (as notas vazadas não trazem; fontes: poe2db.tw/us/Knight, /Infiltrator, /Assassin, /Master-at-Arms e evergamer):
  - Knight (wiki da comunidade): Bannerlord (escolhe banner Maraketh/Karui/Vaal/Ezomyte/Kalguuran), Esteemed Mentor (Squire), Glorious Entrance (Liberator's Chariot), Oathsworn (shrine aleatório com Valour), Honourbound (Honourbound Blade + Valour), Righteous Bastion (Guard pelo block), nó de 15% more damage/less taken com raro perto ou cercado; menores: banner, companion, Glory, armour/evasion, block.
  - Infiltrator (vídeo da GGG de 2/12): Expert Planning (+1 uso de recarga, 30% de recuperação), Stolen Sight (keystone de Blind), Perfect Crime/Scapegoat (Shades), The Black Venom (Maligaro), The Lord's Labyrinth (Dart Trap), Cadigan's Forge (runic ward), Grand Heist (Izaro's Prototype: totens que detonam hazards).
  - Assassin: só o vazamento (Killstreak, Reaper's Touch, Lethal Venom, Prospero's Blade). Master-at-Arms: vazamento fraco ("pode ser falso"): 3º slot de arma e qualidade da arma com efeito extra.
- **Farm planejada: Ritual + Breach** (escalam com densidade) atrás de **Headhunter e Mageblood**; Omens e uniques novos do Ritual, catalisadores e Genesis Tree da Breach. Atlas da 1.0 com ~75 pontos.

## Pendências
- PoE 1: escolher a build nova e, se for Static Strike/Tendrils, montar a página a partir do pobb.in do guia; atualizar `NINJA` em `tools/updates_330.py` de tempos em tempos; refazer os filtros quando o NeverSink atualizar os tiers.
- PoE 2: **notas oficiais saíram (7/12)**. Atualizar a página `poe2/` com o plano final. Nerfs de Spark/CoC/gem level pedem revisar o plano A. Os nós das ascendências novas e os números dos sufixos novos de armas de caster ainda faltam.
- PoE 2 (8/12): o AP confirmou **Spark Comet CoEA Stormweaver** (ver "Veredito do AP"). Falta pegar o guia dele no Mobalytics (bloqueado na nuvem, pedir print ou PoB ao usuário) quando sair em 9 ou 10/12 e montar a página `poe2/`. Arc não é seguro (o buff foi ~0).
- PoE 2: **estudar charms depois do lançamento** (usuário acha "uma puta mudança"). Vazado: máximo 6 slots (era 3); cinto +1–2 (era +1–3); Liberation Rune (ex-Acrobatics) na arma dá +1 slot; o usuário diz que a campanha dá 2. Ver de onde vem o 6º, se 2 Golden Charms (rarity, caro) somam ou só renovam, e o preço no poe.ninja quando a liga abrir. Plano: farmar sem Golden Charm no começo.
- Path of Building ainda sem a árvore 3.30 (última 2.67.2): quando sair, gerar o site com a árvore nova.
