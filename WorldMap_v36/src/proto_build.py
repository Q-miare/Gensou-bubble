"""Gensou Bubble v3.6 Paper Atlas:
Urban-engineering road network & short-connection architecture:
1) Continuous multi-tier continent + 3 closely nested sky/nether/moon terraces
2) Urban-morphology road subdivision (Barthélemy-Flammini / Boeing / Space Syntax):
   - Organic historic cities (Human Village, Old Capital): ~70-85% T-junctions, variable block sizes, 3-tier hierarchy
   - Shinjuku Hybrid (Animal Realm, Outside World): planned megablocks vs fine-grained alleys + diagonal rail + park void
   - Planned Grid (Lunar Capital, Kyoto north): high 4-way symmetry
   - Mainland Countryside: organic curved rural side-lanes breaking oversized parcels so 1,200 tiles breathe naturally
3) Short inter-realm/cliff/river/terrace connections (capped strictly to 2-3 steps!)
4) Street-aligned perimeter blocks + site-specific landmark compounds
"""
import math, json, hashlib, sys
from pathlib import Path
from collections import Counter, deque
from time import perf_counter as now
import numpy as np
import networkx as nx
from scipy.interpolate import CubicHermiteSpline, LinearNDInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree, Delaunay
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union, polygonize, substring, split as shp_split
from shapely import STRtree, contains_xy, prepare
import mapbox_earcut

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
DATA = ROOT / 'data'
TMP = ROOT / '.work'
for p in (DATA, TMP): p.mkdir(exist_ok=True)

from mesh import Sheet, rgb, tint, mix, circle, ring, pi, tau, sin, cos

def read(file): return (SRC / file).read_text(encoding='utf-8-sig').strip().splitlines()
def seed(key): return int.from_bytes(hashlib.sha256(key.encode()).digest()[:6], 'little')
def clamp(t): return np.clip(t, 0, 1)
def smooth(t):
 t = clamp(t)
 return t * t * (3 - 2 * t)
def blend(a, c, t): return a + (np.array(rgb(c) if isinstance(c, str) else c) - a) * np.asarray(t)[..., None]
def gauss(x, y, u, v, r, h=None): return np.exp(-(((x - u) / r) ** 2 + ((y - v) / (h or r)) ** 2))
def wave(t, i=0): return 1 + .075 * np.sin(3 * t + i) + .042 * np.sin(5 * t - i)

def line_samples(line, dist):
 pts = np.array(line)
 d = np.r_[0, np.linalg.norm(np.diff(pts, axis=0), axis=1).cumsum()]
 return np.column_stack([np.interp(dist, d, x) for x in pts.T])

def curve(points):
 a = np.array(points, dtype=float)
 if len(a) == 2: return a
 t = np.r_[0, np.linalg.norm(np.diff(a, axis=0), axis=1).cumsum()]
 v = np.diff(a, axis=0) / np.diff(t)[:, None]
 m = np.vstack([v[0], (v[1:] + v[:-1]) * .45, v[-1]])
 out = CubicHermiteSpline(t, a, m)(np.linspace(0, t[-1], math.ceil(t[-1] * 2) + 1))
 out[0] = a[0]; out[-1] = a[-1]
 return out

def allocate(w, count, minimum=1):
 w = np.asarray(w, float)
 if len(w) == 0: return np.array([], dtype=int)
 lo, hi = 0.0, 1.0
 def calc(x): return np.maximum(minimum, np.rint(x * w)).astype(int)
 while calc(hi).sum() < count: hi *= 2
 for _ in range(50):
  mid = (lo + hi) / 2
  if calc(mid).sum() <= count: lo = mid
  else: hi = mid
 a = calc(lo)
 diff = count - int(a.sum())
 if diff > 0:
  for i in np.argsort(-(lo * w - a), kind='stable')[:diff]: a[i] += 1
 elif diff < 0:
  cand = [i for i in np.argsort(lo * w - a, kind='stable') if a[i] > minimum]
  for i in cand[:-diff]: a[i] -= 1
 assert int(a.sum()) == count, (int(a.sum()), count)
 return a

# =========================================================================
# 0. 大地・水系・主要拠点の事前定義（道路細分化の障害物チェックにも使う！）
# =========================================================================
LAKES = [
 ('continent', -49.5, 22.0, 12.8, 8.6, 0.75, '4aa9bb', '236590'),   # 霧の湖
 ('continent', -53.0, 56.0, 5.5, 3.8, 7.20, '48b7ae', '287791'),    # 風神の湖
 ('continent', -34.0, -34.5, 6.8, 4.4, 0.85, '7ddbc7', '3d91ac'),   # 蓮の池
 ('continent', -128.0, 32.0, 8.2, 6.4, -1.75, '3fa7a6', '194c62'),  # 霊長園の外濠
 ('continent', -126.0, -30.0, 7.4, 5.8, -4.75, 'ff9e2c', 'c9351c'), # 灼熱地獄跡クレーター
 ('continent', -144.0, -42.0, 6.2, 4.8, -5.05, '5c2233', '21152b'), # 旧血の池
 ('moon_terrace', 142.0, -82.0, 11.5, 8.0, 8.55, '80d0db', '5378a5'), # 静かの海
]

RIVERS = [
 ('continent', 'sanzu', [(-104, 102, 1.55, 5.5), (-114, 90, 1.55, 6.0), (-118, 80, 1.55, 6.2), (-116, 70, 1.55, 4.8), (-110, 62, 1.55, 3.0)]),
 ('continent', 'jade', [(-17, 42, 3.4, 0.8), (-22, 24, 1.4, 0.85), (-25, 10, 0.55, 1.0), (-24, -10, 0.25, 1.15), (-15, -20, 0.08, 1.1), (2, -21, 0.05, 1.1), (18, -19, 0.02, 1.25), (27, -14, -0.02, 1.35), (42, -18, -0.15, 1.3), (62, -24, -0.25, 1.5)]),
 ('continent', 'spring', [(-53, 55, 7.2, 1.0), (-42, 48, 6.2, 1.3), (-33, 45, 3.8, 1.35), (-37, 32, 1.3, 1.25), (-42, 26, 0.72, 1.1)]),
 ('continent', 'barrier', [(101, 46, 0.95, 2.2), (102, 24, 0.95, 2.4), (101, 4, 0.95, 2.4), (102, -18, 0.95, 2.4), (101, -38, 0.95, 2.0)]),
]

MAJOR = [
 ('scarlet',    -3.5,  5.5, 9.5, 7.5, 4.8, '943235', '482b3b', True),
 ('hakugyoku',   0.0,  6.0, 10.0, 7.8, 4.4, 'e6d2cc', '4e5b73', True),
 ('eientei',     0.0,  5.2, 9.0, 7.0, 3.0, 'eadbc0', '355e50', False),
 ('moriya',     -1.5,  5.0, 8.2, 6.4, 3.4, 'e8d6b5', '445c4f', True),
 ('firepit',     0.0,  0.0, 10.5, 9.0, 2.2, '6b272a', 'ff9830', False),
 ('ship',        0.0,  0.0, 11.5, 5.2, 3.6, 'c4884c', 'fff1cf', True),
 ('yume',        2.0,  5.5, 8.0, 8.0, 4.0, 'e3c88e', '2f485e', True),
 ('castle',      0.0,  5.8, 9.2, 8.2, 6.2, '4c3861', '826e99', True),
 ('moon',        0.0,  6.2, 10.5, 7.6, 5.0, 'f2f5fa', '4685a3', True),
 ('doors',       0.0,  5.2, 8.5, 6.5, 3.8, '5d3b75', 'd4a44a', False),
 ('garden',      0.0,  0.0, 9.5, 8.5, 2.6, '4a8559', '74b56a', True),
 ('rainbow',     0.0,  5.5, 9.0, 6.5, 3.6, '534a78', 'f0be5b', False),
 ('asama',       0.0,  5.5, 9.6, 9.6, 5.8, 'b5794c', 'e6b570', True),
 ('hakurei',     4.5,  3.5, 6.5, 5.2, 2.6, 'f0dec0', 'a6362b', False),
 ('temple',      0.0, -5.2, 7.5, 6.0, 3.2, 'e8d5b3', '354354', True),
 ('palace',     -5.2,  3.5, 7.8, 6.2, 3.8, '874e63', '342b47', True),
 ('reactor',     4.5, -2.5, 6.5, 6.5, 3.4, '4d3c52', 'ffaa33', True),
 ('kyoto',       5.5,  4.0, 8.2, 4.6, 3.2, '738694', 'b8c7d1', False),
 ('tokyo',       6.5,  0.0, 9.0, 7.5, 5.5, '5c7285', 'c9d8e0', True),
 ('start',       0.0,  0.0, 2.2, 2.2, 2.6, '367a6e', '8ed9c8', False),
]

