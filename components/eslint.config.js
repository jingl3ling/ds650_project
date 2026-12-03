import reactHooks from 'eslint-plugin-react-hooks';

export default [
  {
    files: ['src/**/*.js', 'vite.config.js'],
    plugins: { 'react-hooks': reactHooks },
    rules: {
      'no-undef': 'error',
      'no-unused-vars': 'error',
      'react-hooks/rules-of-hooks': 'error',
      'react-hooks/exhaustive-deps': 'error',
    },
  },
];
