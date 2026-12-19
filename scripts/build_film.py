"""Join the AI video clips into one seamless 30 fps take (motion-interpolated).

Each clip ends on the exact keyframe the next one starts from, so joins are
same-frame joins with a 0.2 s blend to hide tiny colour drift.
Push-ins into a board ease out (decelerate) into the hover; moves leaving a
board ease in (accelerate). Hovers are trimmed to reading length.
Run: python3 -I scripts/build_film.py   (DRAFT=1 for a quick, less smooth preview)
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, 'assets', 'clips')
W = os.path.join(C, 'work')
os.makedirs(W, exist_ok=True)

X = 0.2      # blend at each join
T = 1.0      # seconds of source motion that get eased
MI96 = 'minterpolate=fps=240:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1'

# clips come from invite.config.json; mode: plain | out (ease into a stop) | in (ease out of a stop) | hover
CFG = json.load(open(os.path.join(ROOT, 'invite.config.json'), encoding='utf-8'))
SEQ = [(c['name'], c['mode'], c.get('keep')) for c in CFG['clips']]

ENC = ['-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-pix_fmt', 'yuv420p']
NORM = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=24'
MI30 = 'minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1'
DRAFT = bool(os.environ.get('DRAFT'))   # quick preview: repeat frames instead of motion interpolation
if DRAFT:
    MI96, MI30 = 'fps=240', 'fps=30'


def run(args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + args, check=True)


def dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]).decode())


def concat2(a, b, out):
    run(['-i', a, '-i', b, '-filter_complex', '[0:v][1:v]concat=n=2:v=1:a=0'] + ENC + [out])


def prep(name, mode, keep):
    src = os.path.join(C, name + '.mp4')
    out = os.path.join(W, name + '-r.mp4')
    tag = out + '.key'
    key = f'{DRAFT}|{mode}|{keep}|{T}|{os.path.getmtime(src)}'
    if os.path.exists(out) and os.path.exists(tag) and open(tag).read() == key:
        return out  # unchanged since last build
    n = os.path.join(W, name + '-n.mp4')
    run(['-i', src, '-vf', NORM] + ENC + [n])
    L = dur(n)
    out = os.path.join(W, name + '-r.mp4')
    if mode in ('plain',):
        run(['-i', n, '-vf', MI30] + ENC + [out])
    elif mode == 'hover':
        run(['-i', n, '-vf', f'trim=0:{keep},setpts=PTS-STARTPTS,{MI30}'] + ENC + [out])
    elif mode == 'out':
        # one continuous remap: speed stays 1x, then eases to a stop over the last T s (output gains T s)
        e = (f"floor((if(lt(T\\,{L - T})\\,T\\,{L + T}-2*sqrt({T}*max(0\\,{L}-T))))/TB+0.5)")
        run(['-i', n, '-vf', f"{MI96},setpts='{e}',fps=30"] + ENC + [out])
    elif mode == 'in':
        # one continuous remap: starts from rest, reaches 1x after T s of source (output gains T s)
        e = (f"floor((if(lt(T\\,{T})\\,2*sqrt({T}*T)\\,T+{T}))/TB+0.5)")
        run(['-i', n, '-vf', f"{MI96},setpts='{e}',fps=30"] + ENC + [out])
    open(tag, 'w').write(key)
    return out


from concurrent.futures import ThreadPoolExecutor
ONLY = [x for x in os.environ.get('ONLY', '').split(',') if x]
if ONLY:  # prep just these clips (cache warm-up), no join
    with ThreadPoolExecutor(max_workers=8) as ex:
        print(list(ex.map(lambda q: prep(*q), [q for q in SEQ if q[0] in ONLY])))
    raise SystemExit
with ThreadPoolExecutor(max_workers=8) as ex:
    parts = list(ex.map(lambda q: prep(*q), SEQ))
D_ = [dur(p) for p in parts]
inputs = []
for p in parts:
    inputs += ['-i', p]
fc, prev, t, starts = '', '[0:v]', D_[0], [0.0]
for i in range(1, len(parts)):
    off = t - X
    starts.append(off)
    fc += f'{prev}[{i}:v]xfade=transition=fade:duration={X}:offset={off:.3f}[v{i}];'
    prev, t = f'[v{i}]', off + D_[i]
film = os.path.join(C, 'film.mp4')
run(inputs + ['-filter_complex', fc.rstrip(';'), '-map', prev, '-c:v', 'libx264', '-crf', '12', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', film])
tl = {s[0]: [round(a, 2), round(a + d, 2)] for s, a, d in zip(SEQ, starts, D_)}
tl['total'] = round(t, 3)
json.dump(tl, open(os.path.join(C, 'timeline.json'), 'w'), indent=1)
print(json.dumps(tl))
