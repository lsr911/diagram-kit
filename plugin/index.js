/**
 * Host half of @local/dsh-diagram-kit.
 *
 * Registers three agent tools:
 *   diagram_render    - SVG/HTML -> 2x PNG through the local Edge/Chrome
 *   diagram_templates - list the bundled Python templates
 *   diagram_template  - run one template (writes an SVG + PNG next to it)
 */
import { defineTool } from '@deepseek-ai/dsh-tools';

import { checkDiagrams } from './lib/check.js';
import { renderDiagram } from './lib/render.js';
import { listTemplates, runTemplate, themes } from './lib/templates.js';

export const name = 'dsh-diagram-kit';
export const inject = ['agents', 'tools'];

/** Only the root agent gets these tools, so subagents do not duplicate the names. */
function isRootAgent(ctx, agent) {
  const agents = ctx.agents;
  if (!agents) return true; // no registry exposed: attach anyway, tools are harmless
  if (typeof agents.roots === 'function') return agents.roots().includes(agent);
  return true;
}

const textBlock = (text) => [{ type: 'text', text }];

const RENDER_OUTPUT = {
  type: 'object',
  additionalProperties: false,
  properties: {
    path: { type: 'string', required: true },
    width: { type: 'integer', required: true },
    height: { type: 'integer', required: true },
    scale: { type: 'number', required: true },
    bytes: { type: 'integer', required: true },
    // 质检结果：跳过质检时为 null，否则是一个固定形状的对象。
    // DSH 的 schema 子集要求每个 object 节点显式声明 additionalProperties。
    check: {
      oneOf: [
        { type: 'null', const: null },
        {
          type: 'object',
          additionalProperties: false,
          properties: {
            errors: { type: 'integer', required: true },
            warnings: { type: 'integer', required: true },
            passed: { type: 'boolean', required: true },
            note: { type: 'string' },
          },
        },
      ],
    },
  },
};

const LIST_OUTPUT = {
  type: 'object',
  additionalProperties: false,
  properties: {
    themes: { type: 'array', required: true, items: { type: 'string' } },
    templates: {
      type: 'array',
      required: true,
      items: {
        type: 'object',
        additionalProperties: false,
        properties: {
          name: { type: 'string', required: true },
          description: { type: 'string', required: true },
        },
      },
    },
  },
};

const CHECK_OUTPUT = {
  type: 'object',
  additionalProperties: false,
  properties: {
    errors: { type: 'integer', required: true },
    warnings: { type: 'integer', required: true },
    passed: { type: 'boolean', required: true },
    report: { type: 'string', required: true },
  },
};

const TEMPLATE_OUTPUT = {
  type: 'object',
  additionalProperties: false,
  properties: {
    template: { type: 'string', required: true },
    theme: { type: 'string', required: true },
    png: { type: 'string', required: true },
    log: { type: 'string', required: true },
  },
};

