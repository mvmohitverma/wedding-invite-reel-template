// Write index.html and compositions/ from invite.config.json, templates/ and the timeline that build_film.py saved.
import fs from 'node:fs';
const root = new URL('../', import.meta.url);
const read = p => fs.readFileSync(new URL(p, root), 'utf8');
const cfg = JSON.parse(read('invite.config.json'));
if (!fs.existsSync(new URL('assets/clips/timeline.json', root))) { console.error('No timeline yet. Run "npm run film" first.'); process.exit(1); }
const timeline = JSON.parse(read('assets/clips/timeline.json'));
const total = timeline.total;
fs.mkdirSync(new URL('compositions/', root), { recursive: true });

const values = { ...cfg.text, logo: cfg.logo };
const round = n => +n.toFixed(3);
const layers = Object.entries(cfg.overlays).map(([id, o], i) => {
  const html = read(`templates/${id}.html`).replace(/\{\{(\w+)\}\}/g, (_, k) => { if (!(k in values)) throw new Error(`templates/${id}.html needs text.${k}`); return values[k]; });
  fs.writeFileSync(new URL(`compositions/${id}.html`, root), html);
  if (o.fromEnd === undefined && !timeline[o.clip]) throw new Error(`overlay ${id}: no clip called ${o.clip}`);
  const start = round(o.fromEnd !== undefined ? total - o.fromEnd : timeline[o.clip][0] + o.offset);
  return `      <div id="${id}" data-composition-id="${id}" data-composition-src="compositions/${id}.html" data-start="${start}" data-duration="${o.duration}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:${i + 2}"></div>`;
});
const audio = [];
if (cfg.music.src) audio.push(`      <audio id="music" class="clip" src="${cfg.music.src}" data-start="0" data-duration="${total}" data-track-index="10" data-volume="${cfg.music.volume}"></audio>`);
cfg.sfx.forEach((s, i) => audio.push(`      <audio id="sfx-${i}" class="clip" src="${s.src}" data-start="${s.start}" data-duration="${s.duration}" data-track-index="${11 + i}" data-volume="${s.volume}"></audio>`));

fs.writeFileSync(new URL('index.html', root), `<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>${cfg.title}</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #2A140A; }
      #root { position: relative; width: 100%; height: 100%; }
      #film { position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="${total}" data-width="1080" data-height="1920">
      <video id="film" class="clip" src="assets/clips/film.mp4" data-start="0" data-duration="${total}" data-track-index="0" muted playsinline style="z-index:0"></video>
${[...layers, ...audio].join('\n')}
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
`);
console.log(`wrote index.html (${total} s) and ${layers.length} overlays`);