def outline(coords):
 pts = np.array(coords)
 for _ in range(2):
  end = np.roll(pts, -1, axis=0)
  pts = np.stack((.78 * pts + .22 * end, .22 * pts + .78 * end), axis=1).reshape(-1, 2)
 return Polygon(pts).buffer(0)

def read_raw_lands():
 D = {}
 for row in read('lands.txt'):
  if not row or row[0] == '#': continue
  if not row[0].isdigit() and row[0] != '-':
   key, h, base, side, foot = row.split(); continue
  D[key] = dict(poly=outline([tuple(map(float, x.split(','))) for x in row.split()]),
                h=float(h), base=base, side=side, foot=foot)
 return D

# =========================================================================
# 1. グラフ＆道の幾何学 ＋ 都市工学ベースの自然発生・計画細分化アルゴリズム
# =========================================================================
def load_graph():
 places, zones, roads = {}, {}, []
 G = nx.Graph()
 for l in read('sites.txt'):
  if not l or l.startswith('#'): continue
  if l.startswith('@'):
   k, name, world = l[1:].split()
   zones[k] = dict(id=k, name=name, world=world)
   continue
  p_l = [x.strip() for x in l.split(' | ')]
  a, cite, blurb = p_l[0], p_l[1], p_l[2]
  key, x, y, name, kind, ref, *aliases = a.split()
  assert key not in places, key
  hub = int(kind) if kind.isnumeric() else 0
  k_kind = 'event' if hub or kind == 'e' else {'p': 'property', 'b': 'gain', 'start': 'start'}[kind]
  places[key] = dict(id=key, xy=[float(x), float(y)], zone=k, name=name, kind=k_kind, hub=hub,
                     ref=ref.replace('_', ' '), cite='' if cite == '-' else cite,
                     aliases=aliases[0].split(',') if aliases else [], note=blurb)
  G.add_node(key)
 for l in read('roads.txt'):
  if not l or l.startswith('#'): continue
  if l.startswith(':'): mode = l[1:]; continue
  a, via = None, []
  for word in l.split():
   if ',' in word:
    via.append(list(map(float, word.split(','))))
   else:
    if word not in places: raise ValueError('Unknown stop ' + word)
    if a:
     assert not G.has_edge(a, word), (a, word)
     G.add_edge(a, word, mode=mode)
     roads.append(dict(a=a, b=word, kind=mode, via=via))
    a = word; via = []
  assert not via
 return zones, places, roads, G

def shape_road(r, P):
 a, b = r['a'], r['b']
 p, q = np.array(P[a]['xy']), np.array(P[b]['xy'])
 m = r['kind']
 if r['via']: return curve([p, *r['via'], q])
 d = np.linalg.norm(q - p)
 if m in ('boulevard', 'street', 'alley', 'rail', 'cable', 'cliff') or d < 6.5:
  return np.array([p, q])
 rng = np.random.default_rng(seed(a + '-' + b))
 n = np.array([p[1] - q[1], q[0] - p[0]]) / d
 amp = 0.11 if m == 'mount' else 0.08
 bend = min(2.4, d * amp) * rng.choice([-1, 1]) * rng.uniform(.55, 1.05)
 if d > 16 and rng.random() < .55:
  return curve([p, p + .32 * (q - p) + n * bend * .82, p + .70 * (q - p) - n * bend * .62, q])
 return curve([p, p + rng.uniform(.36, .64) * (q - p) + n * bend, q])

def inspect_roads(R, min_dist=1.80):
 lines = [r['line'] for r in R]
 tree = STRtree(lines); bad = []
 for j, r in enumerate(R):
  for k in tree.query(lines[j], predicate='dwithin', distance=min_dist):
   if j <= k: continue
   s = R[k]
   if ({r['a'], r['b']} & {s['a'], s['b']}) and lines[j].intersection(lines[k]).geom_type == 'Point':
    continue
   bad.append((r['a'] + '-' + r['b'], s['a'] + '-' + s['b'], round(lines[j].distance(lines[k]), 2)))
 return bad

def mrr_axes(poly):
 """Minimum Rotated Rectangle の長軸単位ベクトル・短軸単位ベクトル・長辺・短辺・中心を返す"""
 rect = poly.minimum_rotated_rectangle
 coords = np.array(rect.exterior.coords)[:4]
 e0 = coords[1] - coords[0]; e1 = coords[2] - coords[1]
 l0 = float(np.linalg.norm(e0)); l1 = float(np.linalg.norm(e1))
 if l0 >= l1:
  u_long, u_short, L, W = e0 / max(l0, 1e-6), e1 / max(l1, 1e-6), l0, l1
 else:
  u_long, u_short, L, W = e1 / max(l1, 1e-6), e0 / max(l0, 1e-6), l1, l0
 center = coords.mean(axis=0)
 return u_long, u_short, L, W, center

def tangent_at(line, dist):
 """LineString 上の距離 dist における単位接線ベクトル"""
 L = line.length
 d0 = max(0.0, dist - 0.35); d1 = min(L, dist + 0.35)
 p0 = np.array(line.interpolate(d0).coords[0])
 p1 = np.array(line.interpolate(d1).coords[0])
 v = p1 - p0
 n = float(np.linalg.norm(v))
 return v / n if n > 1e-6 else np.array([1.0, 0.0])

def min_angle_at_node(node_id, vec, P, R):
 """既存ノード node_id に接続する全道路と vec の最小なす角（度）"""
 p0 = np.array(P[node_id]['xy'])
 vn = vec / max(float(np.linalg.norm(vec)), 1e-6)
 best = 180.0
 for r in R:
  if r['a'] == node_id:
   p1 = np.array(r['line'].interpolate(min(1.5, r['line'].length)).coords[0])
  elif r['b'] == node_id:
   p1 = np.array(r['line'].interpolate(max(0.0, r['line'].length - 1.5)).coords[0])
  else:
   continue
  u = p1 - p0; un = float(np.linalg.norm(u))
  if un < 1e-6: continue
  cos_a = float(np.clip(np.dot(vn, u / un), -1.0, 1.0))
  best = min(best, math.degrees(math.acos(cos_a)))
 return best

