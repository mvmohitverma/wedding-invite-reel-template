// Copy the fonts (SIL Open Font License) out of node_modules into assets/fonts, under the names the overlays use.
import fs from 'node:fs';
const out = new URL('../assets/fonts/', import.meta.url);
fs.mkdirSync(out, { recursive: true });
const FONTS = {
  'great-vibes-latin-400-normal.woff2': 'great-vibes/files/great-vibes-latin-400-normal.woff2',
  'cormorant-garamond-latin-600-normal.woff2': 'cormorant-garamond/files/cormorant-garamond-latin-600-normal.woff2',
  'cormorant-garamond-latin-400-italic.woff2': 'cormorant-garamond/files/cormorant-garamond-latin-400-italic.woff2',
  'manrope-latin-500-normal.woff2': 'manrope/files/manrope-latin-500-normal.woff2',
  'manrope-latin-600-normal.woff2': 'manrope/files/manrope-latin-600-normal.woff2',
  'tiro-devanagari-hindi-400.woff2': 'tiro-devanagari-hindi/files/tiro-devanagari-hindi-devanagari-400-normal.woff2',
};
for (const [name, from] of Object.entries(FONTS)) fs.copyFileSync(new URL('../node_modules/@fontsource/' + from, import.meta.url), new URL(name, out));
console.log(`copied ${Object.keys(FONTS).length} fonts to assets/fonts`);
