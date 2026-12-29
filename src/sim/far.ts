// The other side of the bay: a lamp a night, each to a house of your choosing, for as long as there are dark ones. Nothing over there minds waiting.
import type { Save } from './state'; import { spend } from './state'; import { FAR, FAR_LETTER, TEW } from '../content/far';
export const FAR_N = FAR.length;
/** they have to ask first */
export const farOpen = (s: Save) => s.read.includes(FAR_LETTER) || Object.keys(s.far).length > 0; export const farCount = (s: Save) => Object.keys(s.far).length;
export const farCost = (s: Save) => 240 + 20 * farCount(s); export const farToday = (s: Save) => Object.values(s.far).includes(s.day);
/** one a night: Bram only has the one pair of arms */
export const canSend = (s: Save, i: number) => farOpen(s) && s.far[i] === undefined && !farToday(s) && s.glass >= farCost(s);
export function sendLamp(s: Save, i: number): boolean { if (!canSend(s, i) || !spend(s, farCost(s))) return false; s.far[i] = s.day; (s.recent ??= []).push({ d: s.day, k: 'far:' + i }); s.today.news.push('far:' + i); if (farCount(s) >= FAR_N) { s.flags.farDone = s.day; s.finds.farPicture = 1; } return true; }
/** what you can see in a lit window tonight: the note the first time, and after that something else every few days */
export function farLook(s: Save, i: number): string { const f = FAR[i], since = s.day - (s.far[i] ?? s.day); return since <= 0 ? f.note : f.later[Math.floor(since / 3) % f.later.length]; }

// ------------------------------------------------------------ Miss Lavender Tew, who paints
export const TEW_AT = FAR.findIndex((f) => f.who.includes('Tew')), PAINT = 300; export const tewIn = (s: Save) => s.far[TEW_AT] !== undefined;
/** her picture of a page of the diary lives beside its photograph */
export const paintPhoto = (day: number) => 7e6 + day; export const dayOfPaint = (k: number) => (k >= 7e6 ? k - 7e6 : k);
/** one at a time, from any page with a photograph; it comes over with the first post */
export const canPaint = (s: Save, day: number) => tewIn(s) && s.tew.ask === null && s.tew.got[day] === undefined && s.glass >= PAINT;
export function askPaint(s: Save, day: number): boolean { if (!canPaint(s, day) || !spend(s, PAINT)) return false; s.tew.ask = day; s.tew.on = s.day; s.today.news.push('tew'); return true; }
/** a page she has finished with, if it is a new morning. The title is hers, and she does not use one twice until she has used them all */
export function paintDue(s: Save): number | null { return s.tew.ask !== null && s.tew.on < s.day ? s.tew.ask : null; }
export function paintDone(s: Save, w: string): { t: string; n: string; key: number } { const day = s.tew.ask!, i = Object.keys(s.tew.got).length % TEW.length; s.tew.ask = null; s.tew.got[day] = i; const q = TEW[i], f = (x: string) => x.replaceAll('{w}', w); return { t: f(q.t), n: f(q.n), key: paintPhoto(day) }; }
export const paintName = (s: Save, day: number, w: string) => (s.tew.got[day] === undefined ? '' : TEW[s.tew.got[day] % TEW.length].t.replaceAll('{w}', w));
