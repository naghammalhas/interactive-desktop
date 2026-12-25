// The toy room. Three complete drawings of it exist: modelled toys, pixel art and flat cartoon.
import { pixelRoom } from './toys_pixel.js'; import { flatRoom } from './toys_flat.js'; import { toyRoom } from './toys_3d.js';
export default app => ({ pixel: pixelRoom, flat: flatRoom, toy: toyRoom }[app.set.look] || toyRoom)(app);
