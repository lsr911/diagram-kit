/** Template discovery and execution (delegates to the bundled Python templates). */
import { spawn } from 'node:child_process';
import { readdir, readFile } from 'node:fs/promises';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
export const ASSETS = join(HERE, '..', 'assets');
export const TEMPLATES = join(ASSETS, 'templates');

// 本表由 tools/gen_descriptions.py 从 tools/catalog_meta.py 生成，不要手改。
const DESCRIPTIONS = {
  arch_layers: '分层架构图（层标题 + 每层卡片 + 层内箭头）',
  c4_context: 'C4 系统上下文图（外部角色与系统）',
  c4_container: 'C4 Container 图（系统内可部署单元 + 外部依赖）',
  deployment: '部署拓扑图（分区 + 节点 + 链路）',
  sharding: '一致性哈希环（加节点只迁移 1/N，附前后归属对照）',
  component_dependency: '组件依赖图（强/弱依赖）',
  dfd: '数据流图（实体-处理-存储）',
  data_lineage: '数据血缘（源表 → 明细 → 汇总 → 应用，标出影响面）',
  rag_pipeline: 'RAG / LLM 链路图（离线入库 + 在线问答，参数与兜底）',
  event_flow: '事件流 / 消息流图',
  architecture_delta: '架构演进对比（Before/After）',
  service_blueprint: '服务蓝图（可见线）',
  db_schema: '数据库表结构（索引/约束）',
  uml_class: 'UML 类图',
  api_contract: 'API 契约卡（请求/响应、错误码、鉴权限流、变更兼容性）',
  er_diagram: 'ER 数据模型',
  swimlane: '泳道流程图（角色 × 阶段）',
  sequence: '链路时序（步骤 + 耗时 + 问题标注）',
  uml_sequence: 'UML 接口调用时序图（生命线 + 消息）',
  state_machine: '状态机（显式边路径，不穿框）',
  decision_tree: '决策树 / 排查路径',
  flywheel: '飞轮 / 循环图',
  user_journey: '用户旅程图（阶段 × 情绪）',
  kanban: '看板（WIP 限制 / 阻塞）',
  oncall_roster: '值班表（按月网格，主/备双人 + 周一切换）',
  flowchart: '通用流程图（起止 + 处理 + 判定菱形分支）',
  test_pyramid: '测试金字塔（分层策略 + 用例占比与耗时）',
  agent_loop: 'Agent 循环图（ReAct：规划 → 调工具 → 观察 → 评估 + 硬预算）',
  ci_pipeline: 'CI/CD 流水线阶段图（阶段 + 门禁 + 失败占比）',
  bars_compare: '柱状对比 + 堆叠占比条',
  box_plot: '延迟箱线图（P25~P99 分位 + SLO 标尺）',
  grouped_bar: '分组柱状图（多期对比）',
  waterfall: '瀑布图（起点 → 各贡献项 → 终点）',
  sankey: '桑基图（流量 / 成本拆解）',
  line_trend: '趋势折线图（指标随时间）',
  radar: '雷达图（多维评分对比）',
  radar_baseline: '雷达图 + 基线对比',
  heatmap: '热力图（矩阵分布 / 密度）',
  calendar_heatmap: '日历热力图（一屏看一个季度，按天着色）',
  capacity_gauge: '容量水位图（阈值带）',
  capacity_plan: '容量规划曲线（可承载 QPS × 月成本，标推荐档位）',
  error_budget: '错误预算燃尽图（剩余预算 + 耗尽预测 + 理想节奏）',
  kpi_cards: '关键指标数字卡（4~6 张大数字）',
  treemap: '矩形树图（占比）',
  donut: '环形占比图（单色阶 + 一个焦点色，中心放总量）',
  funnel: '漏斗 / 转化率',
  fishbone: '鱼骨图（根因分析）',
  pareto: '帕累托图（降序柱 + 累计占比线，标出关键少数）',
  slope: '斜率图（改造前后同一指标的变化）',
  timeline: '竖向时间轴（里程碑 / 优化历程）',
  release_timeline: '版本演进时间线',
  gantt: '甘特条（阶段排期 / 进度）',
  matrix_compare: '对比矩阵（✓/✗/△ 自动上色）',
  adr_card: 'ADR 决策记录（选项对比 + 结论 + 代价与推翻条件）',
  raci_matrix: 'RACI 矩阵（任务 × 角色：R/A/C/I 自动上色）',
  priority_matrix: '优先级散点矩阵',
  swot: 'SWOT 分析（优势/劣势/机会/威胁四象限 + 落动作）',
  risk_matrix: '风险矩阵（概率 × 影响）',
  tree: '树状分类图（能力地图 / 模块树）',
  wbs: 'WBS 工作分解结构（目标 → 阶段 → 工作包 + 人天）',
  story_map: '用户故事地图（旅程阶段 × 发布切片，标出 MVP 线）',
  sipoc: 'SIPOC 图（供应商 / 输入 / 过程 / 输出 / 客户，五列对齐）',
  org_chart: '组织架构图（汇报线）',
};

