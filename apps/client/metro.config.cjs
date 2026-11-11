const path = require('path');
const { getDefaultConfig } = require('expo/metro-config');
const config = getDefaultConfig(__dirname);
if (!config.resolver.assetExts.includes('glb')) config.resolver.assetExts.push('glb');

// three >= 0.187 ships `build/three.cjs` as a shim that calls Node's `process.emitWarning`, which React Native
// lacks ("undefined is not a function" on device). @react-three/fiber's CJS build requires 'three', so resolve
// the bare specifier to the ES module build on every platform.
const threeModule = path.join(__dirname, 'node_modules/three/build/three.module.js');
const resolveRequest = config.resolver.resolveRequest;
config.resolver.resolveRequest = (context, moduleName, platform) => {
  if (moduleName === 'three') return { type: 'sourceFile', filePath: threeModule };
  return (resolveRequest ?? context.resolveRequest)(context, moduleName, platform);
};
module.exports = config;
