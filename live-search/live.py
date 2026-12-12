#!/usr/bin/env python3
"""
Live Search do PoE 2 (Spark Comet Stormweaver) — avisa quando aparece item novo no trade.

- Abre um app no navegador (http://127.0.0.1:7374), acessível só do seu próprio computador.
- Mantém uma busca ao vivo (WebSocket do trade oficial) para cada peça da build.
- Item novo: som, aparece no feed e o whisper vai para a área de transferência. VOCÊ cola no jogo.
  O app nunca manda tecla nem mensagem para o jogo (seria contra os termos da GGG).
- O POESESSID fica só neste PC (live_config.json, se marcar "Lembrar") e só é enviado ao pathofexile.com.
  Nunca vai para o log.
- Respeita os limites da GGG (cabeçalhos X-Rate-Limit-*, Retry-After) e no máximo 20 buscas ao vivo.

Uso:  live.bat   ou   python live.py
Só usa a biblioteca padrão do Python 3.8+. Spec: poe2/LIVE_SEARCH_SPEC.md
"""
import base64, json, os, re, secrets, socket, ssl, struct, sys, threading, time, webbrowser
import urllib.request, urllib.parse, urllib.error
from datetime import datetime
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(HERE, 'live_config.json')
LOG = os.path.join(HERE, 'live.log')
PORT = int(os.environ.get('POE_LIVE_PORT', '7374'))
BASE = os.environ.get('POE_LIVE_BASE', 'https://www.pathofexile.com').rstrip('/')  # trocado só no autoteste
UA = 'poe2-live-search/1.0 (uso pessoal)'
MAX_LIVE = 20
TOKEN = secrets.token_urlsafe(24)
SESSION = {'id': ''}  # POESESSID em memória (nunca vai para log nem para a página)


def log(msg):
    try:
        with open(LOG, 'a', encoding='utf-8') as f:
            f.write(f"{datetime.now().isoformat(timespec='seconds')} {msg}\n")
    except OSError:
        pass


# ---------------------------------------------------------------- buscas da build (seção 5 do spec)
S = {  # ids dos mods (Exiled Exchange 2)
    'all_spell': 'explicit.stat_124131830', 'light_spell': 'explicit.stat_1545858329', 'cold_spell': 'explicit.stat_2254480358',
    'spell_dmg': 'explicit.stat_2974417149', 'light_dmg': 'explicit.stat_2231156303', 'cold_dmg': 'explicit.stat_3291658075',
    'ele_dmg': 'explicit.stat_3141070085', 'cast': 'explicit.stat_2891184298', 'extra_fire': 'explicit.stat_3015669065',
    'mana_regen': 'explicit.stat_789117908', 'spirit': 'explicit.stat_2704225257', 'charm': 'explicit.stat_2582079000',
    'es': 'pseudo.pseudo_total_energy_shield', 'life': 'pseudo.pseudo_total_life', 'mana': 'pseudo.pseudo_total_mana',
    'res': 'pseudo.pseudo_total_elemental_resistance', 'ms': 'pseudo.pseudo_increased_movement_speed',
}

