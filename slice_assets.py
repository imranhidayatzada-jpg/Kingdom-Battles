"""Slices the art sheet into transparent sprites. Run once: python slice_assets.py <sheet.png>"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage
im = Image.open(sys.argv[1]).convert('RGB'); OUT = 'static/img/'
NAMES = ["Swordsman","Elven Archer","Fairy","Goblin Scout","Dwarf Guardian","Royal Cavalry","Ice Spirit","Skeleton Knight","Flame Hound","Forest Wolf","Phoenix","Centaur Ranger","Shadow Assassin","Crystal Golem","Fire Mage","Valkyrie","Moonfang","Arcane Sage","Ancient Dragon","Spirit Sovereign"]
slug = lambda n: n.lower().replace(' ', '_')
ROWS = [(62,180),(215,338),(362,494),(518,662)]
def mids(c, l, r): return [l]+[(c[i]+c[i+1])//2 for i in range(4)]+[r]
B = [mids([108,256,392,531,675],20,752)]*3 + [[20,176,350,462,632,752]]
R = [mids([872,1020,1157,1297,1440],785,1515)]*3 + [[785,940,1115,1220,1398,1515]]

def key(crop, pad=True):
    a = np.array(crop).astype(int)
    border = np.concatenate([a[0], a[-1], a[:,0], a[:,-1]])
    bg = np.median(border, axis=0)
    d = np.sqrt(((a-bg)**2).sum(2))
    mask = d < 28
    lab, n = ndimage.label(mask)
    edge = set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]]))) - {0}
    bgm = np.isin(lab, list(edge))
    bgm = ndimage.binary_dilation(bgm, iterations=1) & (d < 60)
    alpha = np.where(bgm, 0, 255).astype(np.uint8)
    out = np.dstack([a.astype(np.uint8), alpha])
    img = Image.fromarray(out, 'RGBA')
    bb = img.getbbox()
    return img.crop(bb) if bb else img

def fit(img, s=160):
    w,h = img.size; k = s/max(w,h)
    img = img.resize((max(1,int(w*k)),max(1,int(h*k))), Image.LANCZOS)
    c = Image.new('RGBA',(s,s),(0,0,0,0)); c.paste(img,((s-img.width)//2,s-img.height)); return c

i = 0
for r,(y0,y1) in enumerate(ROWS):
    for c in range(5):
        for team,bounds in ((0,B),(1,R)):
            x0,x1 = bounds[r][c], bounds[r][c+1]
            fit(key(im.crop((x0,y0,x1,y1)))).save(f"{OUT}{slug(NAMES[i])}_{team}.png")
        i += 1
fit(key(im.crop((30,755,296,968))),240).save(OUT+'moonfang_night_0.png')
fit(key(im.crop((312,755,580,968))),240).save(OUT+'moonfang_night_1.png')
fit(key(im.crop((960,795,1130,968))),200).save(OUT+'boulder.png')
fit(key(im.crop((1150,762,1327,978))),200).save(OUT+'castle_0.png')
fit(key(im.crop((1345,762,1518,978))),200).save(OUT+'castle_1.png')
# biomes: take one tile (top-left quadrant of each 2x2 block) and make it a perfect square
for nm,(x0,y0,x1,y1) in {'grass':(614,757,754,838),'forest':(781,757,921,840),'fire':(614,850,754,970),'ice':(781,850,921,970)}.items():
    w,h = x1-x0, y1-y0
    q = im.crop((x0+2,y0+2,x0+w//2-1,y0+h//2-1)).resize((128,128), Image.LANCZOS)
    q.save(f"{OUT}tile_{nm}.png")
# contact sheet for checking
sheet = Image.new('RGB',(160*10,160*5),(40,40,60))
import glob
for k,f in enumerate(sorted(glob.glob(OUT+'*.png'))):
    t = Image.open(f).convert('RGBA'); t.thumbnail((158,158)); sheet.paste(t,((k%10)*160,(k//10)*160),t)
sheet.save('/home/claude/contact.png')