const NAMES_EN = {
  arch_layers: 'Layered architecture',
  c4_context: 'C4 context',
  c4_container: 'C4 container',
  deployment: 'Deployment topology',
  sharding: 'Consistent-hashing ring',
  component_dependency: 'Component dependencies',
  dfd: 'Data flow (DFD)',
  data_lineage: 'Data lineage',
  rag_pipeline: 'RAG pipeline',
  event_flow: 'Event flow',
  architecture_delta: 'Architecture delta',
  service_blueprint: 'Service blueprint',
  db_schema: 'Table schema',
  uml_class: 'UML class',
  api_contract: 'API contract',
  er_diagram: 'ER model',
  swimlane: 'Swimlane',
  sequence: 'Request sequence',
  uml_sequence: 'UML sequence',
  state_machine: 'State machine',
  decision_tree: 'Decision tree',
  flywheel: 'Flywheel',
  user_journey: 'User journey',
  kanban: 'Kanban board',
  oncall_roster: 'On-call roster',
  flowchart: 'Flowchart',
  test_pyramid: 'Test pyramid',
  agent_loop: 'Agent loop',
  ci_pipeline: 'CI/CD pipeline',
  bars_compare: 'Bar comparison',
  box_plot: 'Latency box plot',
  grouped_bar: 'Grouped bars',
  waterfall: 'Waterfall',
  sankey: 'Sankey',
  line_trend: 'Trend line',
  radar: 'Radar',
  radar_baseline: 'Radar vs baseline',
  heatmap: 'Heatmap matrix',
  calendar_heatmap: 'Calendar heatmap',
  capacity_gauge: 'Capacity gauge',
  capacity_plan: 'Capacity planning',
  error_budget: 'Error budget burn-down',
  kpi_cards: 'KPI cards',
  treemap: 'Treemap',
  donut: 'Donut',
  funnel: 'Funnel',
  fishbone: 'Fishbone',
  pareto: 'Pareto',
  slope: 'Slope chart',
  timeline: 'Timeline',
  release_timeline: 'Release timeline',
  gantt: 'Gantt',
  matrix_compare: 'Comparison matrix',
  adr_card: 'ADR record',
  raci_matrix: 'RACI matrix',
  priority_matrix: 'Priority matrix',
  swot: 'SWOT',
  risk_matrix: 'Risk matrix',
  tree: 'Tree',
  wbs: 'WBS',
  story_map: 'Story map',
  sipoc: 'SIPOC',
  org_chart: 'Org chart',
};