# weights: soma ponderada (precisa de peso mínimo no live); mins: filtros "and"; level: usa filtro de nível
SEARCHES = [
    dict(key='staff_spark', name='Cajado Spark', cat='weapon.staff', min_weight=200, staff_more=True,
         weights={'all_spell': 30, 'light_spell': 25, 'spell_dmg': 1, 'light_dmg': 1, 'cast': 1.6, 'extra_fire': 1.5, 'mana_regen': 0.3}),
    dict(key='staff_comet', name='Cajado Comet', cat='weapon.staff', min_weight=200, staff_more=True,
         weights={'all_spell': 30, 'cold_spell': 20, 'spell_dmg': 1, 'cold_dmg': 1, 'ele_dmg': 1, 'cast': 1.6, 'extra_fire': 3, 'mana_regen': 0.3}),
    dict(key='cotb', name='Call of the Brotherhood', unique='Call of the Brotherhood', type='Topaz Ring'),
    dict(key='ventor', name="Ventor's Gamble com Spirit", unique="Ventor's Gamble", type='Gold Ring', mins={'spirit': 1}),
    dict(key='desert_rune', name='Desert Rune', type='Desert Rune', level=False),
    dict(key='chest', name='Peito ES + Spirit', cat='armour.chest', mins={'es': 150, 'spirit': 20, 'res': 30}),
    dict(key='boots', name='Botas', cat='armour.boots', mins={'ms': 25, 'res': 30}),
    dict(key='helmet', name='Elmo ES', cat='armour.helmet', mins={'es': 80, 'res': 40}),
    dict(key='gloves', name='Luvas ES', cat='armour.gloves', mins={'es': 50, 'res': 40}),
    dict(key='ring', name='Anel de resistência', cat='accessory.ring', mins={'res': 60, 'mana': 40}),
    dict(key='amulet', name='Amuleto de caster', cat='accessory.amulet', min_weight=100,
         weights={'all_spell': 30, 'cast': 2, 'spell_dmg': 1, 'spirit': 1.2, 'es': 0.3, 'mana_regen': 0.3, 'res': 0.4}),
    dict(key='belt', name='Cinto com charm', cat='accessory.belt', mins={'charm': 1, 'res': 40}),
    dict(key='chiming', name='Chiming Staff (set 2)', type='Chiming Staff'),
    dict(key='yoke', name='Yoke of Suffering (opcional)', unique='Yoke of Suffering', type='Bloodstone Amulet', optional=True),
    dict(key='heart', name='Heart of the Well (opcional)', unique='Heart of the Well', type='Diamond', level=False, optional=True),
    # itens caros: sem filtro de nível e sem o orçamento geral (só o preço máximo da própria linha)
    dict(key='mageblood', name='Mageblood', unique='Mageblood', type='Utility Belt', level=False, budget=False),
    dict(key='headhunter', name='Headhunter', unique='Headhunter', type='Heavy Belt', level=False, budget=False),
]
BY_KEY = {s['key']: s for s in SEARCHES}


def build_query(d, st, cfg):
    """d = definição da busca, st = ajustes do usuário (preço, nível, peso mínimo)."""
    q = {'status': {'option': 'online'}, 'stats': [], 'filters': {}}
    if d.get('unique'):
        q['name'] = d['unique']
    if d.get('type'):
        q['type'] = d['type']
    if d.get('cat'):
        q['filters']['type_filters'] = {'filters': {'category': {'option': d['cat']}}}
    if d.get('mins'):
        q['stats'].append({'type': 'and', 'filters': [{'id': S[k], 'value': {'min': v}} for k, v in d['mins'].items()]})
    sort = {'price': 'asc'}
    if d.get('weights'):
        fl = [{'id': S[k], 'value': {'weight': w}} for k, w in d['weights'].items()]
        if d.get('staff_more') and cfg.get('staff_more_id'):  # mod rúnico "up to 99% more Spell Damage"
            fl.append({'id': cfg['staff_more_id'], 'value': {'weight': float(cfg.get('staff_more_weight') or 2)}})
        mw = st.get('min_weight') if st.get('min_weight') not in (None, '') else d['min_weight']
        q['stats'].append({'type': 'weight', 'value': {'min': float(mw)}, 'filters': fl})
        sort = {f"statgroup.{len(q['stats']) - 1}": 'desc'}
    if not q['stats']:
        q['stats'] = [{'type': 'and', 'filters': []}]
    lvl = st.get('max_level') if st.get('max_level') not in (None, '') else cfg.get('level')
    if d.get('level', True) and lvl:
        q['filters']['req_filters'] = {'filters': {'lvl': {'max': int(lvl)}}}
    price = st.get('max_price') if st.get('max_price') not in (None, '') else (cfg.get('budget') if d.get('budget', True) else None)
    if price:
        q['filters']['trade_filters'] = {'filters': {'price': {'max': float(price)}}}
    return {'query': q, 'sort': sort}


# ---------------------------------------------------------------- configuração
DEFAULT_CFG = {'league': '', 'level': 70, 'budget': 20, 'auto_copy': True, 'mute': False,
               'staff_more_id': '', 'staff_more_weight': 2, 'searches': {}, 'custom': []}


