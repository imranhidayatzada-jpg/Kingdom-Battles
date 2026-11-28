import random
from collections import deque

BI = ['grass', 'forest', 'fire', 'ice']
RAR = ['Common', 'Uncommon', 'Rare', 'Epic', 'Legendary']
T = lambda *a: dict(zip(BI, a))
# name: (rarity, {biome: (HP, ATK, RANGE, MOVE)})
CR = {
 'Swordsman': (0, T((100,20,1,4),(100,20,1,3),(100,20,1,3),(100,20,1,2))),
 'Elven Archer': (0, T((75,18,4,3),(75,18,5,4),(75,15,4,3),(75,18,4,3))),
 'Fairy': (0, T((65,10,2,4),(65,10,2,4),(55,10,2,3),(65,10,2,3))),
 'Goblin Scout': (0, T((70,15,1,5),(70,15,1,6),(70,15,1,4),(70,15,1,3))),
 'Dwarf Guardian': (0, T((130,17,1,2),(130,17,1,3),(130,17,1,3),(130,17,1,3))),
 'Royal Cavalry': (1, T((110,25,1,5),(110,25,1,3),(110,25,1,4),(110,21,1,3))),
 'Ice Spirit': (1, T((100,20,3,4),(100,20,3,3),(70,12,3,3),(120,28,3,5))),
 'Skeleton Knight': (1, T((100,20,1,3),(100,20,1,3),(100,20,1,3),(100,20,1,4))),
 'Flame Hound': (1, T((85,22,1,4),(85,22,1,5),(100,28,1,5),(65,17,1,2))),
 'Forest Wolf': (1, T((90,20,1,4),(100,25,1,5),(75,17,1,3),(90,20,1,3))),
 'Phoenix': (2, T((110,25,2,4),(110,25,2,4),(130,32,2,5),(90,20,2,3))),
 'Centaur Ranger': (2, T((100,23,3,5),(100,23,2,3),(100,26,3,4),(100,23,3,3))),
 'Shadow Assassin': (2, T((85,30,1,5),(100,35,1,5),(85,30,1,4),(85,30,1,3))),
 'Crystal Golem': (2, T((180,25,1,2),(180,25,1,2),(180,25,1,3),(210,25,1,3))),
 'Fire Mage': (2, T((75,30,4,3),(75,30,4,3),(90,36,4,4),(60,24,4,2))),
 'Valkyrie': (3, T((130,30,2,5),(130,30,2,4),(130,35,2,4),(130,30,2,3))),
 'Moonfang': (3, T((140,32,1,4),(150,32,1,4),(140,27,1,3),(160,38,1,5))),
 'Arcane Sage': (3, T((85,15,4,3),(100,15,4,4),(85,15,4,3),(85,15,4,3))),
 'Ancient Dragon': (4, T((250,45,3,5),(250,45,3,4),(280,55,3,5),(250,38,3,2))),
 'Spirit Sovereign': (4, T((160,25,4,4),(180,25,4,4),(160,25,4,4),(160,30,4,4))),
}
DESC = {
 'Swordsman': 'No ability. Dependable frontliner.',
 'Elven Archer': 'No ability. Range 5 in Forest.',
 'Fairy': 'Fairy Dust (cd 3): heal allies within 4 by 25 (35 in Forest).',
 'Goblin Scout': 'No ability. Very fast; 6 move in Forest.',
 'Dwarf Guardian': 'Guardian Aura (passive): allies within 3 take 15 less from each hit.',
 'Royal Cavalry': 'Charge (cd 2): if it moved 3+ tiles, attack deals +40 (+60 in Grass).',
 'Ice Spirit': 'Frozen Footsteps: Grass it walks on becomes Ice. Frost Blast (cd 3): 20 dmg (30 Ice, 10 Fire) to enemies within 3, -2 move next round.',
 'Skeleton Knight': 'Undying: returns after 1 round with 40 HP (60 in Ice). Once. Not in Fire.',
 'Flame Hound': 'Burning Trail: Grass it walks on becomes Fire. Flame Bite (cd 2): next attack +20 (+30 in Fire) and target tile becomes Fire.',
 'Forest Wolf': 'Pack Hunter: +10 ATK per Forest Wolf/Flame Hound ally within 3 (max +30).',
 'Phoenix': 'Rebirth: revives after 1 round with 60 HP (90 in Fire). Once. Not in Ice.',
 'Centaur Ranger': 'Run and Shoot (cd 2): after attacking, move up to 3 more tiles (4 in Grass).',
 'Shadow Assassin': 'Shadow Step (cd 3): teleport within 8; next attack +20. Invisible after teleport in Forest.',
 'Crystal Golem': 'Magic Absorption: heals half of magical damage taken (max 40/round, 60 in Ice).',
 'Fire Mage': 'Fireball (cd 2): 3x3 area within 6. Damage 21 Grass/Forest, 36 Fire, 12 Ice.',
 'Valkyrie': 'Divine Rescue (cd 3): teleport an ally within 10 (12 Grass) next to her; it cannot attack this round.',
 'Moonfang': 'Lunar Transformation: at night +20 ATK, +2 move.',
 'Arcane Sage': 'Arcane Aura (passive): allies in 5 tiles (7 Forest, 3 Fire): heals +15, damage abilities +10.',
 'Ancient Dragon': 'Inferno (cd 3): 5-tile line, 45 dmg (60 Fire) to enemies, line becomes Fire.',
 'Spirit Sovereign': 'Elemental Conversion (cd 4): 5x5 area within 8 (10 Ice) becomes a chosen biome. Time Control (cd 10): flip Day/Night, cycle pauses 2 rounds.',
}
# name: [(key, cooldown, param kind)]
ACTIVE = {
 'Fairy': [('dust', 3, 'self')], 'Royal Cavalry': [('charge', 2, 'self')],
 'Ice Spirit': [('blast', 3, 'self')], 'Flame Hound': [('bite', 2, 'self')],
 'Centaur Ranger': [('runshoot', 2, 'tile')], 'Shadow Assassin': [('step', 3, 'tile')],
 'Fire Mage': [('fireball', 2, 'tile')], 'Valkyrie': [('rescue', 3, 'ally')],
 'Ancient Dragon': [('inferno', 3, 'dir')],
 'Spirit Sovereign': [('convert', 4, 'tilebiome'), ('time', 10, 'self')],
}
ABIL_NAME = {'dust':'Fairy Dust','charge':'Charge','blast':'Frost Blast','bite':'Flame Bite','runshoot':'Run and Shoot','step':'Shadow Step','fireball':'Fireball','rescue':'Divine Rescue','inferno':'Inferno','convert':'Elemental Conversion','time':'Time Control'}
# name: (rarity, target kind, text)
MAGIC = {
 'Weakening Curse': (0,'enemy','Enemy creature: -10 attack for 3 turns.'),
 "Nature's Blessing": (0,'area','3x3: allies recover 30 HP.'),
 'Frozen Armor': (0,'ally','Ally takes 20 less per hit for 3 turns. +1 move on Ice.'),
 'Frost Prison': (0,'enemy','Enemy cannot move or attack for 2 turns. The hit that breaks it deals double.'),
 'Divine Barrier': (1,'ally','Ally shield absorbs next 50 damage (3 turns).'),
 'Forest Awakening': (1,'area','3x3 becomes Forest.'),
 'Volcanic Eruption': (1,'area','3x3 becomes Fire.'),
 'Eternal Winter': (1,'area','3x3 becomes Ice.'),
 'Chain Lightning': (2,'enemy','25 dmg, jumps within 3 tiles: 20, 15, 10, 5. Never hits castles.'),
 'Portal': (2,'portal','Ally: teleport to a free tile within 2 of another ally.'),
 'Time Distortion': (2,'none','Switch Day/Night now.'),
 'Meteor Strike': (3,'area','3x3: 35 dmg to all creatures (20 to castle). Center becomes Fire.'),
 'Arcane Overload': (3,'ally','Ally: next ability use is twice as powerful.'),
 'Invisibility': (3,'ally','Ally is hidden from the opponent for 3 turns (ends when it attacks).'),
 'Reincarnation': (4,'ally','Ally becomes a random creature of the next rarity, full HP.'),
}
MPROB = [45, 30, 16, 7, 2]
SPROB = [40, 30, 18, 8, 4]
cheb = lambda a, b, c, d: max(abs(a-c), abs(b-d))
manh = lambda a, b, c, d: abs(a-c) + abs(b-d)