def build_obstacle_polys(P):
 """湖・大河（三途・結界）・主要拠点ボリューム中心を障害物ポリゴンとして構築"""
 obs_lakes = []
 for _, lx, ly, rx, ry, _, _, _ in LAKES:
  ang = np.linspace(0, tau, 36, endpoint=False)
  pts = np.column_stack([lx + np.cos(ang) * (rx + 1.1), ly + np.sin(ang) * (ry + 1.1)])
  obs_lakes.append(Polygon(pts))
 obs_sanzu = LineString([(-104, 102), (-114, 90), (-118, 80), (-116, 70), (-110, 62)]).buffer(4.5)
 obs_barrier = LineString([(101, 46), (102, 24), (101, 4), (102, -18), (101, -38)]).buffer(2.6)
 obs_cliff = Polygon([(-103, 56), (-91, 56), (-91, -50), (-103, -50)])
 obs_major = []
 for key, dx, dy, bw, bd, *_ in MAJOR:
  if key not in P: continue
  mx, my = P[key]['xy'][0] + dx, P[key]['xy'][1] + dy
  hw, hd = bw * 0.62, bd * 0.62
  obs_major.append(Polygon([(mx - hw, my - hd), (mx + hw, my - hd), (mx + hw, my + hd), (mx - hw, my + hd)]))
 return unary_union(obs_lakes), obs_sanzu, obs_barrier, obs_cliff, unary_union(obs_major)

