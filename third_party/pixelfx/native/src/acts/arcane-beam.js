// Verbatim act excerpt from PixelFX src/fx/arcane/arcane-beam.js (MIT).
// Commit 5294518ce7c72e48b6100a744596e0acf57f2826, blob 7ac65ffe9f01a05aba85be08dc31c2c836f0cd33.
import { READY } from "../core/index.js";
const AIM = { ...READY, x: -3, crouch: 4, lean: 4, fx: 18, fy: -24, bx: 13, by: -20, ffx: 11, fbx: -9, toeB: true };
const PULL = { ...READY, x: -3, crouch: 4, lean: -3, fx: 1, fy: -20, bx: 4, by: -22, ffx: 9, fbx: -7 };
export const act = {
  target: { x: 186 },
  poses: [
    [-0.62, { ...READY, x: -3 }],
    [-0.3, PULL],
    [-0.04, { ...PULL, crouch: 5, lean: -4 }],
    [0, { ...AIM, crouch: 3 }, "snap"],
    [0.3, AIM],
    [0.6, { ...AIM, crouch: 5, lean: 3 }],
    [0.9, AIM],
    [1.2, { ...AIM, crouch: 3 }],
  ],
  hits: [{ t: 0.1, push: 0.5, straw: 3, flash: 0.02, y: -24 }, { t: 0.7, push: 0.5, straw: 3, flash: 0.02, y: -24 }],
  dust: [{ t: 0, x: -10, n: 5, dir: -1 }],
};
