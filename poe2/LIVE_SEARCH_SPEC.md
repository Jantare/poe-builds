# App de Live Search — Spark Comet Stormweaver (PoE 2 1.0)

Documento para outra sessão do Claude montar um **aplicativo de live search** no PC do usuário.
Responder sempre em **português (Brasil)**, informal e direto.

---

## 1. O que o app faz

- Mantém várias **buscas ao vivo (live search)** abertas no trade do PoE 2, uma para cada peça da build.
- Quando aparece um item novo que bate com a busca, o app:
  - avisa na tela com som;
  - mostra o nome, os mods, o preço e o vendedor;
  - **copia a mensagem de compra (whisper) para a área de transferência**. O usuário cola no jogo.
- Painel com as buscas da lista (seção 5): liga/desliga cada uma, edita o preço máximo e o nível máximo.
- Configurações salvas num arquivo local: liga, nível do personagem, orçamento e buscas ligadas.

### O que o app NÃO pode fazer (regras da GGG e do usuário)

- **Não manda tecla nem whisper para o jogo sozinho.** Só copia o texto, e o usuário cola. Automatizar o jogo é contra os termos.
- **Respeitar os limites de requisição** da GGG: ler os cabeçalhos `X-Rate-Limit-*`, esperar o tempo de `Retry-After` quando vier 429, e no máximo ~20 buscas ao vivo abertas.
- Mandar um `User-Agent` identificando o app, por exemplo `poe2-live-search/1.0 (uso pessoal)`, **sem e-mail nem dados do usuário**.
- **POESESSID**: o live search exige estar logado. O usuário cola o POESESSID **direto no app**, que guarda **só no PC dele** (com opção de não guardar). **Nunca pedir, mostrar nem registrar o POESESSID no chat nem em log.** Mostrar o aviso: "dá acesso total à conta; se vazar, saia da conta no site para invalidar".

---

## 2. Como funciona o trade do PoE 2 (API)

Base: `https://www.pathofexile.com`

1. **Criar a busca**: `POST /api/trade2/search/poe2/{LIGA}` com o JSON da query (seção 3).
   A resposta traz `{"id": "<searchId>", "result": [...], "total": N}`.
2. **Ao vivo**: abrir um WebSocket em `wss://www.pathofexile.com/api/trade2/live/poe2/{LIGA}/{searchId}`.
   - Cabeçalhos: `Cookie: POESESSID=...`, `Origin: https://www.pathofexile.com` e o `User-Agent`.
   - Cada mensagem chega como `{"new": ["<itemId>", ...]}`. Pode vir também um `{"auth": true}` no começo.
3. **Detalhes dos itens**: `GET /api/trade2/fetch/{id1,id2,...}?query={searchId}` (até 10 ids por chamada).
   - Cada item traz `listing.price` (`amount`, `currency`), `listing.account.name` e `listing.whisper` (a mensagem pronta para copiar), além de `item` (nome, base, mods).
4. **Link para abrir no navegador**: `https://www.pathofexile.com/trade2/search/poe2/{LIGA}/{searchId}`.
   Também funciona com a query na URL: `.../trade2/search/poe2/{LIGA}?q={JSON url-encoded}`.

**Conferir tudo isso na prática antes de confiar.** A API não é documentada oficialmente e pode ter mudado na 1.0. Se algo falhar, testar no navegador (F12 → Network) para ver o formato real.

---

## 3. Formato da query

```json
{
  "query": {
    "status": { "option": "online" },
    "type": "Base opcional (ex.: Chiming Staff)",
    "name": "Nome do unique (opcional)",
    "stats": [
      { "type": "and", "filters": [ { "id": "pseudo.pseudo_total_energy_shield", "value": { "min": 150 } } ] }
    ],
    "filters": {
      "type_filters":  { "filters": { "category": { "option": "armour.chest" } } },
      "req_filters":   { "filters": { "lvl": { "max": 70 } } },
      "trade_filters": { "filters": { "price": { "max": 20 } } }
    }
  },
  "sort": { "price": "asc" }
}
```

- O preço sem `option` é em **Exalted equivalente** (padrão do PoE 2).
- **Soma ponderada** (para cajado e amuleto): grupo `{"type": "weight", "value": {"min": PESO_MIN}, "filters": [{"id": "...", "value": {"weight": 30}}]}`. Para ordenar use `"sort": {"statgroup.0": "desc"}`, com o índice do grupo. **No live search, a soma ponderada precisa de `min`**, senão chega tudo.
- Categorias: `weapon.staff`, `weapon.wand`, `armour.focus`, `armour.chest`, `armour.helmet`, `armour.gloves`, `armour.boots`, `accessory.ring`, `accessory.amulet`, `accessory.belt`.

### Ids dos mods (tirados do Exiled Exchange 2)

Fonte: `https://raw.githubusercontent.com/Kvan7/Exiled-Exchange-2/master/renderer/public/data/en/stats.ndjson` (o campo `trade.ids`). As bases dos uniques estão no `items.ndjson` da mesma pasta.

