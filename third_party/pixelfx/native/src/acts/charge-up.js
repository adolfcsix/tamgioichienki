// Verbatim act excerpt from PixelFX src/fx/lightning/charge-up.js (MIT).
// Commit 5294518ce7c72e48b6100a744596e0acf57f2826, blob ef7c5201698fa75c0bc0ebd9abd4aad5cf238513.
// Original energy charge recipe adapted from Sprite Fusion, MIT, Copyright (c) 2026 Hugo Duprez.
import { READY } from "../core/index.js";
const HOLD = { ...READY, crouch: 3, lean: -2, fx: 15, fy: -21, bx: 9, by: -17, ffx: 9, fbx: -7 };
const BURST = { turn: 1.15, y: -2, crouch: 0, lean: -2, fx: -13, fy: -37, bx: 14, by: -36, ffx: -2, ffy: -6, fbx: 3, fby: -6 };
export const act = {
  onBody: true,
  follow: 0,
  poses: [
    [-0.36, READY],
    [0, HOLD],
    [0.8, { ...HOLD, crouch: 4 }],
    [1.4, { ...HOLD, crouch: 6, lean: 0 }],
    [1.59, { ...HOLD, crouch: 7, lean: 0 }],
    [1.6, BURST, "snap"],
    [1.95, { ...BURST, y: 0, crouch: 2, fy: -30, by: -30, ffy: -4, fby: -4 }],
    [2.7, READY],
  ],
  hits: [{ t: 1.6, stop: 0.14, shake: 0.3, amp: 3 }],
  dust: [{ t: 1.6, x: 10, n: 6, dir: 1 }, { t: 1.6, x: -10, n: 6, dir: -1 }],
};
