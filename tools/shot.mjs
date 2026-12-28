// node tools/shot.mjs "viewer.html?pack=player&a=keeper" out.png [w h dpr]   (needs: npx vite --port 5173)
import { createRequire } from 'node:module';
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [, , url, out, w = 1200, h = 400, dpr = 1] = process.argv;
const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +dpr }); let bad = 0;
p.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text())) { console.log(m.type(), m.text().slice(0, 600)); if (m.type() === 'error') bad = 1; } }); p.on('pageerror', (e) => { console.log('PAGEERROR', e.message.slice(0, 600)); bad = 1; });
await p.goto('http://localhost:5173/' + url); await p.waitForFunction(() => document.title === 'ready', null, { timeout: 60000 }).catch(() => { console.log('TIMEOUT waiting for ready'); bad = 1; });
await p.screenshot({ path: out }); await b.close(); process.exit(bad);
