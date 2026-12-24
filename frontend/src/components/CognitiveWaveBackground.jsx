import { useEffect, useRef, useState, useCallback } from 'react';
import * as THREE from 'three';

const vertexShader = `
  uniform float uTime;
  uniform vec2 uMouse;
  uniform float uWobbleMult;
  uniform float uSpikeMult;

  varying vec3 vNormal;
  varying float vDisplacement;
  varying vec3 vPosition;

  vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
  vec4 permute(vec4 x) { return mod289(((x * 34.0) + 1.0) * x); }

  float snoise(vec3 v) {
    const vec2 C = vec2(1.0 / 6.0, 1.0 / 3.0);
    const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
    vec3 i = floor(v + dot(v, C.yyy));
    vec3 x0 = v - i + dot(i, C.xxx);
    vec3 g = step(x0.yzx, x0.xyz);
    vec3 l = 1.0 - g;
    vec3 i1 = min(g.xyz, l.zxy);
    vec3 i2 = max(g.xyz, l.zxy);
    vec3 x1 = x0 - i1 + C.xxx;
    vec3 x2 = x0 - i2 + C.yyy;
    vec3 x3 = x0 - D.yyy;
    i = mod289(i);
    vec4 p = permute(permute(permute(
      i.z + vec4(0.0, i1.z, i2.z, 1.0)
      + i.y + vec4(0.0, i1.y, i2.y, 1.0)
      + i.x + vec4(0.0, i1.x, i2.x, 1.0)));
    float n_ = 0.142857142857;
    vec3 ns = n_ * D.wyz - D.xzx;
    vec4 j = p - 49.0 * floor(p * ns.z);
    vec4 x_ = floor(j * ns.z);
    vec4 y_ = floor(j - 7.0 * x_);
    vec4 x = x_ * ns.x + ns.yyyy;
    vec4 y = y_ * ns.x + ns.yyyy;
    vec4 h = 1.0 - abs(x) - abs(y);
    vec4 b0 = vec4(x.xy, y.xy);
    vec4 b1 = vec4(x.zw, y.zw);
    vec4 s0 = floor(b0) * 2.0 + 1.0;
    vec4 s1 = floor(b1) * 2.0 + 1.0;
    vec4 sh = -step(h, vec4(0.0));
    vec4 a0 = b0.xyxy + s0.xyxy * sh.xxyy;
    vec4 a1 = b1.xyxy + s1.xyxy * sh.zzww;
    vec3 p0 = vec3(a0.xy, h.x);
    vec3 p1 = vec3(a0.zw, h.y);
    vec3 p2 = vec3(a1.xy, h.z);
    vec3 p3 = vec3(a1.zw, h.w);
    vec4 norm = 1.0 / sqrt(vec4(dot(p0, p0), dot(p1, p1), dot(p2, p2), dot(p3, p3)));
    p0 *= norm.x;
    p1 *= norm.y;
    p2 *= norm.z;
    p3 *= norm.w;
    vec4 m = max(0.6 - vec4(dot(x0, x0), dot(x1, x1), dot(x2, x2), dot(x3, x3)), 0.0);
    m = m * m;
    return 42.0 * dot(m * m, vec4(dot(p0, x0), dot(p1, x1), dot(p2, x2), dot(p3, x3)));
  }

  float calculateDisplacement(vec3 pos) {
    vec3 normPos = normalize(pos);
    float noise1 = snoise(normPos * 1.6 + uTime * 0.5);
    float noise2 = snoise(normPos * 3.2 - uTime * 0.9) * 0.5;
    float jellyWave = (noise1 + noise2) * 0.22 * uWobbleMult;

    vec3 ptr3D = vec3(uMouse * 2.5, 0.0);
    float distToPtr = distance(pos, ptr3D);
    float ptrPull = smoothstep(2.5, 0.0, distToPtr) * 0.45;
    float ptrSpike = pow(abs(snoise(normPos * 7.0 - uTime * 2.0)), 1.5) * ptrPull * uSpikeMult;

    return jellyWave + ptrSpike;
  }

  void main() {
    vPosition = position;
    float disp = calculateDisplacement(position);
    vec3 newPosition = position + normalize(position) * disp;

    vec3 up = normalize(vec3(0.0, 1.0, 0.0));
    vec3 tangent = normalize(cross(position, up));
    if (length(tangent) < 0.1) tangent = normalize(cross(position, vec3(1.0, 0.0, 0.0)));
    vec3 bitangent = normalize(cross(position, tangent));

    float offset = 0.01;
    vec3 dp1 = position + tangent * offset;
    vec3 dp2 = position + bitangent * offset;
    vec3 n1 = position + normalize(position) * calculateDisplacement(dp1);
    vec3 n2 = position + normalize(position) * calculateDisplacement(dp2);

    vNormal = normalize(cross(n1 - newPosition, n2 - newPosition));
    vDisplacement = disp;

    vec4 mvPosition = modelViewMatrix * vec4(newPosition, 1.0);
    gl_Position = projectionMatrix * mvPosition;
  }
`;

