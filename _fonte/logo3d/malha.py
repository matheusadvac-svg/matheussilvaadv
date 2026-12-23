# Gera a malha 3D da logo MS (assets/logo3d.js) a partir do tracado da logo oficial.
# Uso: python3 malha.py logo3d.src.js saida/logo3d.js     (pip install shapely triangle numpy)
import sys, math, json, base64, numpy as np, triangle as tr
from shapely.geometry import LineString, Polygon, box, MultiPolygon
CX, CY, K = 686., 598., 540.              # centro e escala: unidades = pixels da logo ampliada 5x
Q = 16000                                  # quantizacao das posicoes
def arco(cx, cy, rx, ry, a0, a1, n=26):
    return [(cx+rx*math.cos(math.radians(a)), cy+ry*math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
# --- M: um traco so, de largura 130 e pontas redondas
sl = (387-112.5)/(1130-130); sr = (1258-992)/(1130-130)
M = LineString([(112.5-sl*200, 1330), (387,130), (686,787), (992,130), (1258+sr*200, 1330)]).buffer(65, quad_segs=14)
M = M.intersection(box(-500, 0, 2000, 1130))
# --- S
S = Polygon([(1158,500)] + arco(500,591.5,83,91.5,-90,-270) + arco(1055,906,215,223,-90,90,34)
            + [(220,1130),(260,995)] + arco(1040,897.5,100,97.5,90,-90) + arco(485,582.5,210,217.5,90,270,34) + [(1117,365)])
assert M.is_valid and S.is_valid
R, H = 250, 775
P = Polygon([p for q in (arco(CX+H-R,CY+H-R,R,R,0,90,16), arco(CX-H+R,CY+H-R,R,R,90,180,16), arco(CX-H+R,CY-H+R,R,R,180,270,16), arco(CX+H-R,CY-H+R,R,R,270,360,16)) for p in q])
ss = lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
Z_ATRAS, Z_S, Z_FRENTE, BASE = 4., 58., 96., -50.
def zM(x, y):
    """O M entrelaca o S como na logo: perna esq. atras, V na frente, subida da direita atras."""
    x, y = np.asarray(x,float), np.asarray(y,float)
    w = 85 - 47*np.clip((y-150)/180,0,1)
    esq = ss(402-w, 402+w, x)
    dirr = ss(505, 662, y)
    f = np.where(x < 690, esq, np.where((y > 500) & (x < 960), dirr, 0))
    # topo do V: transicao suave entre os lados
    return Z_ATRAS + (Z_FRENTE-Z_ATRAS)*f
def outline(poly, passo):
    c = np.array(poly.exterior.coords)[:-1]
    if Polygon(c).exterior.is_ccw is False: c = c[::-1]
    out = []
    for i in range(len(c)):
        a, b = c[i], c[(i+1)%len(c)]
        d = np.hypot(*(b-a))
        if d < .5: continue
        n = max(1, int(math.ceil(d/passo)))
        out += [a+(b-a)*k/n for k in range(n)]
    return np.array(out)
pos, nor, idx = [], [], []
def add(p, n):
    pos.append(p); nor.append(n); return len(pos)-1
def solido(poly, zf, zb, bev, passo, area, nb=4, bisel_atras=False):
    c = outline(poly, passo); N = len(c)
    e = np.roll(c,-1,0)-c; e /= np.linalg.norm(e,axis=1)[:,None]
    ne = np.stack([e[:,1], -e[:,0]],1)                 # normal para fora (CCW)
    prev = np.roll(ne,1,0); dot = (ne*prev).sum(1)
    canto = dot < math.cos(math.radians(24))
    mit = (ne+prev)/(1+dot)[:,None]                      # deslocamento em mitra
    med = (ne+prev); med /= np.linalg.norm(med,axis=1)[:,None]
    g = lambda x,y: ((zf(x+1,y)-zf(x-1,y))/2, (zf(x,y+1)-zf(x,y-1))/2)
    aneis = [('f', a) for a in np.linspace(90,0,nb+1)] + ([('b', a) for a in np.linspace(0,90,nb+1)] if bisel_atras else [('b',0)])
    def ponto(i, tipo, a, n2):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = c[i] - mit[i]*bev*(1-ca)
        if tipo=='f':
            z = float(zf(*q)) - bev*(1-sa); gx, gy = g(*q)
            n = np.array([n2[0]*ca-gx*sa, n2[1]*ca-gy*sa, sa])
        else:
            z = zb + bev*(1-sa) if bisel_atras else zb
            n = np.array([n2[0]*ca, n2[1]*ca, -sa if bisel_atras else 0.])
        return add((*q, z), n/np.linalg.norm(n))
    L = []; Rr = []
    for i in range(N):
        if canto[i]:
            L.append([ponto(i,t,a,prev[i]) for t,a in aneis]); Rr.append([ponto(i,t,a,ne[i]) for t,a in aneis])
        else:
            v = [ponto(i,t,a,med[i]) for t,a in aneis]; L.append(v); Rr.append(v)
    for i in range(N):
        A, B = Rr[i], L[(i+1)%N]
        for k in range(len(aneis)-1):
            idx.extend([A[k],A[k+1],B[k], B[k],A[k+1],B[k+1]])
    # tampas
    ins = c - mit*bev
    seg = [(i,(i+1)%N) for i in range(N)]
    t = tr.triangulate(dict(vertices=ins, segments=seg), 'pYY' + (f'qa{area}' if area else ''))
    V, T = t['vertices'], t['triangles']
    b0 = len(pos)
    for x,y in V:
        gx, gy = g(x,y); n = np.array([-gx,-gy,1.]); add((x,y,float(zf(x,y))), n/np.linalg.norm(n))
    idx.extend((T+b0).ravel().tolist())
    t = tr.triangulate(dict(vertices=ins if bisel_atras else c, segments=seg), 'pYY'); b0 = len(pos)
    for x,y in t['vertices']: add((x,y,zb),(0,0,-1.))
    idx.extend((t['triangles'][:,::-1]+b0).ravel().tolist())
    return c
partes = []
def parte(*a, **k):
    i0 = len(idx); c = solido(*a, **k); partes.append([i0, len(idx)-i0]); return c
flat = lambda z: (lambda x,y: np.zeros_like(np.asarray(x,float))+z)
cM = parte(M, zM, BASE, 17, 26, 420)
cS = parte(S, flat(Z_S), BASE, 17, 400, 0)
cP = parte(P, flat(-46.), -250., 34, 4000, 0, nb=6, bisel_atras=True)
pos = np.array(pos); nor = np.array(nor); idx = np.array(idx)
pos[:,0] = (pos[:,0]-CX)/K; pos[:,1] = -(pos[:,1]-CY)/K; pos[:,2] /= K; nor[:,1] *= -1
# o eixo y foi invertido: reorienta os triangulos pela normal
a,b,c = (pos[idx.reshape(-1,3)[:,k]] for k in range(3)); f = np.cross(b-a,c-a)
s = (f*nor[idx.reshape(-1,3)].mean(1)).sum(1); T = idx.reshape(-1,3).copy(); T[s<0] = T[s<0][:,::-1]; idx = T.ravel()
print('vertices',len(pos),'triangulos',len(idx)//3,'max',abs(pos).max(), 'M', M.bounds,'S',S.bounds)
assert len(pos) < 65536
ip = np.round(pos*Q/2).astype('<i2'); inn = np.round(nor*127).astype('i1'); ii = idx.astype('<u2')
# planar + delta: comprime melhor no gzip do servidor
def delta(a): return np.diff(a, axis=0, prepend=a[:1]*0).astype(a.dtype)
raw = b''.join(delta(ip[:,k]).tobytes() for k in range(3)) + b''.join(inn[:,k].tobytes() for k in range(3)) + delta(ii).tobytes()
# mapa de altura (sombra e oclusao): 192x192, 1 unidade = area [-1.35,1.35]
n = 192; g = (np.arange(n)+.5)/n*2.7-1.35; X, Y = np.meshgrid(g*K+CX, CY-g*K)
import shapely
mm, sm = (np.clip(.5-(np.where(shapely.contains_xy(p,X,Y),-1,1)*shapely.distance(p.exterior,shapely.points(X,Y)))/14,0,1) for p in (M,S))
base = -46.
h = np.maximum(mm*(zM(X,Y)-base), sm*(Z_S-base))/150
hb = np.round(np.clip(h,0,1)*255).astype('u1')
src = open(sys.argv[1], encoding='utf-8').read()
D = dict(nv=len(pos), ni=len(idx), q=2/Q, partes=partes, malha=base64.b64encode(raw).decode(), altura=base64.b64encode(hb.tobytes()).decode(), hz=[base/K, 150/K])
out = src.replace('__DADOS__', json.dumps(D, separators=(',',':')))
open(sys.argv[2],'w',encoding='utf-8').write(out)
import gzip; print('js', len(out), 'gzip', len(gzip.compress(out.encode())))
if len(sys.argv) > 3:
    from PIL import Image, ImageDraw
    im = Image.open(sys.argv[3]).convert('RGB'); d = ImageDraw.Draw(im)
    for c,col in ((cM,'cyan'),(cS,'lime')): d.line([tuple(p) for p in c]+[tuple(c[0])], fill=col, width=2)
    im.save('conf.png')
