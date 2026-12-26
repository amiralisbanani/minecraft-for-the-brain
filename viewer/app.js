import * as THREE from "three";
import { OrbitControls } from "./vendor/OrbitControls.js";
import { makeVolume, buildFaces, pick, neighborCount, voxelToMm } from "./mesher.js";

const $ = (s) => document.querySelector(s);
const status = $("#status");
const REPO_URL = "https://github.com/amiralisbanani/minecraft-for-the-brain";
if (REPO_URL) { const gh = $("#gh"); gh.href = REPO_URL; gh.removeAttribute("aria-disabled"); gh.textContent = "GitHub repo"; gh.target = "_blank"; gh.rel = "noopener"; }
else { $("#gh").addEventListener("click", (e) => e.preventDefault()); }

async function gz(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(`${url}: ${r.status}`);
  const s = r.body.pipeThrough(new DecompressionStream("gzip"));
  return new Uint8Array(await new Response(s).arrayBuffer());
}

let meta, regions, vol;
try {
  const [m, rg, rb, db] = await Promise.all([
    fetch("data/meta.json").then(r => r.json()), fetch("data/regions.json").then(r => r.json()),
    gz("data/regions.u8.gz"), gz("data/depth.u8.gz")]);
  meta = m; regions = rg; vol = makeVolume(meta, rb, db);
} catch (e) {
  status.innerHTML = `<div style="max-width:520px;text-align:center">Could not load <code>viewer/data/</code> (${e.message}).<br><br>
  Build it with <code>mcb build-demo</code> and serve this folder over HTTP (<code>python -m http.server</code> in <code>viewer/</code>); browsers block <code>file://</code> fetches.</div>`;
  throw e;
}

// ---------- state ----------
const byIndex = new Array(256).fill(null); regions.forEach(r => byIndex[r.index] = r);
const hex = (h) => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
const TISSUE_COL = { cortex_gm: [110, 160, 235], subcortical_gm: [235, 150, 90], cerebellar_gm: [170, 120, 220], wm: [215, 205, 185],
  brainstem: [150, 150, 150], csf: [90, 190, 200], choroid_plexus: [120, 200, 110], vessel: [230, 70, 90], other: [120, 120, 120] };
const HEMI_COL = { L: [90, 150, 235], R: [235, 140, 80], M: [170, 170, 170] };
const ramp = (t) => { // simple blue->green->yellow ramp for 0..1
  const a = [[40, 60, 190], [30, 170, 150], [240, 225, 60]]; const x = Math.min(0.999, Math.max(0, t)) * 2, i = Math.floor(x), f = x - i;
  return a[i].map((c, k) => c + (a[i + 1][k] - c) * f); };
const colorFns = {
  region: (r) => hex(byIndex[r].color),
  tissue: (r) => TISSUE_COL[byIndex[r].tissue],
  hemi: (r) => HEMI_COL[byIndex[r].hemi],
  depth: (r, d) => d === 0 ? [95, 95, 100] : ramp((d - 1) / 253),
};
const visible = new Uint8Array(256); regions.forEach(r => visible[r.index] = 1);
const box = [0, vol.X - 1, 0, vol.Y - 1, 0, vol.Z - 1];
let colorMode = "region";

// ---------- three.js ----------
const canvas = $("#gl");
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.outputColorSpace = THREE.LinearSRGBColorSpace;   // our vertex colors are already display (sRGB) values
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const scene = new THREE.Scene(); scene.background = new THREE.Color(0x0b0d12);
const camera = new THREE.PerspectiveCamera(50, 1, 0.5, 2000); camera.up.set(0, 0, 1);
const head = new THREE.DirectionalLight(0xffffff, 2.2); camera.add(head); scene.add(camera);
scene.add(new THREE.AmbientLight(0xffffff, 1.1));
const center = new THREE.Vector3(...voxelToMm(vol, vol.X / 2, vol.Y / 2, vol.Z / 2));
const mat = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
let mesh = null, quadVoxel = null;
const controls = new OrbitControls(camera, canvas); controls.enableDamping = true;

function resetView() {
  camera.position.copy(center).add(new THREE.Vector3(-230, 150, 110)); controls.target.copy(center); controls.update(); fly = false; controls.enabled = true;
}
function resize() { const m = $("#main"); renderer.setSize(m.clientWidth, m.clientHeight, false); camera.aspect = m.clientWidth / m.clientHeight; camera.updateProjectionMatrix(); }
addEventListener("resize", resize); resize();

