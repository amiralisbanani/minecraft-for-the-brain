// Pure-JS voxel meshing + picking. No DOM / three.js dependency so it can be unit-tested in Node.
// Volume layout: C order, index = (x*Y + y)*Z + z, RAS+ voxel axes (see data/meta.json).

export function makeVolume(meta, regionBytes, depthBytes) {
  const [X, Y, Z] = meta.shape;
  const a = meta.affine;
  for (const [r, c] of [[0, 1], [0, 2], [1, 0], [1, 2], [2, 0], [2, 1]])
    if (Math.abs(a[r][c]) > 1e-6) throw new Error("expected axis-aligned canonical affine");
  return { X, Y, Z, region: regionBytes, depth: depthBytes,
           sx: a[0][0], sy: a[1][1], sz: a[2][2], ox: a[0][3], oy: a[1][3], oz: a[2][3] };
}

export const voxelToMm = (v, i, j, k) => [v.sx * i + v.ox, v.sy * j + v.oy, v.sz * k + v.oz];

// Faces: [dx,dy,dz, corner offsets (4 vertices, CCW seen from outside)]
const FACES = [
  [-1, 0, 0, [[0,0,1],[0,1,1],[0,1,0],[0,0,0]]],
  [ 1, 0, 0, [[1,0,0],[1,1,0],[1,1,1],[1,0,1]]],
  [ 0,-1, 0, [[0,0,0],[1,0,0],[1,0,1],[0,0,1]]],
  [ 0, 1, 0, [[0,1,1],[1,1,1],[1,1,0],[0,1,0]]],
  [ 0, 0,-1, [[0,1,0],[1,1,0],[1,0,0],[0,0,0]]],
  [ 0, 0, 1, [[0,0,1],[1,0,1],[1,1,1],[0,1,1]]],
];

/**
 * Build exposed-face geometry for all voxels that are (a) labeled, (b) region-visible, (c) inside the box.
 * opts: { visible:Uint8Array(256), box:[x0,x1,y0,y1,z0,z1] (voxel indices, inclusive),
 *         colorOf:(regionByte, depthByte, i,j,k)=>[r,g,b] 0-255 }
 * returns { positions:Float32Array, colors:Uint8Array, indices:Uint32Array, quadVoxel:Int32Array, nQuads }
 */
export function buildFaces(v, opts) {
  const { X, Y, Z, region } = v;
  const [x0, x1, y0, y1, z0, z1] = opts.box;
  const vis = opts.visible;
  const inc = (i, j, k) => i >= x0 && i <= x1 && j >= y0 && j <= y1 && k >= z0 && k <= z1 &&
                           vis[region[(i * Y + j) * Z + k]] === 1;
  // pass 1: count
  let nq = 0;
  for (let i = x0; i <= x1; i++) for (let j = y0; j <= y1; j++) for (let k = z0; k <= z1; k++) {
    if (!vis[region[(i * Y + j) * Z + k]]) continue;
    for (let f = 0; f < 6; f++) { const F = FACES[f]; if (!inc(i + F[0], j + F[1], k + F[2])) nq++; }
  }
  const positions = new Float32Array(nq * 12), colors = new Uint8Array(nq * 16),
        indices = new Uint32Array(nq * 6), quadVoxel = new Int32Array(nq);
  let q = 0;
  for (let i = x0; i <= x1; i++) for (let j = y0; j <= y1; j++) for (let k = z0; k <= z1; k++) {
    const lin = (i * Y + j) * Z + k, r = region[lin];
    if (!vis[r]) continue;
    let col = null;
    for (let f = 0; f < 6; f++) {
      const F = FACES[f];
      if (inc(i + F[0], j + F[1], k + F[2])) continue;
      if (!col) col = opts.colorOf(r, v.depth[lin], i, j, k);
      const shade = f < 2 ? 0.80 : f < 4 ? 0.92 : 1.0;   // faint per-face-direction shading (blocky look)
      for (let c = 0; c < 4; c++) {
        const o = F[3][c], p = q * 12 + c * 3, cc = q * 16 + c * 4;
        // block spans [i-0.5, i+0.5] in voxel space (voxel centers on integers)
        positions[p]     = v.sx * (i + o[0] - 0.5) + v.ox;
        positions[p + 1] = v.sy * (j + o[1] - 0.5) + v.oy;
        positions[p + 2] = v.sz * (k + o[2] - 0.5) + v.oz;
        colors[cc] = col[0] * shade; colors[cc + 1] = col[1] * shade; colors[cc + 2] = col[2] * shade; colors[cc + 3] = 255;
      }
      const b = q * 4;
      indices.set([b, b + 1, b + 2, b, b + 2, b + 3], q * 6);
      quadVoxel[q++] = lin;
    }
  }
  return { positions, colors, indices, quadVoxel, nQuads: nq };
}

/** Amanatides-Woo DDA through visible voxels. origin/dir in mm. Returns {i,j,k,lin,face} or null. */
export function pick(v, opts, origin, dir, maxT = 1000) {
  const [x0, x1, y0, y1, z0, z1] = opts.box, vis = opts.visible;
  const s = [v.sx, v.sy, v.sz], o = [v.ox, v.oy, v.oz], n = [v.X, v.Y, v.Z];
  // to continuous voxel coordinates (centers on integers; cell i spans i-0.5..i+0.5)
  const p = [0, 1, 2].map(a => (origin[a] - o[a]) / s[a]);
  const d = [0, 1, 2].map(a => dir[a] / s[a]);
  const cell = p.map(Math.round);
  const step = d.map(x => (x > 0 ? 1 : x < 0 ? -1 : 0));
  const tMax = [0, 1, 2].map(a => step[a] === 0 ? Infinity : ((cell[a] + 0.5 * step[a]) - p[a]) / d[a]);
  const tDelta = [0, 1, 2].map(a => step[a] === 0 ? Infinity : Math.abs(1 / d[a]));
  const lo = [x0, y0, z0], hi = [x1, y1, z1];
  let t = 0, face = -1;
  for (let it = 0; it < 4000 && t < maxT; it++) {
    const [i, j, k] = cell;
    if (i >= lo[0] && i <= hi[0] && j >= lo[1] && j <= hi[1] && k >= lo[2] && k <= hi[2] &&
        i >= 0 && j >= 0 && k >= 0 && i < n[0] && j < n[1] && k < n[2]) {
      const lin = (i * v.Y + j) * v.Z + k;
      if (vis[v.region[lin]]) return { i, j, k, lin, face };
    }
    const a = tMax[0] < tMax[1] ? (tMax[0] < tMax[2] ? 0 : 2) : (tMax[1] < tMax[2] ? 1 : 2);
    t = tMax[a]; tMax[a] += tDelta[a]; cell[a] += step[a]; face = a * 2 + (step[a] > 0 ? 0 : 1);
  }
  return null;
}

/** Number of 6-connected labeled neighbors of a block (0-6). */
export function neighborCount(v, i, j, k) {
  let c = 0;
  for (const F of FACES) {
    const a = i + F[0], b = j + F[1], d = k + F[2];
    if (a >= 0 && b >= 0 && d >= 0 && a < v.X && b < v.Y && d < v.Z && v.region[(a * v.Y + b) * v.Z + d] > 0) c++;
  }
  return c;
}
