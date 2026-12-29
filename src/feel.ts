// Every number that decides how the game feels in the hand. The tuning sheet (tap the version number in Settings five times) edits these on the phone.
export const FEEL = {
  walk: 5.4, accel: 9, stick: 52,
  fov: 30, dist: 27, pitch: .80, cam: 4.2, camX: 7.4, /** how far from the middle of the picture the keeper may get at the ends of the world */ edge: 1.9, blur: .85,
  liftSafe: 150, liftFast: 330, liftSettle: 1.1, lookTime: 3.0, lookSize: 1.0,
  coaxReach: 5.2, coaxWarn: .55, digSpeed: 1.0, sweepWindow: .42, reelPull: 1, fishFight: 1,
  textSpeed: 38,
};
export type Feel = typeof FEEL; const KEY = 'slackwater.feel';
try { Object.assign(FEEL, JSON.parse(localStorage.getItem(KEY) ?? '{}')); } catch { /* private mode */ }
export const saveFeel = () => { try { localStorage.setItem(KEY, JSON.stringify(FEEL)); } catch { /* private mode */ } };
