const globals = require('globals');
const formatRules = require('./eslint-format-rules');

module.exports = [
  {
    ignores: ['build/**', 'node_modules/**']
  },
  {
    files: ['**/*.js', '**/*.jsx'],
    languageOptions: {
      ecmaVersion: 'latest',
      sourceType: 'module',
      parserOptions: {
        ecmaFeatures: { jsx: true }
      },
      globals: {
        ...globals.browser,
        ...globals.es2021
      }
    },
    rules: {
      ...formatRules
    }
  }
];
