import { Hall } from '../world/hall.js';
export class Museum extends Hall { constructor(g) { super(g, { id: 'museum', R: 30, height: () => 0, exit: false, sky: {}, fog: { d: .001 } }); } async build() { } }
