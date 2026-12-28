// Renders sounds off the main thread, so no frame is dropped while the band tunes up.
import { renderKey } from './render';
const port = self as unknown as { onmessage: (e: MessageEvent<{ key: string; sr: number }>) => void; postMessage(m: unknown, t: Transferable[]): void };
port.onmessage = (e) => { const { key, sr } = e.data; try { const r = renderKey(key, sr); port.postMessage({ key, r }, r.ch.map((c) => c.buffer as ArrayBuffer)); } catch (err) { port.postMessage({ key, err: String(err) }, []); } };