class Game:
    def __init__(s, w=30, h=30):
        s.w, s.h = w, h
        s.round = 0; s.cycle = 1; s.pause = 0; s.nid = 1; s.cid = 1
        s.units = {}; s.pending = []; s.log = []; s.over = None
        s.castle = [{'x': 2, 'y': h//2, 'hp': 500}, {'x': w-3, 'y': h//2, 'hp': 500}]
        s.gen_map()
        s.hand = [[], []]; s.mhand = [[], []]; s.draw = [None, None]
        for p in (0, 1):
            s.hand[p] = [s.new_card() for _ in range(5)]
            s.mhand[p] = [s.new_magic() for _ in range(3)]

    # ---------- setup ----------
    def gen_map(s):
        w, h = s.w, s.h
        seeds = [(random.uniform(0, w), random.uniform(0, h), random.choices(BI, [4, 3, 2, 2])[0]) for _ in range(max(6, w*h//18))]
        s.grid = [['grass'] * w for _ in range(h)]
        for y in range(h):
            for x in range((w+1)//2):
                s.grid[y][x] = s.grid[y][w-1-x] = min(seeds, key=lambda q: (q[0]-x)**2 + (q[1]-y)**2)[2]
        s.rocks = set(); tries = 0
        while len(s.rocks) < int(w*h*0.06) and tries < 1000:
            tries += 1
            x, y = random.randrange(w//2), random.randrange(h)
            if any(cheb(x, y, c['x'], c['y']) <= 2 for c in s.castle):
                continue
            s.rocks.add((x, y)); s.rocks.add((w-1-x, y))

    def new_card(s):
        s.cid += 1
        r = random.choices(range(5), SPROB)[0]
        return {'id': s.cid, 'n': random.choice([n for n, v in CR.items() if v[0] == r])}

    def new_magic(s):
        s.cid += 1
        r = random.choices(range(5), MPROB)[0]
        return {'id': s.cid, 'n': random.choice([n for n, v in MAGIC.items() if v[0] == r])}

    # ---------- helpers ----------
    def night(s): return ((s.cycle-1)//5) % 2 == 1
    def flip(s): s.cycle = ((s.cycle-1)//5 + 1)*5 + 1
    def biome(s, u): return s.grid[u['y']][u['x']]
    def inb(s, x, y): return isinstance(x, int) and isinstance(y, int) and 0 <= x < s.w and 0 <= y < s.h
    def at(s, x, y): return next((u for u in s.units.values() if u['x'] == x and u['y'] == y), None)
    def free(s, x, y):
        return s.inb(x, y) and (x, y) not in s.rocks and not s.at(x, y) and not any(c['x'] == x and c['y'] == y for c in s.castle)
    def area(s, x, y, r): return [(i, j) for i in range(x-r, x+r+1) for j in range(y-r, y+r+1) if s.inb(i, j)]
    def allies(s, u): return [v for v in s.units.values() if v['o'] == u['o'] and v is not u]
    def say(s, t): s.log.append(t)
    def nm(s, p): return 'Blue' if p == 0 else 'Red'

    def spawn(s, name, o, x, y, hp=None):
        u = {'id': s.nid, 'n': name, 'o': o, 'x': x, 'y': y, 'cd': {}, 'eff': {}, 'new': True, 'rev': False, 'sh': 0, 'ph': 0, 'ab': 0}
        s.nid += 1; s.units[u['id']] = u
        st = s.stats(u); u['mx'] = st['hp']; u['hp'] = hp or st['hp']
        return u

    def stats(s, u):
        hp, atk, rng, mv = CR[u['n']][1][s.biome(u)]
        if u['n'] == 'Moonfang' and s.night(): atk += 20; mv += 2
        if u['n'] == 'Forest Wolf':
            k = sum(1 for v in s.allies(u) if v['n'] in ('Forest Wolf', 'Flame Hound') and cheb(u['x'], u['y'], v['x'], v['y']) <= 3)
            atk += 10*min(k, 3)
        if 'weak' in u['eff']: atk = max(0, atk-10)
        if 'armor' in u['eff'] and s.biome(u) == 'ice': mv += 1
        if 'slow' in u['eff']: mv = max(0, mv-2)
        return {'hp': hp, 'atk': atk, 'rng': rng, 'mv': mv}

    def refresh(s):
        for u in s.units.values():
            n = s.stats(u)['hp']
            if n > u['mx']: u['hp'] += n-u['mx']
            else: u['hp'] = min(u['hp'], n)
            u['mx'] = n

    def sage(s, u):
        for v in s.allies(u):
            if v['n'] == 'Arcane Sage' and cheb(u['x'], u['y'], v['x'], v['y']) <= {'forest': 7, 'fire': 3}.get(s.biome(v), 5): return True
        return False

    def pw(s, u, base, kind):
        v = base + ((10 if kind == 'dmg' else 15) if s.sage(u) else 0)
        return v*2 if u.get('ovl') else v

    def heal(s, u, a): u['hp'] = min(u['mx'], u['hp']+a)

    def dmg(s, t, amt, magic=False):
        if any(v['n'] == 'Dwarf Guardian' and v['o'] == t['o'] and cheb(t['x'], t['y'], v['x'], v['y']) <= 3 for v in s.units.values()): amt -= 15
        if 'armor' in t['eff']: amt -= 20
        amt = max(1, amt)
        if 'frozen' in t['eff']: amt *= 2; del t['eff']['frozen']
        if t['n'] == 'Crystal Golem' and magic:
            cap = (60 if s.biome(t) == 'ice' else 40) - t['ab']
            h = min(amt//2, max(0, cap)); t['ab'] += h; t['ph'] += h
        if t['sh'] > 0:
            a = min(t['sh'], amt); t['sh'] -= a; amt -= a
            if t['sh'] <= 0: t['eff'].pop('shield', None)
        t['hp'] -= amt
        return amt

    def hitcastle(s, o, a): s.castle[o]['hp'] -= a

    def cleanup(s):
        for u in list(s.units.values()):
            if u['hp'] > 0: continue
            del s.units[u['id']]; b = s.biome(u); n = u['n']
            s.say(f"{s.nm(u['o'])} {n} was defeated.")
            hp = None
            if n == 'Skeleton Knight' and not u['rev'] and b != 'fire': hp = 60 if b == 'ice' else 40
            if n == 'Phoenix' and not u['rev'] and b != 'ice': hp = 90 if b == 'fire' else 60
            if hp: s.pending.append({'n': n, 'o': u['o'], 'x': u['x'], 'y': u['y'], 'due': s.round+1, 'hp': hp})

    def path(s, a, b, blocked):
        par = {a: None}; dist = {a: 0}; q = deque([a])
        while q:
            c = q.popleft()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                n = (c[0]+dx, c[1]+dy)
                if n in par or not s.inb(*n) or n in s.rocks: continue
                if n in blocked and n != b: continue
                par[n] = c; dist[n] = dist[c]+1; q.append(n)
        if b not in par or b in blocked:
            cand = [k for k in par if k not in blocked]
            b = min(cand, key=lambda k: (manh(k[0], k[1], b[0], b[1]), dist[k]))
        out = []
        while par[b] is not None: out.append(b); b = par[b]
        return out[::-1]

    # ---------- magic ----------
    def cast(s, p, n, m):
        x, y = m.get('x'), m.get('y'); u = s.units.get(m.get('u'))
        ally = bool(u and u['o'] == p)
        foe = bool(u and u['o'] != p and 'invis' not in u['eff'])
        kind = MAGIC[n][1]
        if kind == 'enemy' and not foe: return False
        if kind == 'ally' and not ally: return False
        if kind in ('area', 'portal') and not s.inb(x, y): return False
        if n == 'Weakening Curse': u['eff']['weak'] = 3
        elif n == "Nature's Blessing":
            for v in s.units.values():
                if v['o'] == p and cheb(x, y, v['x'], v['y']) <= 1: s.heal(v, 30)
        elif n == 'Frozen Armor': u['eff']['armor'] = 3
        elif n == 'Frost Prison': u['eff']['frozen'] = 2
        elif n == 'Divine Barrier': u['sh'] = 50; u['eff']['shield'] = 3
        elif n in ('Forest Awakening', 'Volcanic Eruption', 'Eternal Winter'):
            b = {'Forest Awakening': 'forest', 'Volcanic Eruption': 'fire', 'Eternal Winter': 'ice'}[n]
            for i, j in s.area(x, y, 1): s.grid[j][i] = b
        elif n == 'Chain Lightning':
            hit = set(); cur = u; d = 25
            while cur and d > 0:
                s.dmg(cur, d, True); hit.add(cur['id']); d -= 5
                c = [v for v in s.units.values() if v['id'] not in hit and cheb(cur['x'], cur['y'], v['x'], v['y']) <= 3]
                cur = min(c, key=lambda v: (cheb(cur['x'], cur['y'], v['x'], v['y']), manh(cur['x'], cur['y'], v['x'], v['y']))) if c else None
        elif n == 'Portal':
            if not s.free(x, y) or not any(v is not u and v['o'] == p and cheb(x, y, v['x'], v['y']) <= 2 for v in s.units.values()) or not ally: return False
            u['x'], u['y'] = x, y
        elif n == 'Time Distortion': s.flip()
        elif n == 'Meteor Strike':
            for v in s.units.values():
                if cheb(x, y, v['x'], v['y']) <= 1: s.dmg(v, 35, True)
            e = s.castle[1-p]
            if cheb(x, y, e['x'], e['y']) <= 1: s.hitcastle(1-p, 20)
            s.grid[y][x] = 'fire'
        elif n == 'Arcane Overload': u['ovl'] = True
        elif n == 'Invisibility': u['eff']['invis'] = 3
        elif n == 'Reincarnation':
            r = CR[u['n']][0]
            pool = [k for k, v in CR.items() if v[0] == (r+1 if r < 4 else 4) and k != u['n']]
            u['n'] = random.choice(pool); u['cd'] = {}; u['rev'] = False; u['mx'] = s.stats(u)['hp']; u['hp'] = u['mx']
        s.refresh()
        return True

    # ---------- abilities ----------
    def can_use(s, u, p, a):
        k = a.get('k')
        return bool(u) and u['o'] == p and not u['new'] and k in [x[0] for x in ACTIVE.get(u['n'], [])] and u['cd'].get(k, 0) <= 0

    def used(s, u, k):
        u['cd'][k] = next(c for kk, c, _ in ACTIVE[u['n']] if kk == k) + 0
        u.pop('ovl', None)
        s.say(f"{s.nm(u['o'])} {u['n']} used {ABIL_NAME[k]}.")

    def pre_abilities(s, orders):
        for p in (0, 1):
            for a in orders[p]['abil']:
                u = s.units.get(a.get('u')); k = a.get('k')
                if not s.can_use(u, p, a) or k not in ('step', 'rescue', 'convert', 'time'): continue
                x, y = a.get('x'), a.get('y'); ok = False
                if k == 'step' and s.free(x, y) and cheb(u['x'], u['y'], x, y) <= 8:
                    u['x'], u['y'] = x, y; u['stepb'] = True; ok = True
                    if s.biome(u) == 'forest': u['eff']['invis'] = 2
                elif k == 'rescue':
                    t = s.units.get(a.get('t')); r = 12 if s.biome(u) == 'grass' else 10
                    if t and t is not u and t['o'] == p and cheb(u['x'], u['y'], t['x'], t['y']) <= r:
                        spots = [q for q in s.area(u['x'], u['y'], 2) if s.free(*q)]
                        if spots:
                            q = (x, y) if (x, y) in spots else min(spots, key=lambda q: manh(q[0], q[1], t['x'], t['y']))
                            t['x'], t['y'] = q; t['noatk'] = True; ok = True
                elif k == 'convert' and a.get('b') in BI and s.inb(x, y):
                    r = 10 if s.biome(u) == 'ice' else 8
                    if cheb(u['x'], u['y'], x, y) <= r:
                        for i, j in s.area(x, y, 3 if s.sage(u) else 2): s.grid[j][i] = a['b']
                        ok = True
                elif k == 'time': s.flip(); s.pause = 2; ok = True
                if ok: s.used(u, k)
        s.refresh()

    # ---------- movement ----------
    def movement(s, orders):
        mv = {}
        for p in (0, 1):
            for uid, d in orders[p]['move'].items():
                u = s.units.get(uid)
                if u and u['o'] == p and not u['new'] and 'frozen' not in u['eff'] and isinstance(d, (list, tuple)) and len(d) == 2 and s.inb(d[0], d[1]) and (d[0], d[1]) not in s.rocks:
                    mv[uid] = tuple(d)
        blocked = {(u['x'], u['y']) for u in s.units.values() if u['id'] not in mv} | {(c['x'], c['y']) for c in s.castle}
        paths = {}
        for uid, d in mv.items():
            u = s.units[uid]
            paths[uid] = s.path((u['x'], u['y']), d, blocked)[:s.stats(u)['mv']]
        for _ in range(60):
            fin = {}
            for uid, pa in paths.items(): fin.setdefault(pa[-1] if pa else (s.units[uid]['x'], s.units[uid]['y']), []).append(uid)
            dup = [g for g in fin.values() if len(g) > 1]
            if not dup: break
            for g in dup:
                for uid in g:
                    if paths[uid]: paths[uid].pop()
        for uid, pa in paths.items():
            u = s.units[uid]; u['moved'] = len(pa)
            for (x, y) in pa:
                if u['n'] == 'Ice Spirit' and s.grid[y][x] == 'grass': s.grid[y][x] = 'ice'
                if u['n'] == 'Flame Hound' and s.grid[y][x] == 'grass': s.grid[y][x] = 'fire'
            if pa: u['x'], u['y'] = pa[-1]
        s.refresh()

    # ---------- combat ----------
    def combat(s, orders):
        units = list(s.units.values()); heals = []; run = []; attacks = []
        use = {}
        for p in (0, 1):
            for a in orders[p]['abil']:
                u = s.units.get(a.get('u'))
                if s.can_use(u, p, a) and a['k'] in ('dust', 'charge', 'blast', 'bite', 'runshoot', 'fireball', 'inferno'): use.setdefault(u['id'], a)
        # area / support abilities
        for uid, a in use.items():
            u = s.units[uid]; k = a['k']; st = s.stats(u); b = s.biome(u); o = u['o']; x, y = a.get('x'), a.get('y')
            if k == 'dust':
                v = s.pw(u, 35 if b == 'forest' else 25, 'heal')
                for t in s.allies(u):
                    if cheb(u['x'], u['y'], t['x'], t['y']) <= 4: heals.append((t, v))
            elif k == 'blast':
                v = s.pw(u, {'ice': 30, 'fire': 10}.get(b, 20), 'dmg')
                for t in units:
                    if t['o'] != o and cheb(u['x'], u['y'], t['x'], t['y']) <= 3: s.dmg(t, v, True); t['eff']['slow'] = 2
                if cheb(u['x'], u['y'], s.castle[1-o]['x'], s.castle[1-o]['y']) <= 3: s.hitcastle(1-o, 20)
            elif k == 'fireball':
                if not s.inb(x, y) or cheb(u['x'], u['y'], x, y) > 6: continue
                v = s.pw(u, {'fire': 36, 'ice': 12}.get(b, 21), 'dmg')
                for t in units:
                    if cheb(x, y, t['x'], t['y']) <= 1: s.dmg(t, v, True)
                e = s.castle[1-o]
                if cheb(x, y, e['x'], e['y']) <= 1: s.hitcastle(1-o, 20)
            elif k == 'inferno':
                d = a.get('d')
                if not (isinstance(d, (list, tuple)) and len(d) == 2 and d[0] in (-1, 0, 1) and d[1] in (-1, 0, 1) and d != [0, 0]): continue
                v = s.pw(u, 60 if b == 'fire' else 45, 'dmg'); tiles = [(u['x']+d[0]*i, u['y']+d[1]*i) for i in range(1, 6)]
                for t in units:
                    if t['o'] != o and (t['x'], t['y']) in tiles: s.dmg(t, v)
                e = s.castle[1-o]
                if (e['x'], e['y']) in tiles: s.hitcastle(1-o, 20)
                for (i, j) in tiles:
                    if s.inb(i, j): s.grid[j][i] = 'fire'
            elif k == 'charge': u['chg'] = True
            elif k == 'bite': u['bite'] = True
            elif k == 'runshoot': run.append((u, a))
            s.used(u, k)
        # normal attacks (positions are the post-movement snapshot)
        for u in units:
            if u['new'] or 'frozen' in u['eff'] or u.get('noatk'): continue
            tg = orders[u['o']]['targets'].get(u['id'])
            if not tg: continue
            st = s.stats(u); tgt = None
            for tid in tg.get('u', [])[:3]:
                v = s.units.get(tid)
                if v and v['o'] != u['o'] and 'invis' not in v['eff'] and cheb(u['x'], u['y'], v['x'], v['y']) <= st['rng']: tgt = v; break
            e = s.castle[1-u['o']]
            if not tgt and tg.get('c') and cheb(u['x'], u['y'], e['x'], e['y']) <= st['rng']: tgt = 'c'
            if not tgt:
                if tg.get('u') or tg.get('c'): s.say(f"{s.nm(u['o'])} {u['n']} had no target in range.")
                continue
            amt = st['atk']; b = s.biome(u)
            if u.pop('chg', None) and u.get('moved', 0) >= 3: amt += s.pw(u, 60 if b == 'grass' else 40, 'dmg')
            if u.pop('bite', None): amt += s.pw(u, 30 if b == 'fire' else 20, 'dmg'); u['bt'] = True
            if u.pop('stepb', None): amt += 20
            attacks.append((u, tgt, amt))
        for u in units: u.pop('chg', None)
        for u, tgt, amt in attacks:
            u['eff'].pop('invis', None)
            if tgt == 'c': s.hitcastle(1-u['o'], amt); s.say(f"{s.nm(u['o'])} {u['n']} hit the castle for {amt}.")
            else:
                d = s.dmg(tgt, amt); s.say(f"{s.nm(u['o'])} {u['n']} hit {s.nm(tgt['o'])} {tgt['n']} for {d}.")
                if u.pop('bt', None): s.grid[tgt['y']][tgt['x']] = 'fire'
        for t, v in heals: t['hp'] += v
        for u in units:
            u['hp'] += u['ph']; u['ph'] = 0; u['hp'] = min(u['hp'], u['mx']) if u['hp'] > 0 else u['hp']
        s.cleanup(); s.refresh()
        for u, a in run:
            if u['id'] not in s.units: continue
            x, y = a.get('x'), a.get('y')
            if not s.inb(x, y): continue
            blocked = {(v['x'], v['y']) for v in s.units.values() if v is not u} | {(c['x'], c['y']) for c in s.castle}
            pa = s.path((u['x'], u['y']), (x, y), blocked)[:(4 if s.biome(u) == 'grass' else 3)]
            if pa: u['x'], u['y'] = pa[-1]
        s.refresh()

    # ---------- summons ----------
    def summons(s, orders):
        want = {}
        for p in (0, 1):
            cnt = sum(1 for u in s.units.values() if u['o'] == p); used = set()
            for m in orders[p]['summon']:
                c = next((c for c in s.hand[p] if c['id'] == m.get('card')), None); x, y = m.get('x'), m.get('y')
                if not c or c['id'] in used or cnt >= 10 or not s.free(x, y) or cheb(x, y, s.castle[p]['x'], s.castle[p]['y']) > 3: continue
                used.add(c['id']); cnt += 1; want.setdefault((x, y), []).append((p, c))
        for (x, y), l in want.items():
            if len(l) != 1: continue
            p, c = l[0]; s.hand[p].remove(c); s.spawn(c['n'], p, x, y)

    def discard(s, p, k, cid):
        hand = s.hand[p] if k == 's' else s.mhand[p] if k == 'm' else None
        c = next((c for c in hand if c['id'] == cid), None) if hand is not None else None
        if c: hand.remove(c)

    # ---------- draws ----------
    def start_draw(s):
        for p in (0, 1):
            sp = 10-len(s.hand[p]); mp = 5-len(s.mhand[p])
            s.draw[p] = {'s': [s.new_card() for _ in range(min(3, sp))], 'reroll': True,
                         'm': [s.new_magic() for _ in range(min(2, mp))], 'sdone': False, 'mdone': False}
            if not s.draw[p]['s']: s.draw[p]['sdone'] = True
            if not s.draw[p]['m']: s.draw[p]['mdone'] = True

    def choose(s, p, m):
        d = s.draw[p]
        if not d: return
        if m.get('s') == 'keep' and not d['sdone']: s.hand[p] += d['s']; d['sdone'] = True
        elif m.get('s') == 'reroll' and d['reroll'] and not d['sdone']:
            d['s'] = [s.new_card() for _ in d['s']]; d['reroll'] = False
        if isinstance(m.get('m'), int) and not d['mdone'] and 0 <= m['m'] < len(d['m']): s.mhand[p].append(d['m'][m['m']]); d['mdone'] = True
        if d['sdone'] and d['mdone']: s.draw[p] = None

    def auto_draw(s):
        for p in (0, 1):
            d = s.draw[p]
            if d:
                if not d['sdone']: s.choose(p, {'s': 'keep'})
                if s.draw[p] and not d['mdone']: s.choose(p, {'m': 0})
                s.draw[p] = None

    # ---------- main resolution ----------
    def resolve(s, orders):
        s.log = []; deploy = s.round == 0
        for p in (0, 1):
            for uid in orders[p].get('disband', []):
                u = s.units.get(uid)
                if u and u['o'] == p: del s.units[uid]; s.say(f"{s.nm(p)} disbanded {u['n']}.")
        s.auto_draw(); s.summons(orders)
        if not deploy:
            for p in (0, 1):
                m = orders[p]['magic']
                if m:
                    c = next((c for c in s.mhand[p] if c['id'] == m.get('card')), None)
                    if c and s.cast(p, c['n'], m): s.mhand[p].remove(c); s.say(f"{s.nm(p)} cast {c['n']}.")
            s.cleanup(); s.pre_abilities(orders); s.movement(orders); s.combat(orders)
            for i in (0, 1):
                if s.castle[i]['hp'] <= 0:
                    s.over = 'draw' if s.over is not None else 1-i
                    if s.castle[1-i]['hp'] <= 0: s.over = 'draw'
        # end of round
        for u in list(s.units.values()):
            u['new'] = False; u.pop('noatk', None); u['moved'] = 0; u['ab'] = 0
            for k in list(u['cd']):
                u['cd'][k] -= 1
                if u['cd'][k] <= 0: del u['cd'][k]
            for k in list(u['eff']):
                u['eff'][k] -= 1
                if u['eff'][k] <= 0:
                    del u['eff'][k]
                    if k == 'shield': u['sh'] = 0
        for r in [r for r in s.pending if r['due'] <= s.round and not deploy]:
            s.pending.remove(r)
            spots = [q for q in sorted(s.area(r['x'], r['y'], 3), key=lambda q: manh(q[0], q[1], r['x'], r['y'])) if s.free(*q)]
            if spots:
                u = s.spawn(r['n'], r['o'], *spots[0], hp=r['hp']); u['new'] = False; u['rev'] = True; s.say(f"{s.nm(r['o'])} {r['n']} returned!")
        if not deploy:
            if s.pause > 0: s.pause -= 1
            else: s.cycle += 1
            if s.round % 3 == 0 and s.over is None: s.start_draw()
        s.round += 1
        s.refresh()

    # ---------- per-player view ----------
    def view(s, p):
        us = []
        for u in s.units.values():
            if u['o'] != p and 'invis' in u['eff']: continue
            st = s.stats(u)
            us.append({'id': u['id'], 'n': u['n'], 'o': u['o'], 'x': u['x'], 'y': u['y'], 'hp': u['hp'], 'mx': u['mx'], 'atk': st['atk'], 'rng': st['rng'], 'mv': st['mv'],
                       'cd': u['cd'], 'eff': u['eff'], 'new': u['new'], 'sh': u['sh'], 'ovl': bool(u.get('ovl')) if u['o'] == p else False})
        d = s.draw[p]
        return {'w': s.w, 'h': s.h, 'grid': s.grid, 'rocks': sorted(s.rocks), 'castle': s.castle, 'units': us, 'round': s.round, 'night': s.night(),
                'hand': s.hand[p], 'mhand': s.mhand[p], 'draw': d, 'log': s.log, 'over': s.over, 'me': p, 'pending': len([r for r in s.pending if r['o'] == p])}
