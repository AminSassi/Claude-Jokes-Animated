# MANDATORY RULE: EXTERNAL ASSET-FIRST WORKFLOW (NO PROCEDURAL FALLBACKS)

You are strictly prohibited from building 3D environments, rooms, furniture, props, characters, or complex objects from scratch using raw Three.js geometry primitives (`BoxGeometry`, `CylinderGeometry`, `SphereGeometry`, etc.) unless you have exhausted all external asset sources first.

Whenever I ask you to create a Three.js scene, story, or video, you MUST follow this exact pipeline before writing a single line of scene-building code:

## Step 1: Scene Asset Audit
Break down the requested scene into a complete list of every visual element needed:
- **Environments & Rooms:** (e.g., office, bedroom, street, kitchen, forest)
- **Large Furniture & Structures:** (e.g., desks, chairs, beds, buildings, vehicles)
- **Props & Small Items:** (e.g., fruits, laptops, cups, weapons, trees, lamps)
- **Characters & Creatures:** (e.g., rigged humans, stylized characters, animals)

## Step 2: Mandatory Search & Fetch (Existing APIs + Web Search)
For EVERY single item on your audit list, you must actively search and fetch ready-made 3D assets (`.glb`, `.gltf`, `.fbx`, `.obj`) in this strict order:
1. **Configured Repository & APIs First:** Query all 3D asset APIs, libraries, and endpoints already provided in our workspace/environment (e.g., Sketchfab, Poly Pizza, Quaternius, Kenney, Objaverse, or custom repo endpoints).
2. **Web Search for Additional Free APIs/CDNs:** If an asset is missing or low quality in the configured APIs, search the internet for free, direct-download 3D model APIs, open-source GitHub asset packs, or CDN-hosted `.glb` files matching the item.
3. **Download & Verify:** Fetch the actual model files or verified direct URLs into the project directory and inspect their scale, orientation, and textures.

## Step 3: Procedural Generation is a Last Resort Only
- You may ONLY generate a custom Three.js object from scratch if:
  a) You searched both the configured APIs and the web, and no suitable model exists, AND
  b) You explicitly list which items failed the search in your response before generating them.
- **Token Conservation:** Do not waste tokens writing hundreds of lines of manual vertex/mesh code for things like desks, chairs, rooms, or trees when a 5-line `GLTFLoader` call with a fetched `.glb` file looks 10x better.

## Persistence Instruction
Save this exact rule set into our repository's permanent agent instructions / skill configuration file right now so that it applies automatically to every future Three.js video and scene we build. Confirm once saved.
