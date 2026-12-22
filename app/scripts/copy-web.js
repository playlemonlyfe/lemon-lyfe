// Copies the built game (build/game.html, made by src/build_standalone.py) into www/, which Capacitor packages into the app.
const fs = require('fs'), path = require('path');
const src = path.join(__dirname, '..', '..', 'build', 'game.html'), out = path.join(__dirname, '..', 'www');
fs.mkdirSync(out, { recursive: true });
const html = fs.readFileSync(src, 'utf8');
fs.writeFileSync(path.join(out, 'index.html'), html);
console.log('copied game into www/ (' + Math.round(html.length / 1024) + ' KB)');
