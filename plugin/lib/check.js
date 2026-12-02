/** 质检：调用 skill 同源脚本 scripts/check_svg.py。 */
import { execFile } from 'node:child_process';
import { existsSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
export const CHECK_SCRIPT = join(HERE, '..', 'assets', 'scripts', 'check_svg.py');

/**
 * @param {{paths: string[], maxNodes?: number, strict?: boolean, python?: string}} opts
 * @returns {Promise<{errors:number, warnings:number, passed:boolean, report:string}>}
 */
export function checkDiagrams(opts) {
  const paths = (opts.paths || []).filter(Boolean);
  if (paths.length === 0) return Promise.reject(new Error('pass at least one .svg path'));
  for (const p of paths) {
    if (!existsSync(p)) return Promise.reject(new Error(`file not found: ${p}`));
  }
  if (!existsSync(CHECK_SCRIPT)) {
    return Promise.reject(new Error(`check_svg.py missing in plugin assets: ${CHECK_SCRIPT}`));
  }

  const args = [CHECK_SCRIPT, ...paths];
  if (opts.maxNodes) args.push('--max-nodes', String(opts.maxNodes));
  if (opts.strict) args.push('--strict');

  const python = opts.python || process.env.DSH_DIAGRAM_PYTHON || 'python';
  return new Promise((resolve, reject) => {
    execFile(python, args, { timeout: 120_000, windowsHide: true, maxBuffer: 1 << 22 }, (err, stdout, stderr) => {
      const report = (stdout || '').toString();
      if (err && err.code === 'ENOENT') {
        reject(new Error(`Python not found ("${python}"); pass the "python" argument or set DSH_DIAGRAM_PYTHON`));
        return;
      }
      // check_svg.py 有 error 时会返回 1，这属于“有问题”而不是执行失败
      const tail = /合计：(\d+)\s*error\s*\/\s*(\d+)\s*warn/.exec(report);
      if (!tail) {
        reject(new Error(`check failed: ${(stderr || report || '').toString().slice(-400)}`));
        return;
      }
      const errors = Number(tail[1]);
      const warnings = Number(tail[2]);
      resolve({ errors, warnings, passed: errors === 0, report });
    });
  });
}
