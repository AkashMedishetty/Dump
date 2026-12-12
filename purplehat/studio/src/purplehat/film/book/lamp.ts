import * as THREE from "three";
import { kelvin } from "./util";

/** A hooded black-metal desk lamp: head (cone hood + bulb) and a two-part arm running out of frame. (From the site's book.) */
export function buildLamp() {
  const root = new THREE.Group();
  const metal = new THREE.MeshStandardMaterial({ color: 0x141414, roughness: 0.38, metalness: 0.85, side: THREE.DoubleSide });
  const head = new THREE.Group();
  const hoodGeo = new THREE.CylinderGeometry(1.5, 5.2, 7, 40, 1, true);
  hoodGeo.rotateX(-Math.PI / 2);
  hoodGeo.translate(0, 0, -1.6);
  const hood = new THREE.Mesh(hoodGeo, metal);
  const capGeo = new THREE.CylinderGeometry(1.5, 1.5, 1.4, 24);
  capGeo.rotateX(Math.PI / 2);
  const cap = new THREE.Mesh(capGeo, metal);
  cap.position.z = -5.6;
  const bulbMat = new THREE.MeshBasicMaterial({ color: kelvin(2700).multiplyScalar(6) });
  const bulb = new THREE.Mesh(new THREE.SphereGeometry(1.25, 20, 14), bulbMat);
  bulb.position.z = -1.2;
  bulb.userData.noShadow = true;
  head.add(hood, cap, bulb);
  const armGeo = new THREE.CylinderGeometry(0.42, 0.42, 1, 12);
  armGeo.translate(0, 0.5, 0);
  const arm1 = new THREE.Mesh(armGeo, metal);
  const arm2 = new THREE.Mesh(armGeo, metal);
  const knuckle = new THREE.Mesh(new THREE.SphereGeometry(0.8, 14, 10), metal);
  root.add(head, arm1, arm2, knuckle);
  [hood, cap, arm1, arm2, knuckle].forEach((m) => {
    m.castShadow = true;
    m.userData.noShadow = true; // keep the book world's traverse off it: it is lit, it casts, it never receives the lamp
  });
  const up = new THREE.Vector3(0, 1, 0);
  const dir = new THREE.Vector3();
  const back = new THREE.Vector3();
  const span = (m: THREE.Mesh, a: THREE.Vector3, b: THREE.Vector3) => {
    dir.subVectors(b, a);
    m.position.copy(a);
    m.scale.set(1, dir.length(), 1);
    m.quaternion.setFromUnitVectors(up, dir.normalize());
  };
  const pose = (bulbAt: THREE.Vector3, target: THREE.Vector3, elbow: THREE.Vector3, far: THREE.Vector3) => {
    head.position.copy(bulbAt);
    head.lookAt(target);
    back.set(0, 0, -6.3).applyQuaternion(head.quaternion).add(bulbAt);
    span(arm1, back, elbow);
    span(arm2, elbow, far);
    knuckle.position.copy(elbow);
  };
  return { root, pose, bulbMat };
}