const fragmentShader = `
  uniform float uTime;
  varying vec3 vNormal;
  varying float vDisplacement;
  varying vec3 vPosition;

  void main() {
    vec3 normal = normalize(vNormal);
    vec3 viewDir = normalize(vec3(0.0, 0.0, 1.0));
    float fresnel = pow(1.0 - max(dot(normal, viewDir), 0.0), 3.5);

    // Deep obsidian/amethyst gel base with bioluminescent teal and warm rose highlights
    vec3 deepCore = vec3(0.04, 0.05, 0.09);
    vec3 vibrantTeal = vec3(0.08, 0.65, 0.58);
    vec3 warmRose = vec3(0.85, 0.35, 0.55);
    vec3 electricIndigo = vec3(0.35, 0.25, 0.85);

    float colorMix = sin(vDisplacement * 4.0 + uTime * 0.6) * 0.5 + 0.5;
    vec3 iridescence = mix(vibrantTeal, warmRose, colorMix);
    iridescence = mix(iridescence, electricIndigo, cos(vPosition.z * 2.0 + uTime * 0.4) * 0.5 + 0.5);

    vec3 liquidColor = mix(deepCore, iridescence, smoothstep(-0.2, 0.4, vDisplacement));

    vec3 lightDir1 = normalize(vec3(1.0, 2.0, 2.0));
    vec3 lightDir2 = normalize(vec3(-1.5, -1.0, 1.0));
    float spec1 = pow(max(dot(reflect(-lightDir1, normal), viewDir), 0.0), 32.0);
    float spec2 = pow(max(dot(reflect(-lightDir2, normal), viewDir), 0.0), 20.0);

    vec3 finalColor = liquidColor + (spec1 * vibrantTeal + spec2 * warmRose) * 0.4 + fresnel * vibrantTeal * 0.3;

    gl_FragColor = vec4(finalColor, 0.92);
  }
`;

