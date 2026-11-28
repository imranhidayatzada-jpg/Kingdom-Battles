import asyncio, json, random, string, time, os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
import game as G

BASE = os.path.dirname(os.path.abspath(__file__))
app = FastAPI()
app.mount('/static', StaticFiles(directory=os.path.join(BASE, 'static')), name='static')
rooms = {}
EMPTY = lambda: {'summon': [], 'move': {}, 'targets': {}, 'abil': [], 'magic': None, 'disband': []}


def norm(o):
    out = EMPTY()
    out['summon'] = [m for m in o.get('summon', []) if isinstance(m, dict)][:10]
    out['move'] = {int(k): v for k, v in o.get('move', {}).items()}
    out['targets'] = {int(k): v for k, v in o.get('targets', {}).items() if isinstance(v, dict)}
    out['abil'] = [a for a in o.get('abil', []) if isinstance(a, dict)][:20]
    out['disband'] = [i for i in o.get('disband', []) if isinstance(i, int)][:30]
    out['magic'] = o['magic'] if isinstance(o.get('magic'), dict) else None
    return out


class Room:
    def __init__(s, code, w, h):
        s.code = code; s.g = G.Game(w, h)
        s.ws = [None, None]; s.tok = [None, None]
        s.phase = 'wait'; s.deadline = time.time(); s.sub = [False, False]
        s.orders = [EMPTY(), EMPTY()]; s.ev = asyncio.Event(); s.task = None

    async def push(s):
        for p in (0, 1):
            if s.ws[p]:
                v = s.g.view(p)
                v.update({'t': 'state', 'phase': s.phase, 'left': max(0, s.deadline - time.time()), 'sub': s.sub, 'code': s.code, 'joined': [bool(x) for x in s.tok]})
                sock = s.ws[p]
                try: await sock.send_json(v)
                except Exception:
                    if s.ws[p] is sock: s.ws[p] = None
                    try: await sock.close()
                    except Exception: pass

    async def phase_wait(s, name, secs, interruptible):
        s.phase = name; s.deadline = time.time() + secs; s.sub = [False, False]; s.ev = asyncio.Event()
        await s.push()
        if interruptible:
            try: await asyncio.wait_for(s.ev.wait(), secs)
            except asyncio.TimeoutError: pass
        else: await asyncio.sleep(secs)

    async def resolve(s):
        try: s.g.resolve(s.orders)
        except Exception:
            import traceback; traceback.print_exc()
            s.g.log = ['Server error while resolving this round.']; s.g.round += 1
        s.orders = [EMPTY(), EMPTY()]

    async def run(s):
        await s.phase_wait('deploy', 30, True); await s.resolve()
        while s.g.over is None:
            await s.phase_wait('plan', 60, True); await s.resolve()
            if s.g.over is not None: break
            await s.phase_wait('inter', 5, False)
        s.phase = 'over'; await s.push()


@app.get('/')
def index(): return FileResponse(os.path.join(BASE, 'static', 'index.html'))


@app.get('/api/data')
def data():
    return JSONResponse({'creatures': {n: {'r': v[0], 'st': v[1], 'desc': G.DESC[n], 'act': G.ACTIVE.get(n, [])} for n, v in G.CR.items()},
                         'rar': G.RAR, 'magic': {n: {'r': v[0], 'k': v[1], 'd': v[2]} for n, v in G.MAGIC.items()}, 'abil': G.ABIL_NAME})


@app.websocket('/ws')
async def ws(sock: WebSocket):
    await sock.accept(); room = None; me = None
    try:
        while True:
            m = json.loads(await sock.receive_text()); t = m.get('t')
            if t == 'create':
                w = max(30, min(80, int(m.get('w') or 30))); h = max(30, min(80, int(m.get('h') or 30)))
                code = ''.join(random.choices(string.ascii_uppercase, k=4))
                room = rooms[code] = Room(code, w, h); me = 0
                room.tok[0] = ''.join(random.choices(string.ascii_letters + string.digits, k=16)); room.ws[0] = sock
                await sock.send_json({'t': 'joined', 'code': code, 'token': room.tok[0], 'me': 0}); await room.push()
            elif t == 'join':
                r = rooms.get(str(m.get('code', '')).upper())
                if not r: await sock.send_json({'t': 'error', 'msg': 'Room not found'}); continue
                if m.get('token') and m['token'] in r.tok:  # rejoin
                    me = r.tok.index(m['token'])
                elif r.tok[1] is None:
                    me = 1; r.tok[1] = ''.join(random.choices(string.ascii_letters + string.digits, k=16))
                else: await sock.send_json({'t': 'error', 'msg': 'Room is full'}); continue
                room = r; room.ws[me] = sock
                await sock.send_json({'t': 'joined', 'code': room.code, 'token': room.tok[me], 'me': me})
                await room.push()
            elif room and me is not None:
                if room.ws[me] is None: room.ws[me] = sock
                if t == 'start' and me == 0 and room.tok[1] and not room.task:
                    room.task = asyncio.create_task(room.run())
                if t == 'orders' and room.phase in ('deploy', 'plan') and not room.sub[me]:
                    try: room.orders[me] = norm(m['orders'])
                    except Exception: continue
                    if m.get('submit'):
                        room.sub[me] = True
                        if all(room.sub): room.ev.set()
                    await room.push()
                elif t == 'discard' and room.phase != 'wait':
                    room.g.discard(me, m.get('k'), m.get('id')); await room.push()
                elif t == 'draw':
                    room.g.choose(me, m); await room.push()
    except (WebSocketDisconnect, Exception):
        if room and me is not None and room.ws[me] is sock: room.ws[me] = None


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=int(os.environ.get('PORT', 8000)))
