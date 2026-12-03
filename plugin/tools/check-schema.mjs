/**
 * diagram-kit 插件的 schema 自检：作者期规则 + 运行时输出形状。
 *
 * DSH 对 tool 输出 schema 用的是受限 JSON Schema 子集（app.asar 里的
 * lib/types/json-schema.js），其中最容易踩的一条是：
 *   **每个 type:"object" 节点都必须显式写 additionalProperties: true|false**
 * 少写一个，插件在注册工具时就会抛 JsonSchemaError，进而让新会话创建失败。
 *
 * 运行：node tools/check-schema.mjs
 */
import { readFile } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const dir = process.argv[2] ?? join(HERE, '..');
const src = await readFile(join(dir, 'index.js'), 'utf8');
const CONSTRAINT = new Set(['type', 'oneOf', 'properties', 'required', 'additionalProperties', 'items', 'enum', 'const']);
const ANNOTATION = new Set(['description', 'title', 'default', 'examples']);
const TYPES = new Set(['string', 'number', 'integer', 'boolean', 'null', 'array', 'object', 'json']);
const ONE_OF_SIBLINGS = ['properties', 'required', 'additionalProperties', 'items', 'enum', 'const'];

const problems = [];

function check(schema, path, allowRequired) {
  if (schema === null || typeof schema !== 'object' || Array.isArray(schema)) {
    problems.push(`${path} 必须是 schema 对象`);
    return;
  }
  for (const key of Object.keys(schema)) {
    if (CONSTRAINT.has(key)) continue;
    if (ANNOTATION.has(key)) continue;
    if (key === 'required' && allowRequired) continue;
    problems.push(`${path}.${key} 不是受支持的关键字`);
  }

  if (Object.hasOwn(schema, 'oneOf')) {
    if (Object.hasOwn(schema, 'type')) problems.push(`${path} 不能同时声明 type 与 oneOf`);
    for (const sib of ONE_OF_SIBLINGS) {
      if (Object.hasOwn(schema, sib)) problems.push(`${path}.${sib} 不能与 oneOf 并列`);
    }
    if (!Array.isArray(schema.oneOf) || schema.oneOf.length < 2) {
      problems.push(`${path}.oneOf 至少两个分支`);
    } else {
      schema.oneOf.forEach((branch, i) => check(branch, `${path}.oneOf[${i}]`, false));
    }
    return;
  }

  const type = schema.type;
  if (!TYPES.has(type)) {
    problems.push(`${path}.type 非法: ${String(type)}`);
    return;
  }

  if (type === 'object') {
    if (typeof schema.additionalProperties !== 'boolean') {
      problems.push(`${path}.additionalProperties 必须显式写 true/false（DSH 会直接拒绝）`);
    }
    const props = schema.properties;
    if (props !== undefined) {
      if (props === null || typeof props !== 'object' || Array.isArray(props)) {
        problems.push(`${path}.properties 必须是对象`);
      } else {
        for (const [key, child] of Object.entries(props)) {
          check(child, `${path}.properties.${key}`, true);
        }
      }
    }
    if (schema.required !== undefined && !Array.isArray(schema.required)) {
      problems.push(`${path}.required 必须是字符串数组（属性级 required:true 由编译器转换）`);
    }
    return;
  }

  if (type === 'array') {
    if (schema.items !== undefined) check(schema.items, `${path}.items`, false);
    return;
  }

  // 标量
  if (schema.items !== undefined) problems.push(`${path}.items 只能用于 array`);
  if (schema.properties !== undefined) problems.push(`${path}.properties 只能用于 object`);
  if (schema.additionalProperties !== undefined) problems.push(`${path}.additionalProperties 只能用于 object`);
  if (schema.required !== undefined && !allowRequired) {
    problems.push(`${path}.required 不能出现在标量根节点`);
  }
  if (schema.required !== undefined && allowRequired && schema.required !== true) {
    problems.push(`${path}.required 只能是 true`);
  }
  if (schema.enum !== undefined && (!Array.isArray(schema.enum) || schema.enum.length === 0)) {
    problems.push(`${path}.enum 必须是非空数组`);
  }
}



// ---------- 作者期规则：遍历 4 个输出 schema ----------