def subdivide_network(Z, P, R):
 """都市工学（Barthélemy-Flammini / Boeing / Space Syntax）に基づく2次・3次道路網の生成！
 - 有機的都市（人里・旧都）：オフセットT字路（3叉路率70〜85%）・可変ブロック面積（対数正規分布）
 - 新宿型ハイブリッド（畜生界・外の世界）：西側/東京は大街区スーパーブロック、東側/京都は細街区・碁盤目
 - 計画都城（月の都）：厳格な左右対称・直交グリッド
 - 本土の田園・森・山：巨大区画を緩やかな曲線脇道（lane/mount）で自然分割し、マス過密を解消！
 """
 rng = np.random.default_rng(202604)
 raw_lands = read_raw_lands()
 obs_lakes, obs_sanzu, obs_barrier, obs_cliff, obs_major = build_obstacle_polys(P)

 for r in R:
  r['line'] = LineString(shape_road(r, P))
 initial_bad = inspect_roads(R, 1.75)
 assert not initial_bad, f'Initial skeleton collision: {initial_bad[:8]}'

 # 1次骨格から全閉鎖ポリゴン（街区・農地・森林区画）を抽出
 initial_faces = list(polygonize(unary_union([r['line'] for r in R])))
 skel_pts = np.array([p['xy'] for p in P.values()])
 skel_tree = cKDTree(skel_pts)
 skel_zones = [p['zone'] for p in P.values()]

 urban_zones = {'village', 'old', 'animal', 'outside', 'moon'}
 rural_zones = {'plain', 'shrine', 'forest', 'border', 'lake', 'mtn', 'valley', 'san', 'spring', 'temple', 'bamboo', 'sun', 'hill'}

 # ポリゴンごとに都市工学パラメータを決定
 def face_policy(poly, depth):
  cx, cy = poly.centroid.x, poly.centroid.y
  zname = skel_zones[skel_tree.query([cx, cy])[1]]
  world = Z[zname]['world']
  # ポリゴン全体が同一ワールドの陸地内にあること（テラス間の虚空の穴は絶対に分割しない！）
  if not raw_lands[world]['poly'].buffer(1.8).contains(poly):
   return None
  # 湖・三途の河・大断崖・霊長園外濠の真上は分割しない
  if obs_lakes.contains(Point(cx, cy)): return None
  if zname in rural_zones and (obs_sanzu.contains(Point(cx, cy)) or obs_barrier.contains(Point(cx, cy)) or obs_cliff.contains(Point(cx, cy))):
   return None

  area = poly.area
  if zname == 'village':
   # 江戸型城下町：多様な街区面積・強いT字路オフセット・わずかな有機的揺らぎ（路地・横丁を豊富に生成！）
   if depth >= 3 or area < 24.0: return None
   target = rng.uniform(24.0, 44.0)
   if area < target: return None
   return dict(zone=zname, mode='street' if depth == 0 else 'alley', orthogonal=False,
               offset=(0.35, 0.65), jitter=8.5, snap_r=2.5, min_len=4.0, min_clear=1.95, curved=False)
  elif zname == 'old':
   # 旧都・温泉街：有機的歓楽街。灼熱地獄クレーター(y<-22)と地霊殿(x<-138,y<-18)は広く残す
   if cy < -20.0 or (cx < -138.0 and cy < -16.0): return None
   if depth >= 3 or area < 36.0: return None
   target = rng.uniform(36.0, 68.0)
   if area < target: return None
   return dict(zone=zname, mode='street' if depth == 0 else 'alley', orthogonal=False,
               offset=(0.35, 0.65), jitter=9.0, snap_r=2.8, min_len=4.8, min_clear=2.10, curved=False)
  elif zname == 'animal':
   # 新宿型ハイブリッド：霊長園の緑地は抜く。西側は大街区(西新宿)、東側は細街区(歌舞伎町)
   if math.hypot(cx - (-128.0), cy - 32.0) < 10.5: return None
   if cx < -128.0:
    if depth >= 1 or area < 105.0: return None
    return dict(zone=zname, mode='street', orthogonal=True,
                offset=(0.45, 0.55), jitter=1.0, snap_r=3.4, min_len=6.2, min_clear=2.3, curved=False)
   else:
    if depth >= 3 or area < 44.0: return None
    return dict(zone=zname, mode='street' if depth == 0 else 'alley', orthogonal=False,
                offset=(0.36, 0.64), jitter=4.5, snap_r=2.9, min_len=4.8, min_clear=2.15, curved=False)
  elif zname == 'outside':
   # 京都（北 y>16）＝厳格な条坊碁盤目 / 東京（南東）＝新宿型スーパーブロック＋新幹線斜交
   if cy > 16.0:
    if depth >= 3 or area < 48.0: return None
    return dict(zone=zname, mode='street' if depth == 0 else 'alley', orthogonal=True, grid_step=8.0,
                offset=(0.48, 0.52), jitter=0.0, snap_r=3.6, min_len=5.0, min_clear=2.15, curved=False)
   else:
    if depth >= 2 or area < 78.0: return None
    return dict(zone=zname, mode='street' if depth == 0 else 'alley', orthogonal=False,
                offset=(0.38, 0.62), jitter=3.0, snap_r=3.3, min_len=5.6, min_clear=2.25, curved=False)
  elif zname == 'moon':
   # 月の都：計画都城（厳格な直交・共通条坊グリッドに吸着→高い4叉路対称性！）
   if cx > 134.0: return None
   if depth >= 3 or area < 55.0: return None
   return dict(zone=zname, mode='street', orthogonal=True, grid_step=10.0,
               offset=(0.50, 0.50), jitter=0.0, snap_r=4.2, min_len=5.2, min_clear=2.2, curved=False)
  elif zname in rural_zones:
   # 幻想郷本土の自然・田園・森・山：大きな空地ポリゴンを曲線脇道で自然分割し、道の数を増やしてマス過密を解消！
   if depth >= 2 or area < 120.0 or area > 1450.0: return None
   target = rng.uniform(120.0, 195.0)
   if area < target: return None
   rmode = 'mount' if zname in ('mtn', 'san', 'valley') else 'lane'
   return dict(zone=zname, mode=rmode, orthogonal=False,
               offset=(0.36, 0.64), jitter=12.0, snap_r=3.6, min_len=7.2, min_clear=2.35, curved=True)
  return None

 # 辺探索・分割ヘルパー
 new_node_seq = [0]
 added_count = Counter()

 def find_host_road(pt_xy):
  pt = Point(pt_xy)
  best_i, best_d = -1, 1e9
  for i, r in enumerate(R):
   d = r['line'].distance(pt)
   if d < best_d:
    best_d = d; best_i = i
  return best_i if best_d < 0.22 else -1

 def edge_exists(u, v):
  for r in R:
   if (r['a'] == u and r['b'] == v) or (r['a'] == v and r['b'] == u):
    return True
  return False

 def try_split_face(poly, pol):
  u_long, u_short, L, W, center = mrr_axes(poly)
  if L < pol['min_len'] * 1.15 or W < pol['min_len'] * 0.9:
   return None
  # 複数候補を試行（角度・位置を少し変えて、障害物と鋭角を避ける）
  for attempt in range(5):
   if pol['orthogonal']:
    # 計画都市（月の都・京都）：世界座標の X/Y 軸＆共通条坊グリッドに吸着して整然たる十字路を形成！
    x0, y0, x1, y1 = poly.bounds
    if (x1 - x0) >= (y1 - y0):
     axis_cut = np.array([0.0, 1.0]); axis_along = np.array([1.0, 0.0]); span = (x1 - x0)
     c_base = np.array([(x0 + x1) * .5, (y0 + y1) * .5])
     g_val = c_base[0]
     if pol.get('grid_step') and attempt == 0:
      gs = pol['grid_step']
      snapped = round(g_val / gs) * gs
      if x0 + 2.5 < snapped < x1 - 2.5: c_base[0] = snapped
    else:
     axis_cut = np.array([1.0, 0.0]); axis_along = np.array([0.0, 1.0]); span = (y1 - y0)
     c_base = np.array([(x0 + x1) * .5, (y0 + y1) * .5])
     g_val = c_base[1]
     if pol.get('grid_step') and attempt == 0:
      gs = pol['grid_step']
      snapped = round(g_val / gs) * gs
      if y0 + 2.5 < snapped < y1 - 2.5: c_base[1] = snapped
    t_off = (rng.uniform(*pol['offset']) - 0.5) if attempt == 0 else (rng.uniform(0.38, 0.62) - 0.5)
    p_mid = c_base + axis_along * (span * t_off)
   else:
    # 有機的都市・本土：MRR 長軸を横切る（つまり周囲の幹線道路に対して自然な直交〜斜交！）
    t_off = rng.uniform(*pol['offset']) - 0.5
    ang = math.radians(rng.uniform(-pol['jitter'], pol['jitter']))
    ca, sa = math.cos(ang), math.sin(ang)
    axis_cut = np.array([u_short[0] * ca - u_short[1] * sa, u_short[0] * sa + u_short[1] * ca])
    p_mid = center + u_long * (L * t_off)

   ray = LineString([p_mid - axis_cut * (L + W + 40), p_mid + axis_cut * (L + W + 40)])
   inter = poly.intersection(ray)
   segs = []
   if inter.geom_type == 'LineString': segs = [inter]
   elif inter.geom_type == 'MultiLineString': segs = list(inter.geoms)
   if not segs: continue
   chord = max(segs, key=lambda s: s.length)
   if chord.length < pol['min_len']: continue

   pA = np.array(chord.coords[0]); pB = np.array(chord.coords[-1])
   idxA = find_host_road(pA); idxB = find_host_road(pB)
   if idxA < 0 or idxB < 0 or idxA == idxB: continue
   rA, rB = R[idxA], R[idxB]

   # 端点の解決：既存ノードに近ければスナップ、そうでなければ道路途中に新T字路（3叉路）を生成！
   def resolve_end(pt_xy, r_host, chord_dir):
    line = r_host['line']
    proj = float(line.project(Point(pt_xy)))
    d_start = proj; d_end = line.length - proj
    if d_start < pol['snap_r']:
     nid = r_host['a']
     if min_angle_at_node(nid, chord_dir, P, R) < 38.0: return None
     return ('snap', nid, np.array(P[nid]['xy']), r_host, 0.0)
    elif d_end < pol['snap_r']:
     nid = r_host['b']
     if min_angle_at_node(nid, chord_dir, P, R) < 38.0: return None
     return ('snap', nid, np.array(P[nid]['xy']), r_host, line.length)
    else:
     # T字路の入射角チェック（鋭角スラブ防止！）
     tang = tangent_at(line, proj)
     cd = chord_dir / max(float(np.linalg.norm(chord_dir)), 1e-6)
     inc_ang = math.degrees(math.acos(min(1.0, abs(float(np.dot(tang, cd))))))
     if inc_ang < 44.0: return None
     exact_pt = np.array(line.interpolate(proj).coords[0])
     return ('split', None, exact_pt, r_host, proj)

   resA = resolve_end(pA, rA, pB - pA)
   if resA is None: continue
   resB = resolve_end(pB, rB, pA - pB)
   if resB is None: continue
   if resA[0] == 'snap' and resB[0] == 'snap':
    if resA[1] == resB[1] or edge_exists(resA[1], resB[1]): continue

   qA, qB = resA[2], resB[2]
   dAB = float(np.linalg.norm(qB - qA))
   if dAB < pol['min_len']: continue

   # 新道路のジオメトリ生成（都市は直線、本土の脇道は緩やかな有機曲線！）
   if pol['curved'] and dAB > 10.5:
    n_vec = np.array([qA[1] - qB[1], qB[0] - qA[0]]) / dAB
    bend = min(2.2, dAB * 0.085) * rng.choice([-1, 1]) * rng.uniform(0.5, 1.0)
    mid_pt = qA + rng.uniform(0.40, 0.60) * (qB - qA) + n_vec * bend
    cand_line = LineString(curve([qA, mid_pt, qB]))
    if not poly.buffer(0.05).contains(cand_line):
     cand_line = LineString([qA, qB])
   else:
    cand_line = LineString([qA, qB])

   # 弦が完全にポリゴン内部にあり、他の障害物や既存道路と干渉しないか厳密チェック！
   if not poly.buffer(0.15).contains(cand_line): continue
   if cand_line.intersects(obs_lakes) or cand_line.intersects(obs_major): continue
   if pol['zone'] in rural_zones:
    if cand_line.intersects(obs_sanzu) or cand_line.intersects(obs_barrier) or cand_line.intersects(obs_cliff):
     continue
    if not raw_lands[Z[pol['zone']]['world']]['poly'].buffer(0.8).contains(cand_line):
     continue

   # 既存道路との非交差・クリアランス検証
   ok = True
   incident_ids = set()
   if resA[0] == 'snap': incident_ids.add(resA[1])
   if resB[0] == 'snap': incident_ids.add(resB[1])
   for j, r_ex in enumerate(R):
    if j == idxA or j == idxB: continue
    if r_ex['a'] in incident_ids or r_ex['b'] in incident_ids:
     # 端点で共有している辺とは端点以外で近づきすぎないか確認
     inner_sub = substring(cand_line, min(1.8, cand_line.length * .25), max(cand_line.length - 1.8, cand_line.length * .75))
     if inner_sub.length > 0.2 and inner_sub.distance(r_ex['line']) < pol['min_clear'] * 0.88:
      ok = False; break
     continue
    if cand_line.distance(r_ex['line']) < pol['min_clear']:
     ok = False; break
   if not ok: continue

   # --- コミット！辺分割＆新T字路ノード追加＆新道路追加 ---
   def commit_end(res):
    if res[0] == 'snap':
     return res[1]
    _, _, ex_pt, r_host, proj = res
    # r_host の現在のインデックスを再取得（A分割でRが書き換わっている可能性があるため）
    cur_idx = R.index(r_host)
    new_node_seq[0] += 1
    nid = f'j_{pol["zone"][:3]}_{new_node_seq[0]:03d}'
    suf = 'の横丁' if pol['zone'] in urban_zones else 'の辻'
    P[nid] = dict(id=nid, xy=[float(ex_pt[0]), float(ex_pt[1])], zone=pol['zone'],
                  kind='gain', hub=0, name=Z[pol['zone']]['name'] + suf, generated=True)
    l1 = substring(r_host['line'], 0.0, proj)
    l2 = substring(r_host['line'], proj, r_host['line'].length)
    r1 = dict(a=r_host['a'], b=nid, kind=r_host['kind'], via=[], line=l1)
    r2 = dict(a=nid, b=r_host['b'], kind=r_host['kind'], via=[], line=l2)
    R[cur_idx] = r1
    R.append(r2)
    return nid

   u_id = commit_end(resA)
   v_id = commit_end(resB)
   R.append(dict(a=u_id, b=v_id, kind=pol['mode'], via=[], line=cand_line))
   added_count[pol['zone']] += 1

   # ポリゴンを2分割して返す
   c_pts = np.array(cand_line.coords)
   d0 = c_pts[1] - c_pts[0]; d0 /= max(float(np.linalg.norm(d0)), 1e-6)
   d1 = c_pts[-1] - c_pts[-2]; d1 /= max(float(np.linalg.norm(d1)), 1e-6)
   ext_coords = np.vstack([c_pts[0] - d0 * 1.5, c_pts, c_pts[-1] + d1 * 1.5])
   try:
    parts = shp_split(poly, LineString(ext_coords))
    children = [g for g in parts.geoms if g.geom_type == 'Polygon' and g.area >= 12.0]
    if len(children) >= 2:
     return children
   except Exception:
    pass
   return []
  return None

 # BFSキューで階層的に細分化（広い面から優先的に処理）
 queue = deque(sorted([(f, 0) for f in initial_faces], key=lambda item: -item[0].area))
 while queue:
  poly, depth = queue.popleft()
  pol = face_policy(poly, depth)
  if pol is None: continue
  children = try_split_face(poly, pol)
  if children:
   for ch in children:
    queue.append((ch, depth + 1))

 # 都市工学メトリクスを集計・出力
 deg_by_zone = {z: Counter() for z in ('village', 'old', 'animal', 'outside', 'moon')}
 G_tmp = nx.Graph()
 for r in R: G_tmp.add_edge(r['a'], r['b'])
 for nid, p in P.items():
  if p['zone'] in deg_by_zone and nid in G_tmp:
   deg_by_zone[p['zone']][G_tmp.degree(nid)] += 1

 print(f'  [Urban-Eng Subdivision] added {sum(added_count.values())} roads ({dict(added_count)})', flush=True)
 print(f'  [Urban-Eng Totals] nodes={len(P)}, roads={len(R)}, total_len={sum(r["line"].length for r in R):.1f}', flush=True)
 for z, cnt in deg_by_zone.items():
  tot = sum(v for k, v in cnt.items() if k >= 3)
  t3 = cnt[3]; t4 = cnt[4]
  r3 = (100.0 * t3 / tot) if tot else 0.0
  print(f'    city={z:8s}: deg3(T)={t3:2d} ({r3:4.1f}%), deg4(+)={t4:2d}, deg5+={sum(v for k,v in cnt.items() if k>=5)}', flush=True)

