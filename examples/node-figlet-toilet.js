#!/usr/bin/env node
'use strict';
const fs = require('fs');
const figlet = require('figlet');

console.log('=== node figlet (Hello) ===');
try {
  const out = figlet.textSync('Hello', { horizontalLayout: 'default' });
  console.log(out);
  fs.writeFileSync('examples/out-node-figlet.txt', out + '\n', 'utf8');
} catch (err) {
  console.error('figlet (node) failed', err);
  process.exit(1);
}

console.log('\n=== node toilet (fallback using figlet) ===');
try {
  const out2 = figlet.textSync('Hello', { font: 'Standard' });
  console.log(out2);
  fs.writeFileSync('examples/out-node-toilet.txt', out2 + '\n', 'utf8');
} catch (err) {
  console.error('toilet (node fallback) failed', err);
  process.exit(1);
}
