// ── CHARACTER REGISTRY ──
// Characters are loaded dynamically from the API at runtime.
// To add a new character: drop a .md file in profiles/ — nothing to change here.

// Will be populated by loadCharacters() in app.js
let CHARACTERS = {};

// LPC spritesheet row layout (standard)
const LPC_ROWS = {
  cast_up: 0, cast_left: 1, cast_down: 2, cast_right: 3,
  thrust_up: 4, thrust_left: 5, thrust_down: 6, thrust_right: 7,
  walk_up: 8, walk_left: 9, walk_down: 10, walk_right: 11,
  slash_up: 12, slash_left: 13, slash_down: 14, slash_right: 15,
  shoot_up: 16, shoot_left: 17, shoot_down: 18, shoot_right: 19,
  hurt: 20,
};

// Animation states → which row + how many frames + fps
const ANIMATIONS = {
  idle: { row: LPC_ROWS.walk_down,  frames: 9, fps: 7  },
  talk: { row: LPC_ROWS.slash_down, frames: 6, fps: 10 },
  exit: { row: LPC_ROWS.hurt,       frames: 6, fps: 12 },
};

// API base — nginx proxies /api/* to the FastAPI server
const API_BASE = '/api';