function rebuild() {
  const g = buildFaces(vol, { visible, box, colorOf: (r, d, i, j, k) => colorFns[colorMode](r, d, i, j, k) });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(g.positions, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(g.colors, 4, true));
  geo.setIndex(new THREE.BufferAttribute(g.indices, 1));
  if (mesh) { mesh.geometry.dispose(); scene.remove(mesh); }
  mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; scene.add(mesh); quadVoxel = g.quadVoxel;
  $("#hud").dataset.quads = g.nQuads;
}
let pending = false; const queue = () => { if (!pending) { pending = true; requestAnimationFrame(() => { pending = false; rebuild(); }); } };

// ---------- UI: dissect sliders ----------
const axes = [["x", "L → R", vol.X], ["y", "P → A", vol.Y], ["z", "I → S", vol.Z]];
axes.forEach(([n, lab, N], a) => {
  const row = document.createElement("div"); row.className = "row";
  row.innerHTML = `<label>${n} (${lab})</label><input type="range" min="0" max="${N - 1}" value="0" id="${n}0"><input type="range" min="0" max="${N - 1}" value="${N - 1}" id="${n}1">`;
  $("#cuts").appendChild(row);
  const lo = row.querySelector(`#${n}0`), hi = row.querySelector(`#${n}1`);
  const upd = () => { if (+lo.value > +hi.value) { if (document.activeElement === lo) hi.value = lo.value; else lo.value = hi.value; } box[a * 2] = +lo.value; box[a * 2 + 1] = +hi.value; queue(); };
  lo.oninput = upd; hi.oninput = upd;
});
$("#colorMode").onchange = (e) => { colorMode = e.target.value; queue(); };
$("#btnReset").onclick = resetView;

// ---------- UI: region list ----------
const list = $("#list");
const order = ["cortex_gm", "subcortical_gm", "cerebellar_gm", "wm", "brainstem", "csf", "choroid_plexus", "vessel", "other"];
const labelT = { cortex_gm: "Cortex (gray matter)", subcortical_gm: "Subcortical gray matter", cerebellar_gm: "Cerebellar cortex", wm: "White matter",
  brainstem: "Brainstem", csf: "Ventricles / CSF", choroid_plexus: "Choroid plexus", vessel: "Vessel", other: "Other" };
const checks = {};
function renderList(filter = "") {
  list.innerHTML = ""; const f = filter.trim().toLowerCase();
  for (const t of order) {
    const rs = regions.filter(r => r.tissue === t && (!f || r.name.toLowerCase().includes(f)));
    if (!rs.length) continue;
    const g = document.createElement("div"); g.className = "grp"; g.textContent = labelT[t]; list.appendChild(g);
    for (const r of rs) {
      const d = document.createElement("div"); d.className = "reg";
      const [R, G, B] = colorFns.region(r.index);
      d.innerHTML = `<input type="checkbox" ${visible[r.index] ? "checked" : ""}><i class="sw" style="background:rgb(${R},${G},${B})"></i><span class="n" title="${r.name} · ${(r.volume_mm3 / 1000).toFixed(2)} mL">${r.name}</span><button>only</button>`;
      const cb = d.querySelector("input"); checks[r.index] = cb;
      cb.onchange = () => { visible[r.index] = cb.checked ? 1 : 0; queue(); };
      d.querySelector("button").onclick = () => { visible.fill(0); visible[r.index] = 1; syncChecks(); queue(); };
      list.appendChild(d);
    }
  }
}
const syncChecks = () => { for (const k in checks) if (checks[k].isConnected) checks[k].checked = !!visible[k]; };
$("#search").oninput = (e) => renderList(e.target.value);
$("#all").onclick = () => { regions.forEach(r => visible[r.index] = 1); syncChecks(); queue(); };
$("#none").onclick = () => { visible.fill(0); syncChecks(); queue(); };
$("#lh").onclick = () => { visible.fill(0); regions.forEach(r => { if (r.hemi === "L") visible[r.index] = 1; }); syncChecks(); queue(); };
$("#rh").onclick = () => { visible.fill(0); regions.forEach(r => { if (r.hemi === "R") visible[r.index] = 1; }); syncChecks(); queue(); };
renderList();

// ---------- hover picking (exact voxel DDA, not mesh raycast) ----------
const ray = new THREE.Raycaster(); const mouse = new THREE.Vector2();
const hl = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(Math.abs(vol.sx) * 1.02, Math.abs(vol.sy) * 1.02, Math.abs(vol.sz) * 1.02)),
  new THREE.LineBasicMaterial({ color: 0xffffff })); hl.visible = false; scene.add(hl);