def is_short_connection(r, Z, P):
 """領域間・テラス間・大断崖・大河・結界の接続エッジ判定（2〜3マスでスパッと渡れるように制限！）"""
 ua, ub = Z[P[r['a']]['zone']]['world'], Z[P[r['b']]['zone']]['world']
 if ua != ub: return True
 if r['kind'] in ('cliff', 'boat', 'cable'): return True
 if r['kind'] == 'cloud' and ({r['a'], r['b']} & {'out', 'capital', 'boundary', 'purple', 'ship', 'barrier'}):
  return True
 return False

def build_stops(Z, P, R):
 subdivide_network(Z, P, R)
 bad = inspect_roads(R, 1.70)
 if bad:
  print(f'  [Warn] close road pairs ({len(bad)}): {bad[:8]}', flush=True)

 # 接続エッジのステップ数を明示的に2〜3マスに短縮固定！
 total_steps_needed = 1200 - len(P) + len(R)
 fixed = {}
 free_idx, free_w = [], []
 conn_report = []

 for j, r in enumerate(R):
  L = r['line'].length
  if is_short_connection(r, Z, P):
   # 短い接続は2マス（中間1）、やや長い接続（聖輦船や大河など）でも最大3マス（中間2）！
   st = 2 if L <= 17.5 else 3
   fixed[j] = st
   conn_report.append((r['a'] + '-' + r['b'], r['kind'], round(L, 1), st))
  else:
   za, zb = P[r['a']]['zone'], P[r['b']]['zone']
   if 'legacyM' in (za, zb): fac = 0.55
   elif r['kind'] == 'alley': fac = 0.80
   elif r['kind'] in ('boulevard', 'street'): fac = 0.90
   elif r['kind'] == 'lane': fac = 0.92
   else: fac = 1.00
   free_idx.append(j)
   free_w.append(L * fac)

 rem_steps = total_steps_needed - sum(fixed.values())
 assert rem_steps >= len(free_idx), f'Too many roads ({len(R)}) / nodes ({len(P)}) for 1200 stops! rem={rem_steps} < free={len(free_idx)}'
 free_sizes = allocate(free_w, rem_steps, 1)
 sizes = [0] * len(R)
 for j, st in fixed.items(): sizes[j] = st
 for j, st in zip(free_idx, free_sizes): sizes[j] = int(st)

 print(f'  [Short Connections] {len(conn_report)} edges capped to 2-3 steps (max={max(c[3] for c in conn_report)}, avg_len={np.mean([c[2] for c in conn_report]):.1f})', flush=True)

 G = nx.Graph()
 for j, r in enumerate(R):
  a, b = r['a'], r['b']
  n = int(sizes[j])
  path = r['line']; seg = path.length / n
  mids = []
  for k in range(1, n):
   u = f'{a}-{b}-{k:02}'
   pt = line_samples(path.coords, [seg * k])[0]
   z = P[a if k * 2 <= n else b]['zone']
   P[u] = dict(id=u, xy=list(pt), zone=z, hub=0, kind='gain', origin=(a, b, k, n), name=Z[z]['name'] + 'の道')
   mids.append(u)
  r['stops'] = [a, *mids, b]; r['seg'] = seg
  for k, (u, v) in enumerate(zip(r['stops'], r['stops'][1:])):
   G.add_edge(u, v, road=j, step=k)

 assert len(P) == len(G) == 1200, (len(P), len(G))
 assert nx.is_biconnected(G), 'Not biconnected: ' + str(list(nx.articulation_points(G)))
 assert nx.is_planar(G), 'Graph is not planar!'
 for k, v in P.items():
  v['links'] = sorted(G[k], key=lambda a: -math.atan2(P[a]['xy'][1] - v['xy'][1], P[a]['xy'][0] - v['xy'][0]))
 return G

# =========================================================================
# 2. 連続多層大地＋大断崖・大河・結界・湖
# =========================================================================
def build_streams():
 out = []
 for land, kind, raw in RIVERS:
  p = np.array(raw)
  n = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]
  xy = curve(p[:, :2]); t = np.linspace(0, n[-1], len(xy))
  normal = np.gradient(xy, axis=0)[:, ::-1] * [-1, 1]
  normal /= np.linalg.norm(normal, axis=1)[:, None]
  out.append((land, kind, xy, normal, np.interp(t, n, p[:, 2]), np.interp(t, n, p[:, 3])))
 return out

def relief(k,x,y):
 # Low alluvial plain, wooded foothills and a deep western basin.
 if k!='continent':return {'sky_terrace':8.4,'nether_terrace':7.5,'moon_terrace':8.8}[k]
 radius=np.hypot(.88*x,y)
 apron=smooth((radius-19)/46)
 rim=apron*(5.65+1.12*np.sin(.084*x)*np.cos(.052*y))
 # The Sanzu crossing is a low pass. The old capital lies far below it.
 west=smooth((-x-81)/26)
 hell=west*smooth((64-y)/16)*smooth((y+64)/15)
 depth=-4.1-6.6*smooth((22-y)/17)
 uplift=rim*(1-west*smooth((y-46)/23))
 return uplift*(1-hell)+depth*hell-13.2*gauss(x,y,-148,66,21,16)
