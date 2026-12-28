// Words for the long run: the order book, ordinary days on the old street, postcards from the mainland, Quill's questions, and the twelve dates of the year.
/** name, line in the order book, who takes to it, what they say or do there */
export const WORK_TEXT: Record<string, [name: string, note: string, who: string, line: string]> = {};
/** three colors for each roof, in Hobb's words */
export const PAINT_TEXT: Record<string, [string, string, string]> = {};
/** 24 rooms again, on days with nothing new to open: two things that live there now, and what the room was like on an ordinary day */
export const ORDINARY: [string, string, string][] = [];
/** postcards that ask for a pot. The color is added by the game, so it is never named here */
export interface Order { from: string; n: number; shape: 'bowl' | 'cup' | 'jar' | 'vase' | 'bottle' | 'dish'; ask: string; thanks: string } export const ORDERS: Order[] = []; export const FROM: Record<string, string> = {};
/** Dr. Quill's question of the week */
export const STUDY: { ask: string[]; again: string[]; ready: string[]; right: string[]; wrong: string[] } = { ask: [], again: [], ready: [], right: [], wrong: [] };
/** dates everybody keeps. name, the chalk line on the board, what is said in the morning, and the small thing you carry home */
export const OCC_TEXT: Record<string, { name: string; board: string; morning: string; keep: [name: string, note: string] }> = {};
/** more of what turns up in a bundle and is no use to anybody */
export const JOKES: string[] = [];
