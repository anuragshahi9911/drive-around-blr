/** THE CITY IS KEPT AS IN A MIRROR. India drives on the left; all rules of this engine (lanes, turns, parking, bus stops, who gives way) are written for the right. Instead of rewriting them the
 *  world's x axis runs WEST (pipeline/common.py: KX < 0) and the finished picture is turned round on the page: `#view { transform: scaleX(-1) }` in index.html. So on the screen everything is as it is in Bengaluru.
 *  What follows from that, for everybody who writes code here:
 *  - x = metres west of the origin, z = metres south, y up. yaw 0 looks north, and grows ANTI-clockwise as seen on a true map (yaw = -compass).
 *  - Letters and pictures with a right and a wrong way round (shop names, plates, road words, posters) must be put on back to front: `flip` the u of the picture, or write from right to left. On the screen they then read well.
 *  - Models are seen mirrored: a car modelled with the wheel on the left has it on the right on the screen, as it should.
 *  - Keys, mouse and thumbs are swapped once, in core/input.ts. Sound swaps left and right once, in features/sound. Dial and map draw with `MIRROR * x`. The sun's x is swapped in features/light.
 *  - A picture taken of the canvas (photo mode, tests) has to be turned round before it is shown. */
export const MIRROR = -1;
/** A true compass direction, degrees clockwise from north, of a yaw in the engine (radians). */
export const compass = (yaw: number) => ((-yaw * 180 / Math.PI) % 360 + 360) % 360;