// 6-face connection overlay for the hovered / pinned block
const connGroup = new THREE.Group(); scene.add(connGroup);
const DIRS = [[-1,0,0,"-x (L)"],[1,0,0,"+x (R)"],[0,-1,0,"-y (P)"],[0,1,0,"+y (A)"],[0,0,-1,"-z (I)"],[0,0,1,"+z (S)"]];
let pinned = null;
function showConnections(h) {
  connGroup.clear();
  if (!h || !$("#chkConn").checked) return [];
  const centerMm = voxelToMm(vol, h.i, h.j, h.k);
  const found = [];
  for (const [dx, dy, dz, lab] of DIRS) {
    const i = h.i + dx, j = h.j + dy, k = h.k + dz;
    if (i < 0 || j < 0 || k < 0 || i >= vol.X || j >= vol.Y || k >= vol.Z) continue;
    const lin = (i * vol.Y + j) * vol.Z + k;
    if (!vol.region[lin]) continue;
    const mm = voxelToMm(vol, i, j, k);
    const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(...centerMm), new THREE.Vector3(...mm)]);
    connGroup.add(new THREE.Line(geo, new THREE.LineBasicMaterial({ color: 0xffd166 })));
    const boxEdges = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.BoxGeometry(Math.abs(vol.sx) * 1.04, Math.abs(vol.sy) * 1.04, Math.abs(vol.sz) * 1.04)),
      new THREE.LineBasicMaterial({ color: 0xffd166 }));
    boxEdges.position.set(...mm); connGroup.add(boxEdges);
    found.push({ lab, name: byIndex[vol.region[lin]] ? byIndex[vol.region[lin]].name : "unlabeled" });
  }
  return found;
}
$("#chkConn").onchange = () => { if (pinned) showConnections(pinned); else connGroup.clear(); };
let lastMove = 0;
canvas.addEventListener("pointermove", (e) => {
  const now = performance.now(); if (now - lastMove < 30 || fly || pinned) return; lastMove = now;
  const r = canvas.getBoundingClientRect();
  mouse.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(mouse, camera);
  const o = ray.ray.origin, d = ray.ray.direction;
  const h = pick(vol, { visible, box }, [o.x, o.y, o.z], [d.x, d.y, d.z]);
  const hud = $("#hud");
  if (!h) { hl.visible = false; connGroup.clear(); hud.innerHTML = `<span class="k">Hover a block</span> <span class="small">· ${Number($("#hud").dataset.quads).toLocaleString()} visible faces</span>`; return; }
  const reg = byIndex[vol.region[h.lin]], mm = voxelToMm(vol, h.i, h.j, h.k), dep = vol.depth[h.lin];
  hl.position.set(...mm); hl.visible = true;
  hud.innerHTML = `<b>${reg.name}</b><br><span class="k">tissue</span> ${labelT[reg.tissue]} · <span class="k">hemisphere</span> ${reg.hemi === "M" ? "midline" : reg.hemi}<br>
    <span class="k">position</span> (${mm.map(v => v.toFixed(0)).join(", ")}) mm · <span class="k">voxel</span> [${h.i}, ${h.j}, ${h.k}]<br>
    <span class="k">face neighbors</span> ${neighborCount(vol, h.i, h.j, h.k)} / 6` +
    (dep > 0 ? `<br><span class="k">relative cortical depth</span> ${((dep - 1) / 253).toFixed(2)} <span class="small">(0 = white-matter edge, 1 = pial edge)</span>` : "") +
    `<br><span class="small">structure volume ${(reg.volume_mm3 / 1000).toFixed(2)} mL · ${reg.n_blocks.toLocaleString()} blocks</span>`;
  const nbrs = showConnections(h);
  if (nbrs.length) hud.innerHTML += `<br><span class="k">connected to</span> ` + nbrs.map(n => `${n.lab}: ${n.name}`).join("<br>");
  hud.innerHTML += `<br><span class="small">Click to pin this block and its connections.</span>`;
});
canvas.addEventListener("click", (e) => {
  if (fly) return;
  if (pinned) { pinned = null; connGroup.clear(); hl.visible = false; $("#hud").innerHTML = `<span class="k">Hover a block</span>`; return; }
  const r = canvas.getBoundingClientRect();
  mouse.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(mouse, camera);
  const o = ray.ray.origin, d = ray.ray.direction;
  const h = pick(vol, { visible, box }, [o.x, o.y, o.z], [d.x, d.y, d.z]);
  if (!h) return;
  pinned = h;
  const reg = byIndex[vol.region[h.lin]], mm = voxelToMm(vol, h.i, h.j, h.k);
  hl.position.set(...mm); hl.visible = true;
  const nbrs = showConnections(h);
  $("#hud").innerHTML = `<b>${reg.name}</b> <span class="small">(pinned, click again to release)</span><br>` +
    `<span class="k">position</span> (${mm.map(v => v.toFixed(0)).join(", ")}) mm · <span class="k">voxel</span> [${h.i}, ${h.j}, ${h.k}]<br>` +
    `<span class="k">face neighbors</span> ${nbrs.length} / 6` +
    (nbrs.length ? `<br><span class="k">connected to</span> ` + nbrs.map(n => `${n.lab}: ${n.name}`).join("<br>") : "");
});