LAKES=[(k,x,y,rx,ry,z+relief(k,x,y),c,d) for k,x,y,rx,ry,z,c,d in LAKES]
STREAMS = build_streams()
for land,name,p,n,z,r in STREAMS:
 if name=='sanzu':continue
 z+=relief(land,*p.T)
 if name=='jade':
  # Maintain the downstream gradient through the basin.
  z[:]=np.minimum.accumulate(z)
 if name=='spring':
  z[:]=np.interp(np.arange(len(p)),[0,len(p)*.41,len(p)-1],[LAKES[1][5],8.28,LAKES[0][5]])
STREAM_TREES = [cKDTree(s[2]) for s in STREAMS]

def water_at(land, q):
 dist = np.full(len(q), 1e4); z = np.zeros(len(q))
 for j, (k, x, y, rx, ry, h, c, d) in enumerate(LAKES):
  if k != land: continue
  a, b = (q - [x, y]).T / [[rx], [ry]]
  v = (np.hypot(a, b) - wave(np.arctan2(b, a), j)) * min(rx, ry)
  z = np.where(v < dist, h, z); dist = np.minimum(dist, v)
 for j, (k, kind, p, n, h, r) in enumerate(STREAMS):
  if k != land: continue
  d, i = STREAM_TREES[j].query(q); v = d - r[i]
  z = np.where(v < dist, h[i], z); dist = np.minimum(dist, v)
 return dist, z

def surface_fn(k, w, q):
 x, y = q.T
 n = .45 * np.sin(x * .25 - y * .16) + .25 * np.cos(.22 * y + .14 * x)
 col = np.tile(rgb(w['base']), (len(x), 1)).astype(float)
 def paint(u, v, r, h, c, fac=1.35):
  nonlocal col
  col = blend(col, c, smooth(gauss(x, y, u, v, r, h) * fac + .08 * n))

 if k == 'continent':
  z = 1.2 + .28 * n
  z += 3.2 * gauss(x, y, -32, 54, 42, 24) + 6.4 * gauss(x, y, -42, 65, 26, 15) + 3.4 * gauss(x, y, -80, 58, 18, 16)
  z += 2.6 * gauss(x, y, 84, 8, 16, 28) + 1.8 * gauss(x, y, 72, -46, 18, 16)
  vr = np.maximum(np.abs(x) / 22.5, np.abs(y) / 18.0)
  z = 1.15 + (z - 1.15) * smooth((vr - 0.85) / 0.25)

  old_mask = smooth((-92.0 - x) / 10.0) * smooth((13.0 - y) / 8.0) * smooth((y + 56.0) / 10.0)
  z = z * (1 - old_mask) + (-4.3 + .22 * n) * old_mask

  anim_mask = smooth((-98.0 - x) / 10.0) * smooth((y - 11.0) / 8.0) * smooth((72.0 - y) / 9.0)
  z = z * (1 - anim_mask) + (-1.3 + .18 * n) * anim_mask

  hig_mask = smooth((-116.0 - x) / 12.0) * smooth((y - 70.0) / 10.0)
  z = z * (1 - hig_mask) + (2.2 + .25 * n) * hig_mask

  out_mask = smooth((x - 102.0) / 6.0) * smooth((y + 46.0) / 10.0)
  z = z * (1 - out_mask) + (1.25 + .08 * n) * out_mask

  south_mask = smooth((-60.0 - y) / 9.0)
  z = z * (1 - south_mask) + (0.6 + .20 * n) * south_mask

  paint(0, 0, 26, 22, 'e5c488', 2.0)
  paint(56, 6, 36, 20, 'e0ad6e')
  paint(12, 48, 30, 20, '498d72', 2.1)
  paint(62, 46, 26, 18, 'de978e')
  paint(-48, 22, 30, 22, '85b5bc', 1.8)
  paint(-45, 56, 34, 22, 'd98548', 1.9)
  paint(-80, 54, 18, 20, 'c45e39', 1.9)
  paint(42,-40,31,25,'236455',2.25)
  paint(36,-31,18,20,'19534c',1.6)
  paint(4, -50, 32, 15, 'f2bc46', 2.0)
  paint(-32, -32, 22, 16, 'c9aa8b')
  paint(-72, -10, 20, 16, 'c47e4e')
  col = blend(col, '9c5142', old_mask * 0.95)
  paint(-130, -34, 24, 16, '4a2b3b', 1.8)
  col = blend(col, '4f5666', anim_mask * 0.92)
  paint(-144, 62, 16, 14, '9c4239', 1.7)
  col = blend(col, 'df8a60', hig_mask * 0.92)
  col = blend(col, '9db0a8', out_mask * 0.95)
  paint(128, 34, 22, 16, 'a8ba98', 1.4)
  paint(-130, -76, 26, 20, '6d4b82', 2.1)
  paint(-66, -92, 28, 12, '947ba1', 1.8)
  paint(4,-87,29,20,'241531',2.1)
  paint(56, -90, 26, 16, '6b6ca8', 2.0)
  col = blend(col, 'ece5d5', smooth((z - 8.2) / 1.8))

 elif k == 'sky_terrace':
  z = w['h'] + 1.1 + .35 * n + 1.4 * gauss(x, y, -38, 96, 24, 14)
  paint(-66, 94, 22, 14, '98c7b0'); paint(-16,92,29,18,'454d94',1.85); paint(34, 92, 30, 16, '9db8d4', 1.8)
 elif k == 'nether_terrace':
  z = w['h'] + 1.1 + .30 * n + 2.4 * gauss(x, y, 132, 86, 22, 14)
  paint(114, 84, 30, 18, 'f5a5b5'); paint(140, 74, 18, 18, 'fff0dc')
 elif k == 'moon_terrace':
  z = w['h'] + 1.0 + .18 * n
  paint(120, -78, 28, 22, 'b4d2de'); paint(142, -56, 16, 12, '8dbf94')

 z+=relief(k,x,y)
 wd, wh = water_at(k, q)
 f = smooth((2.4 - wd) / 2.4)
 z = z * (1 - f) + f * (wh - .06 + np.clip(wd, -1, 2.4) * .25)
 return z, np.clip(col * (1 + .04 * n)[:, None], 0, 255)

def sample_line(q, step):
 return line_samples(q.coords, np.linspace(0, q.length, max(2, math.ceil(q.length / step)), endpoint=not q.is_closed))

def build_lands(Z, P, R):
 D = read_raw_lands()
 road_pts = []
 for r in R:
  ua, ub = Z[P[r['a']]['zone']]['world'], Z[P[r['b']]['zone']]['world']
  r['land'] = ua if ua == ub else None
  r['bridge'] = (ua != ub) or r['kind'] in ('boat', 'cable')
  road_pts.append(sample_line(r['line'], .4))
 for k, w in D.items():
  pads = [Point(p['xy']).buffer(3.0) for p in P.values() if 'origin' not in p and Z[p['zone']]['world'] == k]
  pads += [r['line'].buffer(2.0) for r in R if r['land'] == k and not r['bridge']]
  w['poly'] = unary_union([w['poly'], *pads]).buffer(1.8).buffer(-1.8).simplify(.35)
  prepare(w['poly'])
 return D, cKDTree(np.vstack(road_pts))

