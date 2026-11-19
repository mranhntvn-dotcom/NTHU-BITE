const { defineConfig } = require('eslint/config');
const expoConfig = require('eslint-config-expo/flat');
module.exports = defineConfig([expoConfig, { ignores: ['dist/*', '.expo/*', 'artifacts/**'] }, {
  // SDK 58 (eslint-config-expo 58) turns on the React Compiler hook rules as errors. Existing screens predate
  // them; they stay visible as warnings until each owner migrates their files (see SHARED-EXPO-SDK58 handoff).
  rules: {
    'react-hooks/set-state-in-effect': 'warn',
    'react-hooks/refs': 'warn',
    'react-hooks/purity': 'warn',
    'react-hooks/preserve-manual-memoization': 'warn',
  },
}, {
  // Node-only scripts and tests use Node globals the expo (browser/RN) config does not declare.
  files: ['e2e/**/*.mjs', 'tests/**/*.mjs', '*.cjs'],
  languageOptions: { globals: { Buffer: 'readonly', __dirname: 'readonly', process: 'readonly', require: 'readonly', module: 'readonly' } },
}]);
