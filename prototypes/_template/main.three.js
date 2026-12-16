// New piece template (three.js). In index.html load this file instead of main.js.
import * as THREE from 'three';
import { createPiece } from '../_kit/index.js';

createPiece({
  id: 'my-piece', title: 'My piece', output: '1080p',
  renderer: 'three', THREE,             // the stage creates k.renderer on its canvas and sizes it to the output
  inputs: ['pointer'],
  capture: { dur: 15, poster: 10 },
  payoff: (k) => k.input.people.length >= 2,

  setup(k) {
    const { W, H, theme } = k;
    k.scene = new THREE.Scene();
    k.camera = new THREE.PerspectiveCamera(35, W / H, 0.1, 100); k.camera.position.set(0, 0, 8);
    k.mesh = new THREE.Mesh(new THREE.IcosahedronGeometry(1.4, 4), new THREE.MeshStandardMaterial({ color: theme.colors.accent, roughness: 0.35 }));
    k.scene.add(k.mesh, new THREE.HemisphereLight(0xffffff, 0x222244, 2.2));
    const applyTheme = () => { k.scene.background = new THREE.Color(theme.colors.bg); k.mesh.material.color.set(theme.colors.accent); };
    applyTheme(); theme.onChange(applyTheme);
    k.cta = k.ui.prompt(theme.copy.cta || 'Step in');
  },
  resize(w, h, k) { k.camera.aspect = w / h; k.camera.updateProjectionMatrix(); },
  update(dt, t, k) {
    const p = k.input.points[0];
    k.mesh.rotation.y += dt * (0.2 + k.states.mix.engage);
    if (p) k.mesh.position.x += ((p.x / k.W - 0.5) * 6 - k.mesh.position.x) * Math.min(1, dt * 4);
    k.mesh.scale.setScalar(1 + 0.4 * k.states.mix.payoff);
    k.cta.show(k.states.state === 'attract');
  },
  draw(k) { k.renderer.render(k.scene, k.camera); },
});
