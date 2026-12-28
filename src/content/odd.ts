// Animals you already know, doing something you have not seen. Each kind fits some animals and not others; the words are in oddtext.ts.
import { CREATURE, CREATURES } from './creatures';
export type Odd = 'eggs' | 'moult' | 'white' | 'gold' | 'blue' | 'half' | 'grown' | 'rider' | 'pair' | 'young' | 'cup' | 'holding' | 'asleep' | 'regrow' | 'claw' | 'lit' | 'hat';
const G = (s: string) => new Set(s.split(' '));
const CRUST = G('shoreCrab velvetSwimmingCrab maskedCrab porcelainCrab squatLobster edibleCrab peaCrab spiderCrab hermitCrab'), SHRIMP = G('brownShrimp glassPrawn sandHopper seaSlater'), STAR = G('cushionStar commonStarfish brittleStar commonSunstar'),
  SHELL = G('roughPeriwinkle flatTopshell dogWhelk commonLimpet blueRayedLimpet chiton cowrie commonCockle queenScallop'), FISH = G('sandGoby rockGoby butterfish longSpinedSeaScorpion lumpsucker youngFlounder lesserWeever fiveBeardedRockling seaStickleback wormPipefish seahorse congerEel catshark thornbackRay redGurnard ballanWrasse johnDory anglerfish'),
  SOFT = G('seaHare seaLemon graySeaSlug beadletAnemone starSeaSquirt stalkedJellyfish lightBulbSeaSquirt deadMansFingers cupCoral cottonSpinner curledOctopus scaleWorm seaMouse'), SEA = G('harborPorpoise compassJellyfish combJelly byTheWindSailor baskingShark');
const has = (id: string, ...s: Set<string>[]) => s.some((q) => q.has(id));
/** kind → which animals, which seasons, night only, and how often against the others */
export const ODDS: Record<Odd, { fits: (id: string) => boolean; seas?: string; night?: boolean; w: number }> = {
  eggs: { fits: (i) => has(i, CRUST, SHRIMP) || has(i, G('sandGoby rockGoby butterfish longSpinedSeaScorpion lumpsucker seaStickleback wormPipefish seahorse dogWhelk seaHare seaLemon graySeaSlug curledOctopus catshark')), seas: 'PS', w: 1.2 },
  moult: { fits: (i) => has(i, CRUST, SHRIMP) && i !== 'hermitCrab', w: 1 },
  white: { fits: (i) => has(i, CRUST, SHRIMP, STAR, SHELL, FISH, SOFT) && !has(i, G('deadMansFingers lightBulbSeaSquirt starSeaSquirt')), w: .3 },
  gold: { fits: (i) => has(i, STAR, SHELL, SOFT) && !has(i, G('seaLemon starSeaSquirt')), w: .45 },
  blue: { fits: (i) => has(i, CRUST) || has(i, G('commonStarfish cushionStar brittleStar beadletAnemone seaHare lumpsucker glassPrawn')), w: .3 },
  half: { fits: (i) => has(i, CRUST) || has(i, G('commonStarfish youngFlounder thornbackRay lumpsucker')), w: .16 },
  grown: { fits: (i) => has(i, G('shoreCrab edibleCrab spiderCrab velvetSwimmingCrab hermitCrab dogWhelk commonLimpet queenScallop longSpinedSeaScorpion anglerfish')), w: .8 },
  rider: { fits: (i) => has(i, G('shoreCrab edibleCrab spiderCrab hermitCrab commonStarfish commonSunstar cushionStar lumpsucker thornbackRay youngFlounder catshark congerEel cottonSpinner dogWhelk queenScallop seaHare')), w: .8 },
  pair: { fits: (i) => has(i, CRUST, SHRIMP, STAR, SHELL, FISH, SOFT, SEA) && !has(i, G('cupCoral deadMansFingers starSeaSquirt')), w: .9 },
  young: { fits: (i) => has(i, G('shoreCrab hermitCrab porcelainCrab brownShrimp glassPrawn cushionStar commonStarfish brittleStar roughPeriwinkle flatTopshell dogWhelk commonLimpet beadletAnemone lumpsucker youngFlounder sandGoby rockGoby seahorse seaHare')), seas: 'SA', w: .8 },
  cup: { fits: (i) => has(i, G('hermitCrab rockGoby sandGoby butterfish porcelainCrab squatLobster peaCrab curledOctopus roughPeriwinkle beadletAnemone fiveBeardedRockling lumpsucker brittleStar glassPrawn')), w: .7 },
  holding: { fits: (i) => has(i, G('shoreCrab edibleCrab velvetSwimmingCrab hermitCrab spiderCrab squatLobster maskedCrab curledOctopus')), w: .9 },
  asleep: { fits: (i) => has(i, FISH) || has(i, G('curledOctopus shoreCrab edibleCrab')), seas: 'WA', w: .7 },
  regrow: { fits: (i) => has(i, STAR), w: 1.1 },
  claw: { fits: (i) => has(i, G('shoreCrab edibleCrab velvetSwimmingCrab squatLobster hermitCrab porcelainCrab')), w: .6 },
  lit: { fits: (i) => has(i, G('beadletAnemone brittleStar scaleWorm seaMouse glassPrawn sandHopper cottonSpinner brownShrimp commonStarfish seaSlater')), night: true, w: 1.6 },
  hat: { fits: (i) => has(i, G('shoreCrab hermitCrab edibleCrab spiderCrab velvetSwimmingCrab lumpsucker rockGoby')), w: .22 },
};
/** how each one changes the meeting: how jumpy it is, against the usual */
export const ODD_NERVES: Record<Odd, number> = { eggs: 1.3, moult: 1.4, white: 1.2, gold: 1, blue: 1, half: 1.1, grown: .55, rider: .8, pair: 1.05, young: 1.2, cup: .8, holding: 1.1, asleep: .45, regrow: .8, claw: 1.35, lit: .9, hat: .7 };
export const ODD_KINDS = Object.keys(ODDS) as Odd[];
/** every way one animal can be found, in the order of the list above */
export const oddsOf = (id: string): Odd[] => (CREATURE[id] ? ODD_KINDS.filter((k) => ODDS[k].fits(id)) : []);
export const ALL_ODDS = CREATURES.reduce((n, c) => n + oddsOf(c.id).length, 0);