const DESCRIPTIONS_EN = {
  arch_layers: 'Layers with cards inside each layer and arrows between them',
  c4_context: 'C4 system context (external actors and systems)',
  c4_container: 'C4 container (deployable units inside the boundary)',
  deployment: 'Deployment topology (zones, nodes, traffic paths)',
  sharding: 'Consistent-hashing ring (adding a node moves only 1/N)',
  component_dependency: 'Component dependency graph with call directions',
  dfd: 'Data flow (entities, processes, stores)',
  data_lineage: 'Data lineage (source to mart to dashboard, with blast radius)',
  rag_pipeline: 'RAG / LLM pipeline (offline ingest + online answering, knobs and fallbacks)',
  event_flow: 'Event flow between producers, bus and consumers',
  architecture_delta: 'Architecture before vs after a change',
  service_blueprint: 'Service blueprint (front stage, back stage, support)',
  db_schema: 'Table schema with keys and relations',
  uml_class: 'UML class diagram (attributes, methods, relations)',
  api_contract: 'API contract card (request/response, error codes, auth, compatibility)',
  er_diagram: 'ER model (entities, cardinality, attributes)',
  swimlane: 'Swimlane process by role and stage',
  sequence: 'Request sequence with per-step latency',
  uml_sequence: 'UML sequence (participants and messages)',
  state_machine: 'State machine with explicit transition points',
  decision_tree: 'Decision tree with yes/no branches',
  flywheel: 'Flywheel loop (steps that reinforce each other)',
  user_journey: 'User journey (stages, feelings, pain points)',
  kanban: 'Kanban board (columns, cards, WIP limits)',
  oncall_roster: 'On-call roster (month grid, primary and backup, weekly handover)',
  flowchart: 'Flowchart with decision branches',
  test_pyramid: 'Test pyramid (layers, case share, run cost, anti-pattern)',
  agent_loop: 'Agent loop (plan, act, observe, evaluate)',
  ci_pipeline: 'CI/CD pipeline (stages, gates, failure rates)',
  bars_compare: 'Bar comparison plus a stacked share bar',
  box_plot: 'Latency box plot (P25-P99 against an SLO line)',
  grouped_bar: 'Grouped bars comparing several periods',
  waterfall: 'Waterfall (start, contributions, end)',
  sankey: 'Sankey (flow volumes between stages)',
  line_trend: 'Trend line over time',
  radar: 'Radar chart across dimensions',
  radar_baseline: 'Radar chart against a baseline',
  heatmap: 'Heatmap matrix (values written into cells)',
  calendar_heatmap: 'Calendar heatmap (one cell per day, a quarter at a glance)',
  capacity_gauge: 'Capacity gauge with threshold bands',
  capacity_plan: 'Capacity planning curve (capacity vs monthly cost, recommended tier)',
  error_budget: 'Error budget burn-down (remaining budget, exhaustion projection)',
  kpi_cards: 'KPI cards with the headline numbers',
  treemap: 'Treemap (area equals share)',
  donut: 'Donut (one hue ramp plus a single focus slice)',
  funnel: 'Funnel with conversion at each stage',
  fishbone: 'Fishbone (cause categories and candidate causes)',
  pareto: 'Pareto (descending bars with a cumulative line)',
  slope: 'Slope chart (change between two points in time)',
  timeline: 'Timeline of milestones',
  release_timeline: 'Release timeline with versions and windows',
  gantt: 'Gantt (phases, duration, progress)',
  matrix_compare: 'Comparison matrix with symbols coloured automatically',
  adr_card: 'ADR record (options, decision, cost, revisit conditions)',
  raci_matrix: 'RACI matrix (tasks by roles, R/A/C/I coloured)',
  priority_matrix: 'Priority scatter (impact vs effort)',
  swot: 'SWOT (internal/external by helpful/harmful, ending in actions)',
  risk_matrix: 'Risk matrix (probability vs impact)',
  tree: 'Classification tree (root, branches, leaves)',
  wbs: 'WBS (goal, phases, work packages with person-days)',
  story_map: 'Story map (journey stages by release slices, MVP line)',
  sipoc: 'SIPOC (suppliers, inputs, process, outputs, customers)',
  org_chart: 'Org chart (reporting lines, teams, owners)',
};