function registerTools(agentCtx) {
  const disposers = [];

  disposers.push(
    agentCtx.tools.register(
      defineTool({
        name: 'diagram_render',
        description:
          'Render an SVG (or an HTML fragment) into a 2x PNG with the local Edge/Chrome headless, ' +
          'white background, no external service. Use it for architecture/flow/chart images you ' +
          'compose yourself: pass the SVG source, get back the PNG path to attach or embed.',
        parameters: {
          svg: {
            type: 'string',
            description: 'Full <svg> document. Its width/height are used unless width/height are given.',
          },
          html: {
            type: 'string',
            description: 'HTML body to render instead of svg; requires width and height.',
          },
          output: {
            type: 'string',
            required: true,
            description: 'Absolute path of the .png to write (parent directory must exist).',
          },
          width: { type: 'number', description: 'Canvas width in CSS px.' },
          height: { type: 'number', description: 'Canvas height in CSS px.' },
          scale: { type: 'number', description: 'Device scale factor; default 2 (retina-quality output).' },
          python: { type: 'string', description: 'Python executable; defaults to "python" on PATH.' },
          check: {
            type: 'boolean',
            description: 'Run the built-in lint after rendering (default true); the result comes back as `check`.',
          },
          fail_on_error: {
            type: 'boolean',
            description: 'Throw instead of returning when the lint finds errors (use it as a hard gate).',
          },
        },
        output: {
          schema: RENDER_OUTPUT,
          render: (_args, value) => {
            const c = value.check;
            const verdict = c ? (c.errors > 0 ? ` — LINT FAILED (${c.errors} error, ${c.warnings} warn)` : ` — lint ok (${c.warnings} warn)`) : '';
            return textBlock(`PNG ${value.path} (${value.width}x${value.height} @${value.scale}x, ${value.bytes} bytes)${verdict}`);
          },
        },
        async execute(args) {
          const result = await renderDiagram({
            svg: args.svg,
            html: args.html,
            output: args.output,
            width: args.width,
            height: args.height,
            scale: args.scale,
            python: args.python,
            check: args.check !== false,
          });
          if (args.fail_on_error && result.check && result.check.errors > 0) {
            throw new Error(
              `render produced a PNG but the lint failed (${result.check.errors} error, ${result.check.warnings} warn). ` +
                `Fix the SVG (or run diagram_check for the report) before delivering: ${result.path}`,
            );
          }
          return result;
        },
      }),
    ),
  );

  disposers.push(
    agentCtx.tools.register(
      defineTool({
        name: 'diagram_templates',
        description:
          'List the bundled diagram templates (architecture, swimlane, waterfall, timeline, sequence, ' +
          'state machine, matrix, KPI cards, gantt, radar, heatmap) and the available color themes.',
        parameters: {},
        output: {
          schema: LIST_OUTPUT,
          render: (_args, value) =>
            textBlock(
              `themes: ${value.themes.join(', ')}\n` +
                value.templates.map((t) => `- ${t.name}: ${t.description}`).join('\n'),
            ),
        },
        async execute() {
          return { themes: themes(), templates: await listTemplates() };
        },
      }),
    ),
  );

  disposers.push(
    agentCtx.tools.register(
      defineTool({
        name: 'diagram_template',
        description:
          'Render one bundled template to an SVG + PNG pair (inside the plugin assets folder). ' +
          'Use diagram_templates first to pick a name.',
        parameters: {
          template: { type: 'string', required: true, description: 'Template name, e.g. arch_layers.' },
          theme: { type: 'string', description: 'blue (default) | red | dark.' },
          python: { type: 'string', description: 'Python executable; defaults to "python" on PATH.' },
        },
        output: {
          schema: TEMPLATE_OUTPUT,
          render: (_args, value) => textBlock(`${value.template} (${value.theme}) -> ${value.png}`),
        },
        async execute(args) {
          return runTemplate({ name: args.template, theme: args.theme ?? 'blue', python: args.python ?? 'python' });
        },
      }),
    ),
  );

  disposers.push(
    agentCtx.tools.register(
      defineTool({
        name: 'diagram_check',
        description:
          'Lint a generated SVG: accessibility contract (role/title/desc), content outside the canvas, ' +
          'diagonal connectors, overlapping boxes, node budget and CJK font fallback. Run it after ' +
          'diagram_render or diagram_template and fix every error before delivering.',
        parameters: {
          paths: {
            type: 'string',
            required: true,
            description: 'One or more .svg paths, comma-separated.',
          },
          max_nodes: { type: 'number', description: 'Node budget; default 12.' },
          strict: { type: 'boolean', description: 'Treat warnings as failures.' },
          python: { type: 'string', description: 'Python executable; defaults to "python".' },
        },
        output: {
          schema: CHECK_OUTPUT,
          render: (_args, value) =>
            textBlock(
              value.passed
                ? `OK ${value.warnings} warning(s); no errors.`
                : `FAILED ${value.errors} error(s), ${value.warnings} warning(s):\n${value.report}`,
            ),
        },
        async execute(args) {
          const paths = String(args.paths || '')
            .split(',')
            .map((p) => p.trim())
            .filter(Boolean);
          return checkDiagrams({
            paths,
            maxNodes: args.max_nodes,
            strict: args.strict,
            python: args.python,
          });
        },
      }),
    ),
  );

  return disposers;
}

/**
 * Plugins must never break the host session: a tool definition that violates DSH's
 * schema subset throws while registering, and letting that escape would abort agent
 * creation (the "new session fails" symptom). Catch it, report it once, keep going.
 */
function reportFailure(ctx, error) {
  const message = `[dsh-diagram-kit] tools disabled: ${error?.message ?? String(error)}`;
  try {
    const logger = typeof ctx.logger === 'function' ? ctx.logger('dsh-diagram-kit') : undefined;
    if (typeof logger?.warn === 'function') logger.warn(message);
    else console.warn(message);
  } catch {
    console.warn(message);
  }
}

export function apply(ctx) {
  ctx.on('agent/created', (...eventArgs) => {
    try {
      const agent = eventArgs[0]?.agent;
      if (!agent || typeof agent.ctx?.tools?.register !== 'function') return;
      if (!isRootAgent(ctx, agent)) return;
      agent.ctx.effect(() => {
        let disposers = [];
        try {
          disposers = registerTools(agent.ctx);
        } catch (error) {
          reportFailure(ctx, error);
          return () => {};
        }
        return () => {
          for (const dispose of disposers) {
            try {
              dispose();
            } catch {
              /* already disposed */
            }
          }
        };
      }, 'dsh-diagram-kit.tools()');
    } catch (error) {
      reportFailure(ctx, error);
    }
  });
}
