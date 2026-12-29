import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { checks } from './plan';

export interface Evidence {
  id: string;
  status: 'measured' | 'validated' | 'documented';
  result?: 'pass' | 'fail';
  captured_at: string;
  commit?: string;
  run_url?: string;
  source_url?: string;
  environment?: string;
  metrics?: { name: string; value: number; unit: string; threshold?: number }[];
}

// The site is always built from site/; records are fetched by scripts/fetch-evidence.sh.
const directory = resolve(process.env.EVIDENCE_DIR ?? '../evidence/results');

const records: Evidence[] = existsSync(directory)
  ? readdirSync(directory, { recursive: true, encoding: 'utf8' })
      .filter((file) => file.endsWith('.json'))
      .map((file) => JSON.parse(readFileSync(join(directory, file), 'utf8')))
  : [];

// A result that no page would show must not disappear silently.
const known = new Set(checks.map((check) => check.id));
const unknown = records.filter((record) => !known.has(record.id));
if (unknown.length > 0) {
  throw new Error(`Evidence without a check in plan.ts: ${unknown.map((r) => r.id).join(', ')}`);
}

export const evidence = new Map(records.map((record) => [record.id, record]));
if (evidence.size !== records.length) {
  throw new Error('Two evidence records share the same id');
}
