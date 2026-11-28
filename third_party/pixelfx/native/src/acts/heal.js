// Verbatim act excerpt from PixelFX src/fx/holy/heal.js (MIT).
// Commit 5294518ce7c72e48b6100a744596e0acf57f2826, blob b6640aeffdc0d855bb6afe9ac2724f67646e3349.
import { READY } from "../core/index.js";
const HURT = { turn: 0.8, crouch: 5, lean: 3, hy: 1, fx: 1, fy: -21, bx: 7, by: -15, ffx: 4, fbx: -3 };
const UP = { turn: 1.15, crouch: -1, fx: -13, fy: -36, bx: 14, by: -36, hy: -1, ffx: -3, fbx: 4 };
export const act = {
  onBody: true,
  poses: [
    [-0.3, HURT],
    [0.16, { ...HURT, crouch: 6 }],
    [0.5, { ...HURT, crouch: 3, lean: 1, hy: 0 }],
    [0.78, UP],
    [1.2, { ...UP, crouch: 0, fy: -30, by: -30, hy: 0 }],
    [1.9, READY],
  ],
};