class Ground:
 def __init__(self, D, g):
  self.D = D; self.rng = np.random.default_rng(303)
  for k, w in D.items():
   g.group('Land / ' + k)
   w['components'] = []
   polys = [w['poly']] if w['poly'].geom_type == 'Polygon' else list(w['poly'].geoms)
   for poly in polys:
    if poly.area < 15: continue
    self.mesh_land(k, w, poly, g)
 def mesh_land(self, k, w, poly, g):
  u, v, a, b = poly.bounds
  pitch = 2.05 if k == 'continent' else 2.2
  x, y = np.meshgrid(np.arange(u, a, pitch), np.arange(v, b, pitch * .866))
  x[1::2] += pitch * .49
  xy = np.array([x.ravel(), y.ravel()]).T
  xy += self.rng.uniform(-.22, .22, xy.shape) * pitch
  xy = xy[contains_xy(poly.buffer(-.5), *xy.T)]
  edge = sample_line(poly.exterior, 1.8); ne = len(edge)
  extra = []
  if k == 'continent':
   gx, gy = np.meshgrid(np.arange(-106, -86, 1.5), np.arange(-56, 68, 2.2))
   cliff_pts = np.column_stack([gx.ravel(), gy.ravel()])
   extra.append(cliff_pts[contains_xy(poly.buffer(-.3), *cliff_pts.T)])
  for j, (reg, xx, yy, rx, ry, _, _, _) in enumerate(LAKES):
   if k != reg: continue
   ang = np.arange(56) * tau / 56
   for fac in [.9, 1.04]: extra.append(np.column_stack([xx + np.cos(ang) * wave(ang, j) * rx * fac, yy + np.sin(ang) * wave(ang, j) * ry * fac]))
  for reg, _, xy0, normal, _, radii in STREAMS:
   if reg != k: continue
   for m in [-1.15, 0, 1.15]: extra.append(xy0 + normal * (m * radii[:, None]))
  if extra:
   ex = np.vstack(extra)
   xy = np.vstack([xy, ex[contains_xy(poly.buffer(-.25), *ex.T)]])
  cloud = np.vstack([edge, xy])
  tri = Delaunay(cloud); idx = tri.simplices
  mp = Polygon(edge).buffer(0); prepare(mp)
  idx = idx[contains_xy(mp, *cloud[idx].mean(axis=1).T)]
  z, col = surface_fn(k, w, cloud)
  xyz = np.column_stack([cloud, z])
  colors = col[idx].mean(axis=1) * self.rng.uniform(.975, 1.022, (len(idx), 1))
  g.batch(xyz[idx], np.clip(colors, 0, 255))
  loop = xyz[:ne, :]
  if not Polygon(edge).exterior.is_ccw: loop = loop[::-1]
  w.setdefault('seams',[]).append(loop)
  prev = loop.copy()
  bot_z = min(float(xyz[:, 2].min()) - 1.8, w['h'] - 5.2)
  for drop, c in [(0.35, 'fae1a8'), (1.4, w['side'])]:
   cur = loop.copy(); cur[:, 2] -= drop
   g.rim(cur, prev, c); prev = cur
  cur = loop.copy(); cur[:, 2] = bot_z
  g.rim(cur, prev, w['foot']); prev = cur
  bot = mapbox_earcut.triangulate_float64(prev[:, :2].copy(), np.array([len(prev)], np.uint32)).reshape(-1, 3)
  g.batch(prev[bot[:, ::-1]], np.tile(rgb(w['foot']), (len(bot), 1)))
  w['components'].append((mp, LinearNDInterpolator(tri, z)))
 def at(self, k, p):
  u = np.asarray(p).reshape(-1, 2)
  o = np.full(len(u), np.nan)
  for poly, it in self.D[k]['components']:
   m = contains_xy(poly, *u.T)
   if m.any(): o[m] = it(u[m])
  return o
 def all(self, p):
  r = np.full(len(p), np.nan)
  for k in self.D: r = np.fmax(r, self.at(k, p))
  return r
 def height(self, k, x, y):
  z = self.at(k, [[x, y]])[0]
  if np.isnan(z): return float(surface_fn(k, self.D[k], np.array([[x, y]]))[0][0])
  return float(z)

def build_waters(g, U):
 g.group('Water & Boundary', 'water')
 for j, (k, x, y, rx, ry, h, c, d) in enumerate(LAKES):
  n = 48; th = np.arange(n) * tau / n
  pts = np.stack([np.cos(th) * rx, np.sin(th) * ry], axis=1) * wave(th, j)[:, None]
  outer = [(x + a, y + b, h) for a, b in pts]
  inner = [(x + a * .55, y + b * .55, h + .01) for a, b in pts]
  g.folded(inner, (x, y, h + .02), [d])
  g.rim(outer, inner, c)
 for k, kind, xy, n, h, rad in STREAMS:
  if kind=='sanzu':
   from terrain import ferry
   ferry(g,U,k,xy,n,h,rad)
   continue
  valid = np.where(np.isfinite(U.at(k, xy)))[0]
  if len(valid) < 2: continue
  s = slice(valid[0], valid[-1] + 1)
  xy, n, h, rad = xy[s], n[s], h[s], rad[s]
  col = 'f5d576' if kind == 'barrier' else '79c7c4' if kind == 'sanzu' else '4ab5b8'
  L = np.c_[xy + n * rad[:, None], h + .04]
  R0 = np.c_[xy - n * rad[:, None], h + .04]
  for i in range(1, len(L)):
   g.quad(L[i - 1], L[i], R0[i], R0[i - 1], col)