export default function JellyFluidBackground() {
  const container = useRef(null);
  const animationId = useRef(null);

  useEffect(() => {
    if (!container.current) return;

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
    camera.position.z = 5.0;

    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(window.innerWidth, window.innerHeight);
    container.current.appendChild(renderer.domElement);

    const geometry = new THREE.IcosahedronGeometry(1.4, 5);
    const material = new THREE.ShaderMaterial({
      uniforms: {
        uTime: { value: 0 },
        uMouse: { value: new THREE.Vector2(0, 0) },
        uWobbleMult: { value: 1.2 },
        uSpikeMult: { value: 1.0 },
      },
      vertexShader,
      fragmentShader,
      transparent: true,
    });

    const mesh = new THREE.Mesh(geometry, material);
    scene.add(mesh);

    // Orbiting gel spheres
    const dropletCount = 30;
    const dropletGeo = new THREE.SphereGeometry(0.05, 16, 16);
    const dropletMat = new THREE.MeshPhysicalMaterial({
      color: 0x0891b2,
      metalness: 0.2,
      roughness: 0.1,
      transmission: 0.8,
      thickness: 0.5,
      clearcoat: 1.0,
    });

    const dropletMesh = new THREE.InstancedMesh(dropletGeo, dropletMat, dropletCount);
    const dummy = new THREE.Object3D();
    const droplets = [];
    for (let i = 0; i < dropletCount; i++) {
      const theta = Math.random() * Math.PI * 2;
      const phi = Math.acos((Math.random() * 2) - 1);
      const radius = 1.9 + Math.random() * 1.5;
      dummy.position.set(
        radius * Math.sin(phi) * Math.cos(theta),
        radius * Math.sin(phi) * Math.sin(theta),
        radius * Math.cos(phi)
      );
      dummy.updateMatrix();
      dropletMesh.setMatrixAt(i, dummy.matrix);
      droplets.push({ radius, theta, phi, speed: 0.4 + Math.random() * 0.8, bobSpeed: 1.2 + Math.random() * 2.0 });
    }
    dropletMesh.instanceMatrix.needsUpdate = true;
    scene.add(dropletMesh);

    const targetMouse = new THREE.Vector2(0, 0);
    const currentMouse = new THREE.Vector2(0, 0);

    const onPointerMove = (e) => {
      const nx = (e.clientX / window.innerWidth) * 2 - 1;
      const ny = -(e.clientY / window.innerHeight) * 2 + 1;
      targetMouse.set(nx, ny);
    };

    window.addEventListener('pointermove', onPointerMove, { passive: true });

    let hidden = false;
    const onVisibilityChange = () => { hidden = document.hidden; };
    document.addEventListener('visibilitychange', onVisibilityChange);

    const startTime = performance.now();
    const animate = (time) => {
      if (hidden) {
        animationId.current = requestAnimationFrame(animate);
        return;
      }
      const t = (time - startTime) / 1000;
      material.uniforms.uTime.value = t;
      currentMouse.lerp(targetMouse, 0.12);
      material.uniforms.uMouse.value.copy(currentMouse);

      mesh.rotation.y = t * 0.12 + currentMouse.x * 0.3;
      mesh.rotation.x = Math.sin(t * 0.25) * 0.15 - currentMouse.y * 0.3;
      dropletMesh.rotation.y = -t * 0.1;

      droplets.forEach((d, idx) => {
        d.theta += d.speed * 0.005;
        const currentRadius = d.radius + Math.sin(t * d.bobSpeed + idx) * 0.15;
        dummy.position.set(
          currentRadius * Math.sin(d.phi) * Math.cos(d.theta),
          currentRadius * Math.sin(d.phi) * Math.sin(d.theta),
          currentRadius * Math.cos(d.phi)
        );
        dummy.updateMatrix();
        dropletMesh.setMatrixAt(idx, dummy.matrix);
      });
      dropletMesh.instanceMatrix.needsUpdate = true;

      renderer.render(scene, camera);
      animationId.current = requestAnimationFrame(animate);
    };
    animationId.current = requestAnimationFrame(animate);

    const onResize = () => {
      camera.aspect = window.innerWidth / window.innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(window.innerWidth, window.innerHeight);
    };
    window.addEventListener('resize', onResize);

    return () => {
      document.removeEventListener('visibilitychange', onVisibilityChange);
      window.removeEventListener('pointermove', onPointerMove);
      window.removeEventListener('resize', onResize);
      if (animationId.current) cancelAnimationFrame(animationId.current);
      renderer.dispose();
      geometry.dispose();
      material.dispose();
      dropletGeo.dispose();
      dropletMat.dispose();
    };
  }, []);

  return (
    <div
      ref={container}
      style={{
        position: 'fixed',
        inset: 0,
        zIndex: -1,
        width: '100vw',
        height: '100vh',
        pointerEvents: 'none',
        background: 'radial-gradient(circle at 50% 50%, #090a10 0%, #030407 100%)',
      }}
    />
  );
}