def load_cfg():
    try:
        with open(CONFIG, encoding='utf-8') as f:
            c = json.load(f)
    except (OSError, ValueError):
        c = {}
    cfg = dict(DEFAULT_CFG, **c)
    if cfg.get('poesessid'):
        SESSION['id'] = cfg['poesessid']
    return cfg


def save_cfg(cfg):
    tmp = CONFIG + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
    os.replace(tmp, CONFIG)


# ---------------------------------------------------------------- limites da GGG
class Limiter:
    """Um por política (busca, fetch). Aprende as regras pelos cabeçalhos X-Rate-Limit-* e espera antes de passar."""
    def __init__(self, default_rules):
        self.rules = default_rules  # [(máximo, período em s)]
        self.hist = []
        self.block_until = 0.0
        self.lock = threading.Lock()

    def wait(self):
        with self.lock:
            while True:
                now = time.time()
                if now < self.block_until:
                    time.sleep(self.block_until - now); continue
                delay = 0.0
                for mx, per in self.rules:
                    recent = [t for t in self.hist if now - t < per]
                    if len(recent) >= max(1, mx - 1):  # folga de 1
                        delay = max(delay, per - (now - recent[0]) + 0.2)
                if delay <= 0:
                    self.hist.append(now)
                    self.hist = [t for t in self.hist if now - t < 3600]
                    return
                time.sleep(delay)

    def learn(self, headers, status):
        rules = []
        for name in (headers.get('X-Rate-Limit-Rules') or '').split(','):
            name = name.strip()
            if not name:
                continue
            lim = headers.get(f'X-Rate-Limit-{name}') or ''
            state = headers.get(f'X-Rate-Limit-{name}-State') or ''
            for part in lim.split(','):
                p = part.split(':')
                if len(p) >= 2 and p[0].isdigit() and p[1].isdigit():
                    rules.append((int(p[0]), int(p[1])))
            for part in state.split(','):
                p = part.split(':')
                if len(p) >= 3 and p[2].isdigit() and int(p[2]) > 0:  # castigo ativo
                    self.block_until = max(self.block_until, time.time() + int(p[2]))
        if rules:
            self.rules = rules
        if status == 429:
            ra = headers.get('Retry-After') or '60'
            self.block_until = max(self.block_until, time.time() + (int(ra) if ra.isdigit() else 60))


LIM_SEARCH = Limiter([(5, 10), (15, 60), (30, 300)])
LIM_FETCH = Limiter([(8, 10), (20, 60)])


class ApiError(Exception):
    pass


