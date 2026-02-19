const fs = require('fs');
const path = require('path');

const src = path.join(__dirname, '..', 'examples', 'web-ui');
const dest = path.join(__dirname, '..', 'docs');

function copyFile(srcFile, destFile) {
  fs.copyFileSync(srcFile, destFile);
  console.log('copied', srcFile, '->', destFile);
}

function copyDir(srcDir, destDir) {
  if (!fs.existsSync(destDir)) fs.mkdirSync(destDir, { recursive: true });
  for (const entry of fs.readdirSync(srcDir, { withFileTypes: true })) {
    const srcPath = path.join(srcDir, entry.name);
    const destPath = path.join(destDir, entry.name);
    if (entry.isDirectory()) copyDir(srcPath, destPath);
    else copyFile(srcPath, destPath);
  }
}

copyDir(src, dest);
console.log('done');