| Mod | id |
|---|---|
| +# nível de todas as magias | `explicit.stat_124131830` |
| +# nível de magias de raio | `explicit.stat_1545858329` |
| +# nível de magias de frio | `explicit.stat_2254480358` |
| #% increased Spell Damage | `explicit.stat_2974417149` |
| #% increased Lightning Damage | `explicit.stat_2231156303` |
| #% increased Cold Damage | `explicit.stat_3291658075` |
| #% increased Elemental Damage | `explicit.stat_3141070085` |
| #% increased Cast Speed | `explicit.stat_2891184298` |
| Gain #% of Damage as Extra Fire | `explicit.stat_3015669065` |
| #% increased Mana Regeneration Rate | `explicit.stat_789117908` |
| +# to Spirit | `explicit.stat_2704225257` |
| #% increased Freeze Buildup | `explicit.stat_473429811` |
| +# Charm Slot | `explicit.stat_2582079000` |
| #% faster start of ES Recharge | `explicit.stat_1782086450` |
| ES total (pseudo) | `pseudo.pseudo_total_energy_shield` |
| Vida total (pseudo) | `pseudo.pseudo_total_life` |
| Mana total (pseudo) | `pseudo.pseudo_total_mana` |
| Resistência elemental total (pseudo) | `pseudo.pseudo_total_elemental_resistance` |
| Movement speed (pseudo) | `pseudo.pseudo_increased_movement_speed` |

**Mod novo da véspera (10/12): o rúnico do cajado com "up to 99% more Spell Damage"** e o prefixo híbrido **"40% more damage + mana"**. Esses mods ainda **não estão** no Exiled Exchange 2. Na liga, achar o id: o app pode baixar `GET /api/trade2/data/stats` (lista oficial dos mods, com login) e procurar "more Spell Damage". Outra saída é o usuário montar a busca no site e o app ler o JSON da URL.

---

## 4. A build (resumo para entender as prioridades)

Sorceress **Stormweaver**, guia do **AnimePrincess (AP)** para a 1.0. Campanha com Ember Fusillade + Orb of Storms; nos mapas, **Spark**; depois **Cast on Elemental Ailment** disparando **Comet**, e mais tarde Chaos Inoculation (com ~4k de ES).

- **Cajado é a peça mais importante.** Com o buff da véspera, o mod rúnico de até 99% more spell damage dobra o dano. O AP prefere cajado a varinha + foco.
- Para o Comet: **Call of the Brotherhood** (raio vira frio, ou seja, congela), **gain as extra fire** (Desert Rune, dá para pôr 2, ou prefixo no cajado) e **160 de Spirit** (faltam ~60 no equipamento: peito com ~40 + Ventor's Gamble com 20).
- Defesa: Energy Shield + resistência elemental (75% em tudo). Botas com movement speed.
- Weapon set 2 só precisa de um **Chiming Staff** barato (por causa do Sigil of Power).

---

## 5. Lista de buscas (início de mapa)

Valores iniciais. O usuário ajusta no app. "Nível" = nível do personagem; "orçamento" em Exalted.

| # | Busca | Filtros |
|---|---|---|
| 1 | **Cajado Spark** | `weapon.staff`; soma ponderada: nível magias ×30, nível raio ×25, spell dmg ×1, lightning dmg ×1, cast speed ×1,6, extra fire ×1,5, mana regen ×0,3 (+ o mod rúnico de more spell damage com peso alto quando tiver o id) |
| 2 | **Cajado Comet** | `weapon.staff`; nível magias ×30, nível frio ×20, spell/cold/elemental ×1, cast speed ×1,6, **extra fire ×3**, mana regen ×0,3 |
| 3 | **Call of the Brotherhood** | unique, base Topaz Ring; ordenar por preço |
| 4 | **Ventor's Gamble com Spirit** | unique, base Gold Ring; Spirit ≥ 1 |
| 5 | **Desert Rune** | type "Desert Rune"; preço |
| 6 | **Peito ES + Spirit** | `armour.chest`; ES total ≥ 150, Spirit ≥ 20, resistência total ≥ 30 |
| 7 | **Botas** | `armour.boots`; movement speed ≥ 25, resistência total ≥ 30 |
| 8 | **Elmo ES** | `armour.helmet`; ES total ≥ 80, resistência total ≥ 40 |
| 9 | **Luvas ES** | `armour.gloves`; ES total ≥ 50, resistência total ≥ 40 |
| 10 | **Anel de resistência** | `accessory.ring`; resistência total ≥ 60, mana total ≥ 40 |
| 11 | **Amuleto de caster** | `accessory.amulet`; soma ponderada: nível magias ×30, cast speed ×2, spell dmg ×1, Spirit ×1,2, ES ×0,3, mana regen ×0,3, resistência ×0,4 |
| 12 | **Cinto com charm** | `accessory.belt`; charm slot ≥ 1, resistência total ≥ 40 |
| 13 | **Chiming Staff (set 2)** | type "Chiming Staff"; o mais barato |
| 14 | **Yoke of Suffering** (opcional) | unique, base Bloodstone Amulet |
| 15 | **Heart of the Well** (opcional) | unique, base Diamond (jewel com extra fire) |

Para cada busca, mostrar também o botão **"Abrir no site"**, que abre a mesma busca no navegador.

---

## 6. Tela sugerida

- Topo: liga, nível, orçamento, campo do POESESSID (com "Mostrar" e "Lembrar") e o status da conexão.
- Lista das buscas com chave liga/desliga, preço máximo editável e contador de itens novos.
- Feed dos itens novos (o mais novo em cima): nome colorido pela raridade, mods principais, **preço em destaque**, botão **"Copiar whisper"** (copia sozinho quando chega, se a opção estiver ligada) e botão "Abrir no site".
- Som curto quando chega item. Opção de silenciar.
- Tecnologia: o que for mais simples no Windows (por exemplo Python + navegador local, igual ao app "Meu Baú" do repositório `bau/`, ou Electron). **Rodar só no PC do usuário** (servidor em `127.0.0.1`).

---

## 7. Ao terminar

- Testar com uma busca barata e bem aberta (por exemplo, Chiming Staff) para ver os itens chegando.
- Mostrar ao usuário como abrir o app, onde fica a configuração e como desligar.
