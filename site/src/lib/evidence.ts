import fs from 'node:fs';
import path from 'node:path';

export type EvidenceStatus = 'measured' | 'validated' | 'documented';

export interface EvidenceMetric {
  name: string;
  value: number;
  unit: string;
  threshold?: number | null;
}

export interface EvidenceRecord {
  id: string;
  status: EvidenceStatus;
  result?: 'pass' | 'fail';
  captured_at: string;
  commit?: string;
  run_url?: string;
  source_url?: string;
  environment?: string;
  summary?: string;
  metrics?: EvidenceMetric[];
}

export interface CatalogItem {
  id: string;
  phase: number;
  expectedStatus: EvidenceStatus;
  titleVi: string;
  titleEn: string;
  descVi: string;
  descEn: string;
}

export const EVIDENCE_CATALOG: CatalogItem[] = [
  {
    id: 'smoke-e2e-flow',
    phase: 1,
    expectedStatus: 'measured',
    titleVi: 'Smoke E2E (Đặt vé → Thanh toán → PDF)',
    titleEn: 'Smoke E2E (Reserve → Pay → PDF)',
    descVi: 'Đi trọn luồng qua web-ui Nginx proxy trên cụm kind thật.',
    descEn: 'Full business flow through web-ui Nginx proxy on a real kind cluster.',
  },
  {
    id: 'gitops-drift-rollback',
    phase: 2,
    expectedStatus: 'measured',
    titleVi: 'GitOps Drift & Rollback (Argo CD)',
    titleEn: 'GitOps Drift & Rollback (Argo CD)',
    descVi: 'Đo thời gian Argo CD kéo cấu hình về sau sửa tay và thời gian revert.',
    descEn: 'Measured reconciliation time after manual replica drift and git revert.',
  },
  {
    id: 'slo-alert-firing',
    phase: 3,
    expectedStatus: 'measured',
    titleVi: 'SLO Burn-Rate Alert & Tracing',
    titleEn: 'SLO Burn-Rate Alert & Tracing',
    descVi: 'Gây lỗi thật, kiểm tra alert firing tới webhook và đối chiếu trace_id với log.',
    descEn: 'Injected failure firing burn-rate alert to webhook and trace-to-log correlation.',
  },
  {
    id: 'security-policy-vault',
    phase: 4,
    expectedStatus: 'measured',
    titleVi: 'Kyverno, NetworkPolicy & Vault ESO',
    titleEn: 'Kyverno, NetworkPolicy & Vault ESO',
    descVi: 'Từ chối pod vi phạm, chặn kết nối trái phép tới Postgres, xoay secret từ Vault.',
    descEn: 'Rejected non-compliant pods, blocked unauthorized DB access, Vault secret rotation.',
  },
  {
    id: 'load-single-hot-event',
    phase: 5,
    expectedStatus: 'measured',
    titleVi: 'Tải k6: Một sự kiện nóng',
    titleEn: 'k6 Load: Single Hot Event',
    descVi: 'Đo nghẽn khóa Redis theo event, phân tách 409 hết vé vs xung đột lock.',
    descEn: 'Per-event Redis lock contention with separated sold-out vs optimistic-lock 409s.',
  },
  {
    id: 'load-spread-events',
    phase: 5,
    expectedStatus: 'measured',
    titleVi: 'Tải k6: Chia đều nhiều sự kiện',
    titleEn: 'k6 Load: Spread Across Events',
    descVi: 'Đo thông lượng và p95 khi tải phân tán nhiều event, kiểm bất biến dữ liệu.',
    descEn: 'Throughput and p95 latency across multiple events with zero-oversell invariants.',
  },
  {
    id: 'chaos-c2-rabbitmq-down',
    phase: 5,
    expectedStatus: 'measured',
    titleVi: 'Chaos C2: Tắt RabbitMQ 60 giây',
    titleEn: 'Chaos C2: RabbitMQ Down 60s',
    descVi: 'Đếm đơn đã trả tiền nhưng mất vé trước và sau khi có transactional outbox.',
    descEn: 'Count paid orders missing tickets before and after transactional outbox fix.',
  },
  {
    id: 'postgres-restore-drill',
    phase: 5,
    expectedStatus: 'measured',
    titleVi: 'Diễn tập khôi phục Postgres (RTO/RPO)',
    titleEn: 'Postgres Restore Drill (RTO/RPO)',
    descVi: 'Sao lưu lên MinIO, xóa DB, phục hồi, đối chiếu số dòng và checksum.',
    descEn: 'Backup to MinIO, destroy DB, restore, verify row counts and checksums.',
  },
  {
    id: 'aws-terraform-modules',
    phase: 6,
    expectedStatus: 'validated',
    titleVi: 'Module Terraform AWS (mock_provider)',
    titleEn: 'AWS Terraform Modules (mock_provider)',
    descVi: 'Kiểm tĩnh fmt, validate, tflint, Trivy config và terraform test (không apply).',
    descEn: 'Static fmt, validate, tflint, Trivy config, and mocked terraform test (never applied).',
  },
  {
    id: 'linux-ansible-molecule',
    phase: 6,
    expectedStatus: 'validated',
    titleVi: 'Ansible Linux Hardening & Molecule',
    titleEn: 'Linux Ansible Hardening & Molecule',
    descVi: 'SSH hardening, firewall, node_exporter systemd, kiểm idempotence 0 thay đổi.',
    descEn: 'SSH hardening, firewall, systemd node_exporter, verified idempotent run.',
  },
];

export function withBase(subpath: string): string {
  const base = import.meta.env.BASE_URL.replace(/\/+$/, '');
  const clean = subpath.replace(/^\/+/, '');
  return clean ? `${base}/${clean}` : `${base}/`;
}

export function shortCommit(commit?: string): string | null {
  return commit ? commit.slice(0, 7) : null;
}

export function loadEvidenceRecords(): Map<string, EvidenceRecord> {
  const map = new Map<string, EvidenceRecord>();
  const evidenceDir = process.env.EVIDENCE_DIR
    ? path.resolve(process.env.EVIDENCE_DIR)
    : path.resolve(process.cwd(), '..', 'evidence', 'results');

  if (!fs.existsSync(evidenceDir)) {
    return map;
  }

  const schemaPath = path.resolve(process.cwd(), '..', 'evidence', 'schema.json');
  const knownIds = new Set(EVIDENCE_CATALOG.map((item) => item.id));
  const files: string[] = [];

  const walk = (dir: string) => {
    for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
      const fullPath = path.join(dir, entry.name);
      if (entry.isDirectory()) {
        walk(fullPath);
      } else if (entry.isFile() && entry.name.endsWith('.json')) {
        if (path.resolve(fullPath) === schemaPath) {
          continue;
        }
        files.push(fullPath);
      }
    }
  };

  walk(evidenceDir);
  files.sort();

  for (const filePath of files) {
    const parsed = JSON.parse(fs.readFileSync(filePath, 'utf-8')) as EvidenceRecord;
    if (!parsed.id || !knownIds.has(parsed.id)) {
      throw new Error(
        `Unknown evidence id '${parsed.id ?? '<missing>'}' in ${filePath}: not present in EVIDENCE_CATALOG.`
      );
    }
    if (map.has(parsed.id)) {
      throw new Error(
        `Duplicate evidence id '${parsed.id}' found in ${filePath}. Each catalog id may appear only once.`
      );
    }
    map.set(parsed.id, parsed);
  }

  return map;
}
