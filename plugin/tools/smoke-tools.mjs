/**
 * 端到端冒烟测试：用桩版 `@deepseek-ai/dsh-tools` 复现 DSH 的 schema 校验，
 * 验证两件事：
 *   1. 当前 schema 能正常注册 4 个工具；
 *   2. schema 违规时插件自己吞掉异常（不会拖垮新会话），只是没有工具。
 *
 * 运行：node tools/smoke-tools.mjs
 */
import { cp, mkdtemp, mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const PLUGIN = join(HERE, '..');

const STUB = `export class JsonSchemaError extends Error {
  constructor(violations) { super('unsupported JSON schema: ' + violations.join('; ')); this.name = 'JsonSchemaError'; }
}
const TYPES = new Set(['string','number','integer','boolean','null','array','object','json']);
function check(node, path, out) {
  if (!node || typeof node !== 'object') { out.push(path + ' must be a schema object'); return; }
  if (node.oneOf) {
    for (const k of ['properties','required','additionalProperties','items','enum','const'])
      if (Object.hasOwn(node, k)) out.push(path + '.' + k + ' is not supported beside oneOf');
    if (node.type) out.push(path + ' cannot declare both type and oneOf');
    (node.oneOf || []).forEach((b, i) => check(b, path + '.oneOf[' + i + ']', out));
    return;
  }
  if (!TYPES.has(node.type)) { out.push(path + '.type invalid'); return; }
  if (node.type === 'object') {
    if (typeof node.additionalProperties !== 'boolean')
      out.push(path + '.additionalProperties must be explicitly true or false');
    for (const [k, v] of Object.entries(node.properties ?? {})) check(v, path + '.properties.' + k, out);
  } else if (node.type === 'array' && node.items) {
    check(node.items, path + '.items', out);
  }
}
export function defineTool(def) {
  const out = [];
  check(def.output.schema, 'schema', out);
  if (out.length) throw new JsonSchemaError(out);
  return def;
}
`;

function agentStub(registered, warnings) {
  return {
    ctx: {
      tools: { register: (tool) => { registered.push(tool); return () => {}; } },
      effect: (fn) => { fn(); return () => {}; },
    },
  };
}

function hostStub(registered, warnings) {
  const handlers = {};
  return {
    handlers,
    ctx: {
      agents: undefined,
      logger: () => ({ warn: (m) => warnings.push(m) }),
      on: (event, handler) => { handlers[event] = handler; },
    },
  };
}

async function runCase(name, patchSource) {
  const dir = await mkdtemp(join(tmpdir(), 'dk-smoke-'));
  await cp(join(PLUGIN, 'index.js'), join(dir, 'index.js'));
  await cp(join(PLUGIN, 'lib'), join(dir, 'lib'), { recursive: true });
  await cp(join(PLUGIN, 'assets'), join(dir, 'assets'), { recursive: true });

  if (patchSource) {
    const p = join(dir, 'index.js');
    const next = patchSource(await readFile(p, 'utf8'));
    await writeFile(p, next, 'utf8');
  }

  const stubDir = join(dir, 'node_modules', '@deepseek-ai', 'dsh-tools');
  await mkdir(stubDir, { recursive: true });
  await writeFile(join(stubDir, 'package.json'),
    JSON.stringify({ name: '@deepseek-ai/dsh-tools', version: '0.0.0', type: 'module', main: 'index.js' }), 'utf8');
  await writeFile(join(stubDir, 'index.js'), STUB, 'utf8');

  const mod = await import(pathToFileURL(join(dir, 'index.js')).href + `?case=${Date.now()}`);
  const registered = [];
  const warnings = [];
  const host = hostStub(registered, warnings);
  mod.apply(host.ctx);
  host.handlers['agent/created']({ agent: agentStub(registered, warnings) });
  await rm(dir, { recursive: true, force: true });
  return { registered, warnings };
}

let failures = 0;

const good = await runCase('current');
console.log(`当前 schema：注册 ${good.registered.length} 个工具，告警 ${good.warnings.length} 条`);
if (good.registered.length !== 4) { failures += 1; console.error('❌ 期望注册 4 个工具'); }

const broken = await runCase('broken', (src) => {
  const patched = src.replace(
    /check: \{\r?\n      oneOf: \[[\s\S]*?\r?\n      \],\r?\n    \},/,
    "check: { type: 'object' },",
  );
  if (patched === src) throw new Error('坏 schema 补丁没有生效（正则没匹配到）');
  return patched;
});
console.log(`坏 schema：注册 ${broken.registered.length} 个工具，告警：${broken.warnings[0]?.slice(0, 70) ?? '无'}`);
if (broken.registered.length !== 0) { failures += 1; console.error('❌ 坏 schema 竟然注册成功了'); }
if (!broken.warnings.length) { failures += 1; console.error('❌ 坏 schema 没有产出告警（异常可能被吞掉但没记录）'); }

if (failures) {
  console.error(`\n❌ 冒烟测试失败 ${failures} 项`);
  process.exitCode = 1;
} else {
  console.log('\n✅ 正常注册 4 个工具；schema 违规时插件自己降级，不拖垮会话');
}
