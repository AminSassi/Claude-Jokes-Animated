// Stage: renderer, cinematic lighting and the post-processing chain shared by every story.
import * as THREE from "three";
import { EffectComposer } from "three/addons/postprocessing/EffectComposer.js";
import { RenderPass } from "three/addons/postprocessing/RenderPass.js";
import { BokehPass } from "three/addons/postprocessing/BokehPass.js";
import { GTAOPass } from "three/addons/postprocessing/GTAOPass.js";
import { UnrealBloomPass } from "three/addons/postprocessing/UnrealBloomPass.js";
import { ShaderPass } from "three/addons/postprocessing/ShaderPass.js";
import { OutputPass } from "three/addons/postprocessing/OutputPass.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const GradeShader = {
  uniforms: { tDiffuse: { value: null }, vignette: { value: 0.55 }, saturation: { value: 1.12 }, lift: { value: new THREE.Vector3(0.0, 0.0, 0.0) }, contrast: { value: 1.08 }, tint: { value: new THREE.Vector3(1, 1, 1) } },
  vertexShader: /* glsl */ `
    varying vec2 vUv;
    void main() { vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }
  `,
  fragmentShader: /* glsl */ `
    uniform sampler2D tDiffuse;
    uniform float vignette;
    uniform float saturation;
    uniform vec3 lift;
    uniform float contrast;
    uniform vec3 tint;
    varying vec2 vUv;
    void main() {
      vec4 c = texture2D(tDiffuse, vUv);
      float l = dot(c.rgb, vec3(0.2126, 0.7152, 0.0722));
      c.rgb = mix(vec3(l), c.rgb, saturation) + lift;
      c.rgb = pow(max(c.rgb, 0.0) / 0.18, vec3(contrast)) * 0.18 * tint;
      vec2 d = vUv - 0.5;
      c.rgb *= 1.0 - vignette * smoothstep(0.25, 0.95, dot(d, d) * 2.2);
      gl_FragColor = c;
    }
  `
};

export function createStage(canvas, options = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = options.exposure ?? 1.15;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, 16 / 9, 0.1, 200);

  const pmrem = new THREE.PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  scene.environment = pmrem.fromScene(room, 0.04).texture;
  scene.environmentIntensity = options.environment ?? 0.45;
  room.dispose();
  pmrem.dispose();

  const key = new THREE.DirectionalLight(0xfff0dc, 3.0);
  key.position.set(4, 7, 5);
  key.castShadow = true;
  key.shadow.mapSize.set(4096, 4096);
  const sc = key.shadow.camera;
  sc.left = -13; sc.right = 13; sc.top = 12; sc.bottom = -12; sc.near = 1; sc.far = 40;
  key.shadow.normalBias = 0.03;
  key.shadow.radius = 5;
  key.shadow.intensity = 0.7;
  scene.add(key, key.target);
  const fill = new THREE.HemisphereLight(0xdfe9ff, 0x8a7f72, 0.9);
  scene.add(fill);
  const rim = new THREE.DirectionalLight(0x9fc4ff, 1.6);
  rim.position.set(-5, 4, -6);
  scene.add(rim);

  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(16, 9, { type: THREE.HalfFloatType, samples: 4 }));
  composer.addPass(new RenderPass(scene, camera));
  let gtao = null;
  if (options.ao !== false) {
    gtao = new GTAOPass(scene, camera, 16, 9);
    gtao.updateGtaoMaterial({ radius: 0.45, distanceExponent: 1.4, thickness: 1.2, scale: 1.15, samples: 16 });
    gtao.blendIntensity = options.ao ?? 0.9;
    composer.addPass(gtao);
  }
  const bokeh = new BokehPass(scene, camera, { focus: 4, aperture: 0.004, maxblur: 0.008 });
  composer.addPass(bokeh);
  const bloom = new UnrealBloomPass(new THREE.Vector2(16, 9), 0.07, 0.5, 1.15);
  composer.addPass(bloom);
  const grade = new ShaderPass(GradeShader);
  composer.addPass(grade);
  composer.addPass(new OutputPass());

  function resize(width, height, pixelRatio = 1) {
    renderer.setPixelRatio(pixelRatio);
    renderer.setSize(width, height, false);
    composer.setPixelRatio(pixelRatio);
    composer.setSize(width, height);
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
  }

  return {
    renderer, scene, camera, composer, key, fill, rim, bokeh, grade, gtao, bloom, resize,
    setFocus(distance, aperture) {
      bokeh.uniforms.focus.value = distance;
      if (aperture !== undefined) bokeh.uniforms.aperture.value = aperture;
    },
    render() { composer.render(); }
  };
}
