/**
 * SVG/HTML -> PNG.
 *
 * 实现说明：渲染通过插件自带的 Python 渲染脚本（assets/scripts/render_svg.py）完成。
 * 不用 Node 直接 spawn Edge，是因为 Windows 上 Node execFile + Edge 会因路径含空格、
 * 以及 Edge 子进程持有控制台句柄而挂住（实测）；Python 的 subprocess 处理这两种情况都稳定。
 */
import { execFile } from 'node:child_process';
import { mkdtemp, readFile, rm, stat, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

import { checkDiagrams } from './check.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const RENDER_SCRIPT = join(HERE, '..', 'assets', 'scripts', 'render_svg.py');

function run(cmd, args, timeoutMs = 120_000) {
  return new Promise((res, rej) => {
    execFile(cmd, args, { timeout: timeoutMs, windowsHide: true, maxBuffer: 1 << 22 }, (err, stdout, stderr) => {
      if (err) {
        const detail = (stderr || stdout || err.message || '').toString().trim().slice(-500);
        rej(new Error(`${cmd} failed: ${detail}`));
        return;
      }
      res({ stdout: stdout?.toString() ?? '', stderr: stderr?.toString() ?? '' });
    });
  });
}

/**
 * @param {{svg?:string, html?:string, output:string, width?:number, height?:number,
 *          scale?:number, python?:string}} opts
 */
export async function renderDiagram(opts) {
  const { svg, html, output } = opts;
  if (!svg && !html) throw new Error('provide svg (or html together with width/height)');
  if (!output) throw new Error('output (png path) is required');

  const dir = await mkdtemp(join(tmpdir(), 'dsh-diagram-'));
  try {
    let input;
    if (svg) {
      input = join(dir, 'diagram.svg');
      await writeFile(input, svg, 'utf8');
    } else {
      input = join(dir, 'diagram.html');
      await writeFile(input, html, 'utf8');
      if (!opts.width || !opts.height) throw new Error('html input requires width and height');
    }

    const outPath = resolve(output);
    const args = [RENDER_SCRIPT, input, '-o', outPath];
    if (opts.scale) args.push('--scale', String(opts.scale));
    if (opts.width) args.push('--width', String(opts.width));
    if (opts.height) args.push('--height', String(opts.height));

    const python = opts.python || process.env.DSH_DIAGRAM_PYTHON || 'python';
    let stdout = '';
    try {
      ({ stdout } = await run(python, args));
    } catch (e) {
      if (/ENOENT|not recognized|不是内部或外部命令/i.test(e.message)) {
        throw new Error(
          `Python not found ("${python}"). diagram_render renders through the bundled Python script; ` +
            'install Python 3 or pass the "python" argument with its executable path.',
        );
      }
      throw e;
    }

    const info = await stat(outPath);
    const png = await readFile(outPath);
    const magic = png.subarray(1, 4).toString('ascii');
    if (magic !== 'PNG') throw new Error(`rendered file is not a PNG (magic=${magic})`);

    // 渲染脚本输出形如：OK  path  (1600x900 @2.0x, 176 KB)
    const dims = /\((\d+)x(\d+) @([\d.]+)x/.exec(stdout || '');

    let check = null;
    if (opts.check !== false && svg) {
      try {
        // render_svg.py 会把 a11y 契约写回输入文件，这里复用同一份内容做质检
        const svgPath = join(dir, 'check.svg');
        const finalSvg = await readFile(input, 'utf8');
        await writeFile(svgPath, finalSvg, 'utf8');
        const r = await checkDiagrams({ paths: [svgPath], python: opts.python });
        check = { errors: r.errors, warnings: r.warnings, passed: r.passed };
      } catch (e) {
        check = { errors: -1, warnings: -1, passed: false, note: String(e.message || e).slice(0, 200) };
      }
    }

    return {
      path: outPath,
      width: dims ? Number(dims[1]) : (opts.width ?? 0),
      height: dims ? Number(dims[2]) : (opts.height ?? 0),
      scale: dims ? Number(dims[3]) : (opts.scale ?? 2),
      bytes: info.size,
      check,
    };
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
}