const names = [...src.matchAll(/const ([A-Z_]+_OUTPUT) = \{/g)].map((m) => m[1]);
for (const schemaName of names) {
  check(extract(schemaName), schemaName, false);
}

// ---------- 运行时输出形状 ----------

function extract(name) {
  const marker = `const ${name} = `;
  const start = src.indexOf(marker) + marker.length;
  let depth = 0;
  let end = start;
  for (; end < src.length; end += 1) {
    if (src[end] === '{') depth += 1;
    else if (src[end] === '}') {
      depth -= 1;
      if (depth === 0) {
        end += 1;
        break;
      }
    }
  }
  // eslint-disable-next-line no-eval
  return eval(`(${src.slice(start, end)})`);
}

function compile(node) {
  if (!node || typeof node !== 'object') return node;
  if (Array.isArray(node.oneOf)) return { oneOf: node.oneOf.map(compile) };
  const out = { type: node.type };
  if (node.enum) out.enum = node.enum;
  if (node.const !== undefined) out.const = node.const;
  if (node.type === 'array') out.items = compile(node.items);
  if (node.type === 'object') {
    out.additionalProperties = node.additionalProperties;
    const props = {};
    const required = [];
    for (const [k, v] of Object.entries(node.properties ?? {})) {
      props[k] = compile(v);
      if (v?.required === true) required.push(k);
    }
    out.properties = props;
    if (required.length) out.required = required;
  }
  return out;
}

function typeOf(v) {
  if (v === null) return 'null';
  if (Array.isArray(v)) return 'array';
  if (Number.isInteger(v)) return 'integer';
  return typeof v;
}

function matchesType(value, type) {
  if (type === 'number') return typeof value === 'number';
  if (type === 'integer') return Number.isInteger(value);
  if (type === 'array') return Array.isArray(value);
  if (type === 'object') return value !== null && typeof value === 'object' && !Array.isArray(value);
  if (type === 'null') return value === null;
  return typeof value === type;
}

function validate(value, schema, path, errs) {
  if (schema.oneOf) {
    const hits = schema.oneOf.filter((s) => {
      const tmp = [];
      validate(value, s, path, tmp);
      return tmp.length === 0;
    });
    if (hits.length !== 1) errs.push(`${path} 不匹配任何/多个 oneOf 分支`);
    return;
  }
  if (!matchesType(value, schema.type)) {
    errs.push(`${path} 期望 ${schema.type}，实得 ${typeOf(value)}`);
    return;
  }
  if (schema.enum && !schema.enum.includes(value)) errs.push(`${path} 不在 enum 内`);
  if (schema.const !== undefined && value !== schema.const) errs.push(`${path} 与 const 不符`);
  if (schema.type === 'array') {
    value.forEach((item, i) => validate(item, schema.items, `${path}[${i}]`, errs));
  }
  if (schema.type === 'object') {
    for (const key of schema.required ?? []) {
      if (!Object.hasOwn(value, key)) errs.push(`${path}.${key} 缺失（required）`);
    }
    for (const [key, v] of Object.entries(value)) {
      const child = schema.properties?.[key];
      if (!child) {
        if (schema.additionalProperties === false) errs.push(`${path}.${key} 未声明（additionalProperties=false）`);
        continue;
      }
      validate(v, child, `${path}.${key}`, errs);
    }
  }
}

const schemas = {
  render: compile(extract('RENDER_OUTPUT')),
  templates: compile(extract('LIST_OUTPUT')),
  template: compile(extract('TEMPLATE_OUTPUT')),
  check: compile(extract('CHECK_OUTPUT')),
};

const fixtures = {
  render: [
    { path: 'a.png', width: 1, height: 2, scale: 2, bytes: 10, check: null },
    { path: 'a.png', width: 1, height: 2, scale: 2, bytes: 10, check: { errors: 0, warnings: 1, passed: true } },
    { path: 'a.png', width: 1, height: 2, scale: 2, bytes: 10,
      check: { errors: -1, warnings: -1, passed: false, note: 'python missing' } },
  ],
  templates: [{ themes: ['blue', 'red'], templates: [{ name: 'arch_layers', description: '分层架构' }] }],
  template: [{ template: 'arch_layers', theme: 'blue', png: 'x.png', log: 'OK x.png' }],
  check: [{ errors: 0, warnings: 0, passed: true, report: '' }],
};

let bad = 0;
for (const [name, list] of Object.entries(fixtures)) {
  for (const value of list) {
    const errs = [];
    validate(value, schemas[name], name, errs);
    if (errs.length) {
      bad += 1;
      console.error(`❌ ${name}:`, errs.join('; '));
    }
  }
}

const negErrs = [];
validate({ template: 'a', theme: 'blue', png: 'x' }, schemas.template, 'template', negErrs);
const negOk = negErrs.length > 0;

if (problems.length) {
  console.error(`❌ ${problems.length} 处 schema 定义问题：`);
  for (const p of problems) console.error('  -', p);
  process.exitCode = 1;
}

if (bad === 0 && negOk && problems.length === 0) {
  console.log(`✅ ${names.length} 个输出 schema 符合 DSH 子集；运行时形状一致；反例（缺 log）被正确拒绝`);
} else {
  console.error(`❌ schema 问题 ${problems.length} 处；运行时形状失败 ${bad} 项；反例是否被拒绝: ${negOk}`);
  process.exitCode = 1;
}
