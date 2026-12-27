// Build the interactive overlay from a released tree, never from uncommitted
// files or from the current tip of a branch. No extension build scripts run.
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const revision = '385de6365572dbb9c2c2b64c116cbb168fb9a3bc';
const repository = 'https://github.com/daichan132/Youtube-Live-Chat-Fullscreen.git';
const sibling = fileURLToPath(new URL('../../Youtube-Live-Chat-Fullscreen', import.meta.url));
export const extension = fileURLToPath(new URL('../.extension/', import.meta.url));

export function prepareExtension() {
  const stamp = join(extension, 'revision');
  if (existsSync(stamp) && readFileSync(stamp, 'utf8') === revision) return;

  let source = sibling;
  let temporary;
  try {
    try {
      execFileSync('git', ['-C', source, 'cat-file', '-e', revision], { stdio: 'ignore' });
    } catch {
      temporary = mkdtempSync(join(tmpdir(), 'ylc-'));
      source = temporary;
      execFileSync('git', ['init', '-q', '--bare', source]);
      execFileSync('git', ['-C', source, 'remote', 'add', 'origin', repository]);
      execFileSync('git', ['-C', source, 'fetch', '--quiet', '--depth=1', '--filter=blob:none', 'origin', revision]);
    }

    const tree = execFileSync('git', [
      '-C', source, 'archive', revision, 'LICENSE', 'shared', 'entrypoints/content', 'entrypoints/settings',
      ':(exclude)**/*.spec.*',
    ], { maxBuffer: 8 * 1024 * 1024 });
    mkdirSync(extension, { recursive: true });
    execFileSync('tar', ['-xf', '-', '-C', extension], { input: tree });
    writeFileSync(stamp, revision);
  } finally {
    if (temporary) rmSync(temporary, { recursive: true, force: true });
  }
}
