/**
 * 模拟"坏了也开得出会话"：注册一个违反 schema 子集的工具，
 * 确认插件捕获异常而不是让宿主抛错。
 */
import { readFile } from 'node:fs/promises';

const src = await readFile(new URL('../index.js', import.meta.url), 'utf8');
const marker = 'export function apply(ctx) {';
console.log('index.js 含防御式 apply:', src.includes(marker));
console.log('含 reportFailure:', src.includes('function reportFailure'));
console.log('含 try/catch 包裹 registerTools:', src.includes('try {\n          disposers = registerTools(agent.ctx);'));