# =========================================================================
# 3. 道の立体化（4階層の明確な幅・色差！）＋模様なし1,200マス
# =========================================================================
def build_roads_and_stops(g, U, P, R):
 T, buckets, K = [], [], {}
 for r in R:
  z = r['line']; n = len(r['stops']) - 1; q = max(5, int(np.ceil(r['seg'] / .55)))
  xy = line_samples(z.coords, np.linspace(0, z.length, n * q + 1))
  a = np.gradient(xy, axis=0)[:, ::-1] * [-1, 1]
  a /= np.linalg.norm(a, axis=1)[:, None]
  r.update(q=q, xy=xy, normal=a)
  T.append(np.vstack([xy, xy + .65 * a, xy - .65 * a])); buckets.append(3 * len(xy))
 A = np.vstack(T); h = U.all(A)
 for k in ('continent', 'moon_terrace'):
  wd, wh = water_at(k, A)
  h = np.where(wd < .2, np.fmax(h, wh + .15), h)
 h = np.split(h, np.cumsum(buckets)[:-1])
 for r, zz in zip(R, h):
  q = r['q']; N = len(r['xy'])
  zn = np.fmax.reduce(zz.reshape(3, N)); valid = np.isfinite(zn)
  assert valid[0] and valid[-1], (r['a'], r['b'])
  zbase = np.interp(np.arange(N), np.where(valid)[0], zn[valid])
  if r['bridge']:
   c = np.sin(np.linspace(0, pi, N))
   zbase = np.maximum(zbase, np.linspace(zbase[0], zbase[-1], N) + c * min(1.2, .065 * r['line'].length))
  r['zz'] = np.maximum(gaussian_filter1d(zbase, 1.25), zbase) + .16
  for i, u in enumerate(r['stops']):
   K[u] = max(K.get(u, -100), float(r['zz'][max(0, i * q - 2):i * q + 3].max()))
 for _ in range(5):
  for r in R:
   z = r['zz']; q = r['q']
   z[::q] = [K[u] for u in r['stops']]
   s = .58 * r['seg'] / q
   for i in range(1, len(z)): z[i] = max(z[i], z[i - 1] - s)
   for i in range(len(z) - 2, -1, -1): z[i] = max(z[i], z[i + 1] - s)
   for i, u in enumerate(r['stops']): K[u] = max(K[u], float(z[i * q]))
 for u, p in P.items(): p['z'] = K[u]
 for r in R:
  z = r['zz']; q = r['q']; z[::q] = [K[u] for u in r['stops']]
  r['path'] = np.c_[r['xy'], z]

 g.group('Roads / typed hierarchy', 'road')
 STYLE = {
  # 1次幹線（大通り・大斜坑・新幹線）
  'boulevard': (0.72, 'f6e7c6', '8f5d34', '633e27'),
  'cliff':     (0.62, 'cc8f6e', '5c302b', '401f20'),
  'rail':      (0.58, 'cad8dc', '3c5266', '2b3a4a'),
  # 2次幹線（都市の街路・本土の街道）
  'street':    (0.46, 'edd9ae', '9e7046', '754e35'),
  'road':      (0.45, 'f5da9f', 'ad723b', '804f32'),
  # 3次細街路＆田園脇道（幅と色を明確に落とし、道路の階層差を一目で読めるように！）
  'alley':     (0.30, 'dec9a2', '967558', '735843'),
  'lane':      (0.32, 'e3ca94', '9c6f46', '785338'),
  'mount':     (0.34, 'd9b47e', '875635', '66412e'),
  # 特殊接続（雲路・渡し・索道）
  'cloud':     (0.54, 'fff2d6', 'd4a259', '9e744a'),
  'boat':      (0.44, 'a2e5ea', '4291a3', '2a6373'),
  'cable':     (0.34, 'f0b060', 'a33e2b', '6e2a23'),
 }
 for r in R:
  w, top, ink, side = STYLE.get(r['kind'], STYLE['road'])
  w={'boulevard':.208,'rail':.183,'cliff':.165,'cloud':.16,'boat':.141,'street':.149,'road':.145,'mount':.132,'alley':.111,'lane':.114,'cable':.134}.get(r['kind'],.143)
  p, n, z = r['xy'], r['normal'], r['zz']
  def edge(off, dz): return np.c_[p + n * off, z + dz]
  L, B = edge(w, 0), edge(-w, 0)
  L2, B2 = edge(w - .032, .016), edge(.032 - w, .016)
  A, C = edge(w, -.45), edge(-w, -.45)
  for i in range(1, len(p)):
   x = i - 1
   g.quad(A[x], L[x], L[i], A[i], side); g.quad(B[x], C[x], C[i], B[i], side)
   g.quad(L[x], L2[x], L2[i], L[i], ink); g.quad(B2[x], B[x], B[i], B2[i], ink)
   g.quad(L2[x], B2[x], B2[i], L2[i], top)
   if r['kind'] == 'rail':
    for sn in (-1, 1):
     g.rod((*(p[x] + n[x] * sn * .095), z[x] + .05), (*(p[i] + n[i] * sn * .095), z[i] +  .04), .018, '29445c', 4, cap=False)

 g.group('Stops / 1200 clean', 'token')
 for i, p in P.items():
  x, y = p['xy']; z = p['z'] + .06
  kind = p['kind']
  if i == 'start':
   g.cyl(x, y, z - .3, 3.1, .38, 'a86534', 28, bot=False, top='fff1c1')
   g.cyl(x, y, z + .08, 2.5, .08, 'd07e46', 28, top='ebbd7b')
   continue
  r_m, segs, ang, side_c, top_c = {
   'property': (.90, 4, pi / 4, 'cf771b', 'f8c84b'),
   'event':    (.86, 4, 0,      'a83227', 'e8523d'),
   'gain':     (.623, 12, 0,     '236372', '48aca7'),
  }[kind]
  if p['hub']: r_m, segs, ang, side_c, top_c = 1.20, 8, pi / 8, '8d2c3f', 'be2f37'
  g.cyl(x, y, z - .35, r_m, .35, '5c3532', segs, ang=ang, top=False)
  g.cyl(x, y, z, r_m, .07, 'ffdf82' if p['hub'] else 'fff4d4', segs, ang=ang)
  g.cyl(x, y, z + .07, r_m * .83, .06, side_c, segs, ang=ang, top=top_c)

# =========================================================================
# 4. Street frontage and integrated sites

def make():
 T = now()
 Z, P, R, _ = load_graph()
 G = build_stops(Z, P, R)
 from guide import restore
 restore(P)
 pts = np.array([p['xy'] for p in P.values()])
 nn = cKDTree(pts).query(pts, k=2)[0][:, 1]
 dmin = float(nn.min()); dmed = float(np.median(nn))
 dists = nx.single_source_shortest_path_length(G, 'start')
 seg_lens = [r['seg'] for r in R]
 print(f'[{now()-T:.2f}s] graph 1200 stops, {G.size()} edges, biconnected={nx.is_biconnected(G)}, planar={nx.is_planar(G)}', flush=True)
 print(f'  spacing: min={dmin:.3f}, median={dmed:.3f}, avg_step_len={np.mean(seg_lens):.2f} | diameter={nx.diameter(G, usebounds=True)}, max_from_start={max(dists.values())}', flush=True)
 print('  hubs:', {P[k]['name']: dists[k] for k in P if P[k]['hub']}, flush=True)

 D, road_tree = build_lands(Z, P, R)
 g = Sheet()
 U = Ground(D, g)
 build_waters(g, U)
 build_roads_and_stops(g, U, P, R)
 from districts import sites
 plots=sites(g,U,Z,P,road_tree,MAJOR,water_at,R)
 from city import build_city
 from terrain import amenities
 reserved=amenities(g,U,Z,P,R,road_tree,plots,water_at)
 occupied=build_city(g,U,Z,P,R,plots,road_tree,water_at,reserved)
 from outings import mountains
 occupied=mountains(g,U,Z,P,road_tree,occupied,water_at)
 from waterways import waterworks,side_streets,verges
 verges(g,U,Z,P,road_tree)
 occupied=waterworks(g,U,P,R,road_tree,occupied,STREAMS)
 occupied=side_streets(g,U,P,R,road_tree,occupied)
 from scenery import landscape
 landscape(g,U,Z,P,R,road_tree,occupied,water_at)
 from ranges import surround
 boundary=surround(g,U,P,R)
 meta = g.glb(DATA / 'Gensokyo.glb')
 from shade import bake
 if '--draft' not in sys.argv:bake(DATA / 'Gensokyo.glb',24)
 ids = list(P); idx = {k: i for i, k in enumerate(ids)}
 nodes = []
 for k, p in P.items():
  x, y = p['xy']; z = p['z']
  nd = dict(id=k, name=p['name'], zone=p['zone'], kind=p['kind'],
            xyz=[round(float(a), 4) for a in (x, z + .205, -y)],
            links=[idx[a] for a in p['links']])
  for fk in ('hub', 'model', 'ref', 'cite', 'note', 'aliases', 'origin', 'anchor','source','guideId','inside','approach','yaw','gate'):
   if p.get(fk): nd[fk] = p[fk]
  nodes.append(nd)
 routes = []
 for r in R:
  pts3 = r['path'][:, [0, 2, 1]].copy(); pts3[:, 2] *= -1; pts3[:, 1] += .205
  routes.append(dict(kind=r['kind'], crossing=r['bridge'], nodes=[idx[k] for k in r['stops']], stride=r['q'], path=np.round(pts3, 4).tolist()))
 outlines = [dict(id=k, color='#' + w['base'], rings=[np.round(np.array(w['poly'].exterior.coords) * [1, -1], 2).tolist()]) for k, w in U.D.items() if w['poly'].geom_type == 'Polygon']
 spawns = [[round(x * 2.3, 4), round(float(P['start']['z']) + .25, 4), round(-y * 2.3, 4)] for x, y in circle(8, -3 * pi / 8)]
 data = dict(title='幻想郷大絵図 v3.6 峰と参道', version=3, start=0, spawns=spawns,
             zones=list(Z.values()), nodes=nodes, roads=routes, outlines=outlines, geometry=meta,boundary=boundary)
 baseline=json.loads((ROOT/'inputs/roads_v32.json').read_text(encoding='utf8'))
 for f in ('outlines','spawns','zones'):assert data[f]==baseline[f],f
 assert len(nodes)==1200
 for a,b in zip(nodes,baseline['nodes']):
  assert a['xyz'][::2]==b['xyz'][::2]
  for f in ('id','links','hub'):assert a.get(f)==b.get(f),(a['id'],f)
 (DATA / 'map.json').write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
 print(f'[{now()-T:.2f}s] done! triangles={meta["triangles"]}, meshes={meta["meshes"]}', flush=True)

if __name__ == '__main__':
 make()
