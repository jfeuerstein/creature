// One name for every sound we can make: "i/nylon/60", "s/pop/2", "l/pink", "r/room".
import { Inst, Rendered, renderInst } from './instruments';
import { impulse, renderFoley, renderLoop } from './foley';
export function renderKey(key: string, sr: number): Rendered {
  const [k, a, b] = key.split('/'); if (k === 'i') return renderInst(a as Inst, +b, sr); if (k === 's') return renderFoley(a, +b, sr); if (k === 'l') return renderLoop(a, sr); return { ch: impulse(a as 'room' | 'hall', sr), sr };
}
