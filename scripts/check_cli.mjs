// Shared input conventions for the Playwright checks.
import { createRequire } from 'node:module';
import path from 'node:path';

export function deckIndex(input) {
  return /\.html?$/i.test(input) ? path.resolve(input) : path.resolve(input, 'index.html');
}

export function loadChromium(explicit, fallback = process.cwd()) {
  const root = path.resolve(explicit || process.env.PLAYWRIGHT_ROOT || fallback);
  // Node skips appending node_modules when the directory itself already has that name.
  const from = createRequire(path.join(root, 'playwright-loader.cjs'));
  try {
    return from('playwright').chromium;
  } catch (error) {
    throw new Error(`无法从 ${root} 加载 playwright。用 --playwright <node_modules 或其父目录> 指定。`, { cause: error });
  }
}

export function browserCheckArgs() {
  const argv = process.argv.slice(2);
  const position = argv.indexOf('--playwright');
  try {
    let root;
    if (position >= 0) {
      root = argv[position + 1];
      if (!root || root.startsWith('--')) throw new Error('--playwright 缺少路径');
      argv.splice(position, 2);
    }
    if (!argv[0] || argv[0].startsWith('--')) throw new Error('请指定 deck 目录或 index.html');
    const input = argv.shift();
    return { argv, index: deckIndex(input), chromium: loadChromium(root) };
  } catch (error) {
    console.error(error.message);
    process.exit(2);
  }
}
