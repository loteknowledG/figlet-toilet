'use strict';
const figlet = require('figlet');

function check(name, str) {
  const lines = str.split('\n').length;
  if (lines < 2) {
    console.error(`${name} output looks wrong (too few lines)`);
    process.exit(1);
  }
  console.log(`${name}: OK (lines=${lines})`);
}

figlet.text('Test', (err, data) => {
  if (err) { console.error(err); process.exit(1); }
  check('node-figlet', data);
  const toilet = figlet.textSync('Test');
  check('node-toilet-fallback', toilet);
  console.log('All node tests passed ✅');
});