const NAMES = {
  arch_layers: '分层架构',
  c4_context: 'C4 上下文',
  c4_container: 'C4 Container',
  deployment: '部署拓扑',
  sharding: '一致性哈希环',
  component_dependency: '组件依赖',
  dfd: '数据流 DFD',
  data_lineage: '数据血缘',
  rag_pipeline: 'RAG 链路',
  event_flow: '事件流',
  architecture_delta: '架构演进',
  service_blueprint: '服务蓝图',
  db_schema: '表结构',
  uml_class: 'UML 类图',
  api_contract: 'API 契约卡',
  er_diagram: 'ER 数据模型',
  swimlane: '泳道流程',
  sequence: '链路时序',
  uml_sequence: 'UML 时序',
  state_machine: '状态机',
  decision_tree: '决策树',
  flywheel: '飞轮循环',
  user_journey: '用户旅程',
  kanban: '看板',
  oncall_roster: '值班表',
  flowchart: '流程图',
  test_pyramid: '测试金字塔',
  agent_loop: 'Agent 循环',
  ci_pipeline: 'CI/CD 流水线',
  bars_compare: '柱状对比',
  box_plot: '延迟箱线',
  grouped_bar: '分组柱状',
  waterfall: '瀑布',
  sankey: '桑基',
  line_trend: '趋势折线',
  radar: '雷达图',
  radar_baseline: '雷达+基线',
  heatmap: '热力图',
  calendar_heatmap: '日历热力图',
  capacity_gauge: '容量水位',
  capacity_plan: '容量规划曲线',
  error_budget: '错误预算燃尽',
  kpi_cards: '指标卡',
  treemap: '矩形树图',
  donut: '环形占比',
  funnel: '漏斗',
  fishbone: '鱼骨图',
  pareto: '帕累托',
  slope: '斜率图',
  timeline: '时间轴',
  release_timeline: '版本演进',
  gantt: '甘特',
  matrix_compare: '对比矩阵',
  adr_card: 'ADR 决策记录',
  raci_matrix: 'RACI 矩阵',
  priority_matrix: '优先级矩阵',
  swot: 'SWOT 分析',
  risk_matrix: '风险矩阵',
  tree: '树状分类',
  wbs: 'WBS 工作分解',
  story_map: '用户故事地图',
  sipoc: 'SIPOC',
  org_chart: '组织架构',
};

const THEMES = ['blue', 'red', 'dark'];

/**
 * 列出全部模板。
 *
 * lang='en' 时返回英文的 title / description：模板文件本身仍是中文文案，
 * 这里换的是"发现层"的文字，让英文宿主也能选对图。
 */
export async function listTemplates({ lang = 'zh' } = {}) {
  const files = await readdir(TEMPLATES);
  const names = files.filter((f) => f.endsWith('.py') && f !== 'run_all.py').map((f) => f.slice(0, -3)).sort();
  const en = typeof lang === 'string' && lang.toLowerCase().startsWith('en');
  return names.map((name) => ({
    name,
    title: (en ? NAMES_EN[name] : NAMES[name]) ?? name,
    description: (en ? DESCRIPTIONS_EN[name] : DESCRIPTIONS[name]) ?? '',
    description_zh: DESCRIPTIONS[name] ?? '',
  }));
}

export function themes() {
  return THEMES;
}

export async function runTemplate({ name, theme = 'blue', python = 'python' }) {
  if (!/^[a-z0-9_]+$/.test(name)) throw new Error(`invalid template name: ${name}`);
  if (!THEMES.includes(theme)) throw new Error(`unknown theme: ${theme} (use ${THEMES.join('/')})`);
  const script = join(TEMPLATES, `${name}.py`);
  const args = [script, '--theme', theme];

  const out = await new Promise((res, rej) => {
    const child = spawn(python, args, { cwd: TEMPLATES, stdio: ['ignore', 'pipe', 'pipe'] });
    let stdout = '';
    let stderr = '';
    child.stdout.on('data', (d) => {
      stdout += d.toString('utf8');
    });
    child.stderr.on('data', (d) => {
      stderr += d.toString('utf8');
    });
    child.on('error', (e) =>
      rej(new Error(`cannot start "${python}" (${e.message}); install Python or pass the "python" argument`)),
    );
    child.on('close', (code) =>
      code === 0 ? res(stdout) : rej(new Error(`template ${name} failed (exit ${code}): ${stderr.slice(-600)}`)),
    );
  });

  const png = /OK\s+(\S+\.png)/.exec(out);
  return {
    template: name,
    theme,
    png: png ? png[1] : join(TEMPLATES, `${name}${theme === 'blue' ? '' : '-' + theme}.png`),
    log: out.trim().split('\n').slice(-1)[0] ?? '',
  };
}

export async function templateSource(name) {
  const path = join(TEMPLATES, `${name}.py`);
  return readFile(path, 'utf8');
}
