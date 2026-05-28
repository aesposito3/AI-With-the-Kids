// ── SPRITE ENGINE ──
// Loads LPC spritesheets and drives frame-by-frame animation on a canvas.

const FRAME_SIZE = 64;

const spriteCache = {};
let animTimer = null;
let currentAnimState = 'idle';

const canvas = document.getElementById('sprite-canvas');
const ctx = canvas.getContext('2d');
ctx.imageSmoothingEnabled = false;

/**
 * Load a sprite image, using cache if already loaded.
 * Returns a Promise<HTMLImageElement>.
 */
function loadSprite(src) {
  return new Promise((resolve, reject) => {
    if (spriteCache[src]) { resolve(spriteCache[src]); return; }
    const img = new Image();
    img.onload = () => { spriteCache[src] = img; resolve(img); };
    img.onerror = reject;
    img.src = src;
  });
}

/**
 * Draw a single frame from a spritesheet onto the canvas.
 */
function drawFrame(img, row, frame) {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  ctx.drawImage(
    img,
    frame * FRAME_SIZE, row * FRAME_SIZE,
    FRAME_SIZE, FRAME_SIZE,
    0, 0,
    FRAME_SIZE, FRAME_SIZE
  );
}

/**
 * Play an animation state on the current character's sprite.
 * @param {string} state     - key from ANIMATIONS config
 * @param {string} spriteSrc - path to the spritesheet
 * @param {Function} [onComplete] - called when a non-looping anim finishes
 */
async function playAnim(state, spriteSrc, onComplete) {
  if (animTimer) clearInterval(animTimer);
  currentAnimState = state;

  const cfg = ANIMATIONS[state];
  const img = await loadSprite(spriteSrc);

  let frame = 0;
  drawFrame(img, cfg.row, frame);

  animTimer = setInterval(() => {
    frame++;

    if (frame >= cfg.frames) {
      if (state === 'idle') {
        frame = 0; // loop forever
      } else {
        clearInterval(animTimer);
        animTimer = null;
        if (onComplete) onComplete();
        return;
      }
    }

    drawFrame(img, cfg.row, frame);
  }, Math.round(1000 / cfg.fps));
}

/**
 * Preload a sprite in the background without displaying it.
 */
function preloadSprite(src) {
  loadSprite(src).catch(() => {});
}
