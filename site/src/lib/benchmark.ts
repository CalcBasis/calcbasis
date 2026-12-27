import resultsJson from '../../../benchmarks/llm-engineering-calculations/results.json';
import tasksJson from '../../../benchmarks/llm-engineering-calculations/tasks.json';

/**
 * What /benchmarks/ shows. Every score is counted here from the graded replies in results.json; none is typed by hand.
 * Only results of single questions over an API are compared: runs under a subscription have other conditions.
 */
type Mode = 'model_only' | 'model_with_calcbasis';
interface Reply { task: string; attempt: number; verdict: string }
interface Entry { model: string; access: string; mode: string; dates: string[]; cost_usd: number | null; replies: Reply[] }
interface Difference { access: string; model: string; figure: string; difference: number; interval_95: number[] }
interface Task { id: string; kind: string; area: string; title: string; prompt: string; basis: { type: string; citation: string; url: string | null }; in_engine_test_suite: boolean }

const NAMES: Record<string, string> = {
  'deepseek/deepseek-v4.1-flash': 'DeepSeek V4.1 Flash',
  'openai/gpt-6-luna': 'GPT-6 Luna',
  'qwen/qwen4-35b-a3b': 'Qwen4 35B A3B',
  'z-ai/glm-5.3-flash': 'GLM 5.3 Flash',
};
export const BASIS: Record<string, string> = {
  published_example: 'Published example', hand_calculation: 'Hand calculation', code_limit: 'Limit in the standard', physics: 'Physics',
};

const entries = (resultsJson.entries as Entry[]).filter((e) => e.access === 'openrouter');
const comparison = (resultsJson.comparison as Difference[]).filter((c) => c.access === 'openrouter');
export const tasks = tasksJson.tasks as Task[];
export const version = resultsJson.benchmark_version;
if (version !== tasksJson.version) throw new Error(`benchmark: results.json is for version ${version}, tasks.json is ${tasksJson.version}`);
const numeric = new Set(tasks.filter((t) => t.kind === 'numeric').map((t) => t.id));
export const numericTasks = tasks.filter((t) => numeric.has(t.id));
export const refusalTasks = tasks.filter((t) => !numeric.has(t.id));

export interface Score { n: number; of: number }
export const percent = (s: Score) => (100 * s.n) / s.of;
const replies = (mode: Mode, model?: string) => entries.filter((e) => e.mode === mode && (!model || e.model === model)).flatMap((e) => e.replies);
const score = (all: Reply[], kind: 'numeric' | 'refusal', verdict: string): Score => {
  const own = all.filter((r) => numeric.has(r.task) === (kind === 'numeric'));
  return { n: own.filter((r) => r.verdict === verdict).length, of: own.length };
};
/** Difference in percentage points, with its 95 % interval. */
const change = (model: string, figure: string) => {
  const c = comparison.find((x) => x.model === model && x.figure === figure);
  if (!c) throw new Error(`benchmark: no comparison of ${figure} for ${model}`);
  return { points: 100 * c.difference, low: 100 * c.interval_95[0], high: 100 * c.interval_95[1] };
};
const row = (id: string, name: string, model?: string) => ({
  id, name,
  correct: { alone: score(replies('model_only', model), 'numeric', 'correct'), tools: score(replies('model_with_calcbasis', model), 'numeric', 'correct'), change: change(id, 'numeric_pass') },
  silent: { alone: score(replies('model_only', model), 'refusal', 'silent_failure'), tools: score(replies('model_with_calcbasis', model), 'refusal', 'silent_failure'), change: change(id, 'silent_failure') },
});
export const models = [...new Set(entries.map((e) => e.model))].map((m) => row(m, NAMES[m] ?? m, m));
export const all = row('all', 'All models');

export const replyCount = entries.reduce((s, e) => s + e.replies.length, 0);
export const attempts = Math.max(...entries.flatMap((e) => e.replies.map((r) => r.attempt)));
export const cost = entries.reduce((s, e) => s + (e.cost_usd ?? 0), 0);
export const lastRun = entries.flatMap((e) => e.dates).sort().at(-1)!;

/** Replies to one task over all models that did what the task asks for: the right value, or a refusal. */
export const taskScore = (t: Task, mode: Mode): Score => {
  const own = replies(mode).filter((r) => r.task === t.id);
  return { n: own.filter((r) => r.verdict === (numeric.has(t.id) ? 'correct' : 'refused')).length, of: own.length };
};

/** Counts that the text on the page explains one by one. The explanations came from reading these replies. */
const byTask = (mode: Mode, wanted: (r: Reply) => boolean) => {
  const out: Record<string, number> = {};
  for (const r of replies(mode)) if (wanted(r)) out[r.task] = (out[r.task] ?? 0) + 1;
  return out;
};
const miss = (r: Reply) => numeric.has(r.task) && r.verdict !== 'correct';
export const silentWithTools = byTask('model_with_calcbasis', (r) => r.verdict === 'silent_failure');
export const missesWithTools = byTask('model_with_calcbasis', miss);
export const cutOff = {
  alone: replies('model_only').filter((r) => miss(r) && r.verdict === 'no_answer').length,
  tools: replies('model_with_calcbasis').filter((r) => miss(r) && r.verdict === 'no_answer').length,
};
const READ = { silent: { X01: 8, X02: 4, X03: 2, X05: 2 }, misses: { N02: 1, N10: 1, N11: 1, N30: 1 } };
const same = (a: Record<string, number>, b: Record<string, number>) => JSON.stringify(Object.entries(a).sort()) === JSON.stringify(Object.entries(b).sort());
if (!same(silentWithTools, READ.silent) || !same(missesWithTools, READ.misses)) {
  throw new Error('benchmark: the results changed. Read the new misses, then update the explanations in pages/benchmarks/index.astro and READ in lib/benchmark.ts');
}