def api(method, path, body=None, limiter=None, tries=3):
    url = BASE + path
    for attempt in range(tries):
        if limiter:
            limiter.wait()
        h = {'User-Agent': UA, 'Accept': 'application/json'}
        if SESSION['id']:
            h['Cookie'] = 'POESESSID=' + SESSION['id']
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h['Content-Type'] = 'application/json'
        req = urllib.request.Request(url, data=data, headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                if limiter:
                    limiter.learn(r.headers, r.status)
                return json.loads(r.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if limiter:
                limiter.learn(e.headers, e.code)
            txt = ''
            try:
                txt = e.read().decode('utf-8', 'replace')[:300]
            except Exception:
                pass
            if e.code == 429 and attempt < tries - 1:
                continue
            msg = txt
            try:
                msg = json.loads(txt).get('error', {}).get('message') or txt
            except Exception:
                pass
            if e.code in (401, 403):
                raise ApiError(f'{e.code}: acesso negado ({msg or "faça login / confira o POESESSID"})')
            raise ApiError(f'{e.code}: {msg}')
        except (urllib.error.URLError, socket.timeout, OSError) as e:
            if attempt < tries - 1:
                time.sleep(3); continue
            raise ApiError(f'sem conexão com o site ({e})')


def league_path(cfg):
    return urllib.parse.quote(cfg['league'], safe='')


# ---------------------------------------------------------------- WebSocket mínimo (cliente)
class WS:
    def __init__(self, url, headers):
        u = urllib.parse.urlsplit(url)
        port = u.port or (443 if u.scheme == 'wss' else 80)
        raw = socket.create_connection((u.hostname, port), timeout=20)
        self.sock = ssl.create_default_context().wrap_socket(raw, server_hostname=u.hostname) if u.scheme == 'wss' else raw
        key = base64.b64encode(os.urandom(16)).decode()
        path = u.path + ('?' + u.query if u.query else '')
        lines = [f'GET {path} HTTP/1.1', f'Host: {u.hostname}', 'Upgrade: websocket', 'Connection: Upgrade',
                 f'Sec-WebSocket-Key: {key}', 'Sec-WebSocket-Version: 13'] + [f'{k}: {v}' for k, v in headers.items()]
        self.sock.sendall(('\r\n'.join(lines) + '\r\n\r\n').encode())
        resp = b''
        while b'\r\n\r\n' not in resp:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ApiError('o site fechou a conexão ao vivo')
            resp += chunk
        head, self.buf = resp.split(b'\r\n\r\n', 1)
        status = head.split(b'\r\n')[0].decode('latin-1')
        if ' 101 ' not in status + ' ':
            code = status.split(' ')[1] if len(status.split(' ')) > 1 else '?'
            try:  # a mensagem que a GGG manda junto ajuda a entender a recusa
                self.sock.settimeout(3)
                while len(self.buf) < 400:
                    chunk = self.sock.recv(4096)
                    if not chunk:
                        break
                    self.buf += chunk
            except OSError:
                pass
            detail = re.sub(r'\s+', ' ', self.buf[:400].decode('utf-8', 'replace')).strip()
            try:
                detail = json.loads(detail).get('error', {}).get('message') or detail
            except Exception:
                pass
            try:
                self.sock.close()
            except OSError:
                pass
            extra = f' — resposta do site: {detail[:200]}' if detail else ''
            if code in ('401', '403'):
                raise ApiError(f'live recusado ({code}): confira o POESESSID; se o "Activate Live Search" do site também falhar, '
                               f'o live da GGG está fora do ar e o app tenta de novo sozinho{extra}')
            raise ApiError(f'live recusado: {status}{extra}')
        self.sock.settimeout(None)
        self.closed = False

    def _read(self, n):
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError('conexão ao vivo caiu')
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def _send(self, opcode, payload=b''):
        mask = os.urandom(4)
        n = len(payload)
        hdr = bytes([0x80 | opcode])
        if n < 126:
            hdr += bytes([0x80 | n])
        elif n < 65536:
            hdr += bytes([0x80 | 126]) + struct.pack('>H', n)
        else:
            hdr += bytes([0x80 | 127]) + struct.pack('>Q', n)
        self.sock.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

    def recv(self):
        """Devolve a próxima mensagem de texto (str). Responde ping sozinho."""
        parts = []
        while True:
            b1, b2 = self._read(2)
            fin, op = b1 & 0x80, b1 & 0x0F
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack('>H', self._read(2))[0]
            elif n == 127:
                n = struct.unpack('>Q', self._read(8))[0]
            mask = self._read(4) if b2 & 0x80 else None
            data = self._read(n)
            if mask:
                data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
            if op == 0x9:
                self._send(0xA, data); continue
            if op == 0xA:
                continue
            if op == 0x8:
                raise ConnectionError('o site encerrou a conexão ao vivo')
            parts.append(data)
            if fin:
                return b''.join(parts).decode('utf-8', 'replace')

    def close(self):
        if self.closed:
            return
        self.closed = True
        try:
            self._send(0x8, b'\x03\xe8')
        except OSError:
            pass
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self.sock.close()
        except OSError:
            pass


# ---------------------------------------------------------------- motor
FEED = []          # itens novos, o mais novo no fim
FEED_LOCK = threading.Lock()
SEQ = [0]
FETCH_Q = []       # (key, searchId, [ids])
FETCH_CV = threading.Condition()


class Runner:
    """Uma busca ao vivo: cria a busca, abre o WebSocket e reconecta se cair."""
    def __init__(self, key, name, query=None, search_id=None):
        self.key, self.name, self.query = key, name, query
        self.search_id = search_id  # buscas de link já vêm com id
        self.fixed_id = bool(search_id)
        self.state, self.msg, self.new = 'conectando', '', 0
        self.stop_ev = threading.Event()
        self.ws = None
        self.thread = threading.Thread(target=self.run, daemon=True)

    def start(self):
        self.thread.start()

    def stop(self):
        self.stop_ev.set()
        ws = self.ws
        if ws:
            ws.close()

    def run(self):
        backoff = 5
        while not self.stop_ev.is_set():
            try:
                cfg = APP['cfg']
                if not cfg.get('league'):
                    raise ApiError('escolha a liga lá em cima')
                if not SESSION['id']:
                    raise ApiError('cole o POESESSID (o live search exige login)')
                if not self.fixed_id:
                    self.state, self.msg = 'conectando', 'criando a busca…'
                    r = api('POST', f'/api/trade2/search/poe2/{league_path(cfg)}', self.query, LIM_SEARCH)
                    self.search_id = r.get('id')
                    self.msg = f"{r.get('total', 0)} à venda agora"
                    if not self.search_id:
                        raise ApiError('o site não devolveu o id da busca')
                if self.stop_ev.is_set():
                    break
                wsbase = BASE.replace('https://', 'wss://').replace('http://', 'ws://')
                self.ws = WS(f'{wsbase}/api/trade2/live/poe2/{league_path(cfg)}/{self.search_id}',
                             {'Origin': 'https://www.pathofexile.com', 'User-Agent': UA, 'Cookie': 'POESESSID=' + SESSION['id']})
                self.state = 'ao vivo'
                backoff = 5
                while not self.stop_ev.is_set():
                    m = json.loads(self.ws.recv())
                    if m.get('auth') is False:
                        raise ApiError('o site recusou o login: confira o POESESSID')
                    ids = m.get('new') or []
                    if ids:
                        with FETCH_CV:
                            FETCH_Q.append((self.key, self.search_id, ids))
                            FETCH_CV.notify()
            except ApiError as e:
                if self.stop_ev.is_set():
                    break
                self.state, self.msg = 'erro', str(e)
                log(f'[{self.key}] {e}')
                wait = 60 if ('POESESSID' in str(e) or 'liga' in str(e)) else backoff
                self.stop_ev.wait(wait); backoff = min(backoff * 2, 300)
            except Exception as e:  # queda de rede etc.: reconecta
                if self.stop_ev.is_set():
                    break
                self.state, self.msg = 'reconectando', str(e)[:120]
                log(f'[{self.key}] caiu: {e!r}')
                self.stop_ev.wait(backoff); backoff = min(backoff * 2, 300)
            finally:
                if self.ws:
                    self.ws.close(); self.ws = None
        self.state, self.msg = 'desligada', ''


def item_view(key, search_id, r):
    it, ls = r.get('item') or {}, r.get('listing') or {}
    price = ls.get('price') or {}
    acc = ls.get('account') or {}
    name = ' '.join(x for x in [it.get('name'), it.get('typeLine')] if x).strip() or it.get('baseType', '?')
    mods = []
    for fld, tag in (('enchantMods', 'ench'), ('runeMods', 'runa'), ('implicitMods', 'impl'), ('explicitMods', ''),
                     ('fracturedMods', 'frac'), ('desecratedMods', 'desec')):
        for m in it.get(fld) or []:
            mods.append({'t': re.sub(r'\[([^|\]]*\|)?([^\]]*)\]', r'\2', m), 'k': tag})
    whisper = ls.get('whisper') or ''
    if '{0}' in whisper and price:
        whisper = whisper.replace('{0}', f"{price.get('amount')} {price.get('currency')}")
    if not whisper:
        st = ls.get('stash') or {}
        whisper = (f"@{acc.get('lastCharacterName', acc.get('name', ''))} Hi, I would like to buy your {name} listed for "
                   f"{price.get('amount')} {price.get('currency')} in {APP['cfg'].get('league')} "
                   f"(stash tab \"{st.get('name', '')}\"; position: left {st.get('x', 0) + 1}, top {st.get('y', 0) + 1})")
    return {'id': r.get('id'), 'search': key, 'search_id': search_id, 'name': name, 'rarity': it.get('frameType', 0),
            'ilvl': it.get('ilvl'), 'corrupted': bool(it.get('corrupted')), 'mods': mods,
            'amount': price.get('amount'), 'currency': price.get('currency', ''), 'seller': acc.get('name', ''),
            'char': acc.get('lastCharacterName', ''), 'whisper': whisper, 'time': time.strftime('%H:%M:%S')}


def fetch_worker():
    while True:
        with FETCH_CV:
            while not FETCH_Q:
                FETCH_CV.wait()
            key, sid, ids = FETCH_Q.pop(0)
        for i in range(0, len(ids), 10):
            chunk = ids[i:i + 10]
            try:
                r = api('GET', f"/api/trade2/fetch/{','.join(chunk)}?query={sid}", None, LIM_FETCH)
            except ApiError as e:
                log(f'[{key}] fetch: {e}')
                continue
            for res in r.get('result') or []:
                if not res:
                    continue
                v = item_view(key, sid, res)
                with FEED_LOCK:
                    SEQ[0] += 1
                    v['seq'] = SEQ[0]
                    FEED.append(v)
                    del FEED[:-300]
                run = APP['runners'].get(key)
                if run:
                    run.new += 1
                if APP['cfg'].get('auto_copy') and v['whisper']:
                    copy_clipboard(v['whisper'])


def copy_clipboard(text):
    """Copia para a área de transferência do Windows (só texto; o usuário cola no jogo)."""
    if sys.platform != 'win32':
        return False
    import ctypes
    from ctypes import wintypes
    k32, u32 = ctypes.windll.kernel32, ctypes.windll.user32
    k32.GlobalAlloc.restype = wintypes.HGLOBAL; k32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    k32.GlobalLock.restype = wintypes.LPVOID; k32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    k32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    u32.SetClipboardData.restype = wintypes.HANDLE; u32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    u32.OpenClipboard.argtypes = [wintypes.HWND]
    data = (text + '\0').encode('utf-16-le')
    for _ in range(10):
        if u32.OpenClipboard(None):
            break
        time.sleep(0.05)
    else:
        return False
    try:
        u32.EmptyClipboard()
        h = k32.GlobalAlloc(0x0002, len(data))
        p = k32.GlobalLock(h)
        ctypes.memmove(p, data, len(data))
        k32.GlobalUnlock(h)
        u32.SetClipboardData(13, h)  # CF_UNICODETEXT
        return True
    finally:
        u32.CloseClipboard()


APP = {'cfg': None, 'runners': {}, 'lock': threading.RLock()}


def search_list(cfg):
    """Todas as buscas (da build + de link), com os ajustes do usuário."""
    out = []
    for d in SEARCHES:
        st = cfg['searches'].get(d['key'], {})
        out.append({'key': d['key'], 'name': d['name'], 'enabled': st.get('enabled', False), 'optional': d.get('optional', False),
                    'max_price': st.get('max_price', ''), 'max_level': st.get('max_level', ''),
                    'min_weight': st.get('min_weight', '') if d.get('weights') else None,
                    'default_weight': d.get('min_weight'), 'uses_level': d.get('level', True), 'uses_budget': d.get('budget', True),
                    'query': build_query(d, st, cfg)})
    for c in cfg.get('custom', []):
        out.append({'key': c['key'], 'name': c['name'], 'enabled': c.get('enabled', False), 'custom': True,
                    'search_id': c['search_id'], 'query': None})
    return out


def sync_runners():
    """Liga/desliga/reinicia as buscas para bater com a configuração."""
    with APP['lock']:
        cfg = APP['cfg']
        want = {s['key']: s for s in search_list(cfg) if s['enabled']}
        for key in list(APP['runners']):
            r = APP['runners'][key]
            s = want.get(key)
            if not s or (s['query'] and s['query'] != r.query) or (s.get('search_id') and s['search_id'] != r.search_id):
                r.stop(); del APP['runners'][key]
        for key, s in want.items():
            if key not in APP['runners'] and len(APP['runners']) < MAX_LIVE:
                r = Runner(key, s['name'], s['query'], s.get('search_id'))
                APP['runners'][key] = r
                r.start()


def restart_all():
    with APP['lock']:
        for r in APP['runners'].values():
            r.stop()
        APP['runners'].clear()
    sync_runners()


def site_url(cfg, s):
    lg = league_path(cfg) if cfg.get('league') else 'Standard'
    r = APP['runners'].get(s['key'])
    sid = s.get('search_id') or (r.search_id if r and r.search_id else None)
    if sid:
        return f'https://www.pathofexile.com/trade2/search/poe2/{lg}/{sid}'
    return f"https://www.pathofexile.com/trade2/search/poe2/{lg}?q={urllib.parse.quote(json.dumps(s['query'], separators=(',', ':')))}"


def state(since):
    cfg = APP['cfg']
    rows = []
    for s in search_list(cfg):
        r = APP['runners'].get(s['key'])
        s = dict(s, state=(r.state if r else 'desligada'), msg=(r.msg if r else ''), new=(r.new if r else 0), url=site_url(cfg, s))
        s.pop('query', None)
        rows.append(s)
    with FEED_LOCK:
        feed = [f for f in FEED if f['seq'] > since]
    pub = {k: cfg.get(k) for k in ('league', 'level', 'budget', 'auto_copy', 'mute', 'staff_more_id', 'staff_more_weight')}
    pub.update(has_session=bool(SESSION['id']), session_saved=bool(cfg.get('poesessid')), max_live=MAX_LIVE,
               live=sum(1 for r in APP['runners'].values() if r.state == 'ao vivo'))
    return {'config': pub, 'searches': rows, 'feed': feed, 'seq': SEQ[0]}


def parse_trade_link(link):
    m = re.search(r'/trade2/search/poe2/([^/?#]+)/([A-Za-z0-9]+)', link or '')
    if not m:
        raise ApiError('link inválido: use um link de busca do trade2, tipo .../trade2/search/poe2/LIGA/abc123')
    return urllib.parse.unquote(m.group(1)), m.group(2)


# ---------------------------------------------------------------- servidor local
class Handler(BaseHTTPRequestHandler):
    server_version = 'LiveSearch'

    def log_message(self, *a):  # sem log de requisições (nada de cookie em lugar nenhum)
        pass

    def _send(self, code, body, ctype='application/json; charset=utf-8'):
        data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _ok(self, api_call):
        host = (self.headers.get('Host') or '').split(':')[0]
        if host not in ('127.0.0.1', 'localhost'):
            return False
        return (not api_call) or secrets.compare_digest(self.headers.get('X-Live-Token', ''), TOKEN)

    def do_GET(self):
        u = urllib.parse.urlsplit(self.path)
        if u.path == '/':
            if not self._ok(False):
                return self._send(403, {'error': 'proibido'})
            with open(os.path.join(HERE, 'app.html'), encoding='utf-8') as f:
                html = f.read().replace('<!--LIVE_TOKEN-->', f'<script>window.LIVE_TOKEN={json.dumps(TOKEN)}</script>')
            return self._send(200, html.encode(), 'text/html; charset=utf-8')
        if not self._ok(True):
            return self._send(403, {'error': 'proibido'})
        qs = urllib.parse.parse_qs(u.query)
        if u.path == '/api/state':
            return self._send(200, state(int((qs.get('since') or ['0'])[0] or 0)))
        if u.path == '/api/leagues':
            try:
                r = api('GET', '/api/trade2/data/leagues')
                return self._send(200, [l['id'] for l in r.get('result', []) if l.get('realm', 'poe2') == 'poe2'])
            except ApiError as e:
                return self._send(502, {'error': str(e)})
        if u.path == '/api/stats':  # procura o id de um mod novo na lista oficial
            term = (qs.get('q') or [''])[0].lower().strip()
            try:
                r = api('GET', '/api/trade2/data/stats')
            except ApiError as e:
                return self._send(502, {'error': str(e)})
            hits = []
            for grp in r.get('result', []):
                for e in grp.get('entries', []):
                    if term and term in e.get('text', '').lower():
                        hits.append({'id': e['id'], 'text': e['text'], 'type': grp.get('label', '')})
            return self._send(200, hits[:40])
        return self._send(404, {'error': 'não encontrado'})

    def do_POST(self):
        if not self._ok(True):
            return self._send(403, {'error': 'proibido'})
        n = int(self.headers.get('Content-Length') or 0)
        try:
            body = json.loads(self.rfile.read(n) or b'{}')
        except ValueError:
            return self._send(400, {'error': 'json inválido'})
        u = urllib.parse.urlsplit(self.path).path
        cfg = APP['cfg']
        try:
            if u == '/api/config':
                changed = False
                for k in ('league', 'level', 'budget', 'staff_more_id', 'staff_more_weight'):
                    if k in body and body[k] != cfg.get(k):
                        cfg[k] = body[k]; changed = True
                for k in ('auto_copy', 'mute'):
                    if k in body:
                        cfg[k] = bool(body[k])
                if 'poesessid' in body:
                    sid = re.sub(r'[^A-Za-z0-9]', '', str(body['poesessid'] or ''))
                    if sid and sid != SESSION['id']:
                        SESSION['id'] = sid; changed = True
                    if body.get('remember') and SESSION['id']:
                        cfg['poesessid'] = SESSION['id']
                    elif not body.get('remember'):
                        cfg.pop('poesessid', None)
                if body.get('forget_session'):
                    SESSION['id'] = ''; cfg.pop('poesessid', None); changed = True
                save_cfg(cfg)
                if changed:
                    restart_all()
                return self._send(200, {'ok': True})
            if u == '/api/search':  # liga/desliga ou edita uma busca
                key = body.get('key')
                cust = next((c for c in cfg['custom'] if c['key'] == key), None)
                if key not in BY_KEY and not cust:
                    return self._send(404, {'error': 'busca não existe'})
                st = cust if cust else cfg['searches'].setdefault(key, {})
                if body.get('enabled') and not st.get('enabled'):
                    on = sum(1 for s in search_list(cfg) if s['enabled'])
                    if on >= MAX_LIVE:
                        return self._send(400, {'error': f'no máximo {MAX_LIVE} buscas ao vivo (limite da GGG)'})
                for k in ('enabled', 'max_price', 'max_level', 'min_weight'):
                    if k in body:
                        st[k] = body[k]
                save_cfg(cfg)
                sync_runners()
                return self._send(200, {'ok': True})
            if u == '/api/custom':  # busca a partir de um link do site
                league, sid = parse_trade_link(body.get('link'))
                key = 'link_' + sid
                if not any(c['key'] == key for c in cfg['custom']):
                    cfg['custom'].append({'key': key, 'name': (body.get('name') or '').strip() or f'Link {sid}',
                                          'search_id': sid, 'enabled': False})
                save_cfg(cfg)
                warn = '' if not cfg.get('league') or league == cfg['league'] else f'atenção: o link é da liga {league}'
                return self._send(200, {'ok': True, 'warn': warn})
            if u == '/api/custom/remove':
                cfg['custom'] = [c for c in cfg['custom'] if c['key'] != body.get('key')]
                save_cfg(cfg); sync_runners()
                return self._send(200, {'ok': True})
            if u == '/api/copy':
                return self._send(200, {'ok': copy_clipboard(body.get('text', ''))})
            if u == '/api/clear':
                with FEED_LOCK:
                    FEED.clear()
                for r in APP['runners'].values():
                    r.new = 0
                return self._send(200, {'ok': True})
            if u == '/api/quit':
                self._send(200, {'ok': True})
                threading.Thread(target=self.server.shutdown, daemon=True).start()
                return
        except ApiError as e:
            return self._send(400, {'error': str(e)})
        return self._send(404, {'error': 'não encontrado'})


def already_running():
    try:
        with socket.create_connection(('127.0.0.1', PORT), timeout=0.5):
            return True
    except OSError:
        return False


def main():
    url = f'http://127.0.0.1:{PORT}/'
    if already_running():
        webbrowser.open(url)
        return
    APP['cfg'] = load_cfg()
    srv = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    threading.Thread(target=fetch_worker, daemon=True).start()
    sync_runners()
    log('app iniciado em ' + url)
    print(f'Live Search aberto em {url}')
    print('Para desligar: botão "Fechar o app" na página, ou feche esta janela.')
    if not os.environ.get('POE_LIVE_NOBROWSER'):
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    for r in list(APP['runners'].values()):
        r.stop()


if __name__ == '__main__':
    main()
