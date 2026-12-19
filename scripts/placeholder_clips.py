"""Make stand-in clips (plain moving gradients) for every clip in invite.config.json that does not exist yet,
so the whole pipeline can be tried before any real footage is ready. Real clips are never overwritten.
Run: python3 -I scripts/placeholder_clips.py
"""
import json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, 'assets', 'clips')
os.makedirs(C, exist_ok=True)
CFG = json.load(open(os.path.join(ROOT, 'invite.config.json'), encoding='utf-8'))
PAIRS = [('0xE9C9B1', '0x8A1631'), ('0x9CC4E4', '0xF6DDB5'), ('0xF3C64B', '0xC77A16'), ('0x4C7A4B', '0xD8C27A'), ('0xD9778A', '0x7E1426'), ('0x101A3A', '0x50407A')]
for i, c in enumerate(CFG['clips']):
    out = os.path.join(C, c['name'] + '.mp4')
    if os.path.exists(out):
        continue
    a, b = PAIRS[(i // 3) % len(PAIRS)]
    seconds = 10 if c['name'] in ('00-card-push', '02-gate-move') else 5.04
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'gradients=s=1080x1920:r=24:d={seconds}:c0={a}:c1={b}:speed=0.01:seed={i}', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', out], check=True)
    print('made', os.path.relpath(out, ROOT))