// ---------- fly mode ----------
let fly = false; const keys = new Set(); let yaw = 0, pitch = 0, dragging = false;
function setFly(on) {
  fly = on; controls.enabled = !on;
  if (on) { const d = new THREE.Vector3(); camera.getWorldDirection(d); yaw = Math.atan2(d.y, d.x); pitch = Math.asin(d.z); }
  else { const d = new THREE.Vector3(); camera.getWorldDirection(d); controls.target.copy(camera.position).addScaledVector(d, 120); controls.update(); }
  $("#btnFly").style.borderColor = on ? "#6ea8ff" : "";
}
$("#btnFly").onclick = () => setFly(!fly);
addEventListener("keydown", (e) => { if (e.target.tagName === "INPUT" && e.target.type === "search") return;
  if (e.key.toLowerCase() === "f") setFly(!fly); keys.add(e.key.toLowerCase()); });
addEventListener("keyup", (e) => keys.delete(e.key.toLowerCase()));
canvas.addEventListener("pointerdown", () => { dragging = true; });
addEventListener("pointerup", () => { dragging = false; });
addEventListener("pointermove", (e) => { if (fly && dragging) { yaw -= e.movementX * 0.004; pitch = Math.max(-1.5, Math.min(1.5, pitch - e.movementY * 0.004)); } });
function flyStep(dt) {
  const dir = new THREE.Vector3(Math.cos(pitch) * Math.cos(yaw), Math.cos(pitch) * Math.sin(yaw), Math.sin(pitch));
  camera.lookAt(camera.position.clone().add(dir));
  const sp = (keys.has("shift") ? 90 : 30) * dt, right = new THREE.Vector3().crossVectors(dir, camera.up).normalize();
  if (keys.has("w")) camera.position.addScaledVector(dir, sp); if (keys.has("s")) camera.position.addScaledVector(dir, -sp);
  if (keys.has("d")) camera.position.addScaledVector(right, sp); if (keys.has("a")) camera.position.addScaledVector(right, -sp);
  if (keys.has("e")) camera.position.z += sp; if (keys.has("q")) camera.position.z -= sp;
}

// ---------- shareable view via URL hash: #color=depth&x=0-70&y=..&z=..&only=hippocampus&view=right ----------
const H = new URLSearchParams(location.hash.slice(1));
if (H.get("color") in colorFns) { colorMode = H.get("color"); $("#colorMode").value = colorMode; }
axes.forEach(([n], a) => { const m = /^(\d+)-(\d+)$/.exec(H.get(n) || ""); if (m) { box[a * 2] = +m[1]; box[a * 2 + 1] = +m[2]; $(`#${n}0`).value = m[1]; $(`#${n}1`).value = m[2]; } });
if (H.get("only")) { const q = H.get("only").toLowerCase(); visible.fill(0); regions.forEach(r => { if (r.name.toLowerCase().includes(q)) visible[r.index] = 1; }); syncChecks(); }
const VIEWS = { left: [-230, 0, 0], right: [230, 0, 0], top: [0, 0, 260], front: [0, 260, 0], back: [0, -260, 0] };
// ---------- go ----------
resetView(); if (VIEWS[H.get("view")]) { camera.position.copy(center).add(new THREE.Vector3(...VIEWS[H.get("view")])); camera.up.set(0, VIEWS[H.get("view")][2] ? 1 : 0, VIEWS[H.get("view")][2] ? 0 : 1); controls.update(); }
rebuild(); status.style.display = "none";
$("#stats").innerHTML = `${meta.n_blocks.toLocaleString()} blocks at ${meta.spacing_mm.join(" x ")} mm · ${regions.length} anatomical structures<br>Source: ${meta.source}<br>Citation: ${meta.citation}`;
const info = document.createElement("div"); info.className = "small"; info.style.cssText = "max-width:260px;text-align:right;background:rgba(20,24,33,.8);padding:6px 8px;border-radius:6px";
info.textContent = `Source: ${meta.source}. ${meta.n_blocks.toLocaleString()} blocks at ${meta.spacing_mm.join("×")} mm. Single average brain: structure boundaries are atlas-derived, not a measurement of any individual.`;
$("#top").appendChild(info);
let t0 = performance.now();
renderer.setAnimationLoop((t) => { const dt = Math.min(0.1, (t - t0) / 1000); t0 = t; if (fly) flyStep(dt); else controls.update(); renderer.render(scene, camera); });
