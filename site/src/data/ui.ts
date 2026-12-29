import type { Lang } from './plan';

export const ui = {
  vi: {
    home: 'Tổng quan', evidence: 'Bằng chứng', other: 'English', skip: 'Tới nội dung chính',
    tagline: 'Chạy TicketPulse trên Kubernetes, phá thử, rồi công bố số đo.',
    lead: 'Đây là tầng nền tảng của một ứng dụng bán vé: hạ tầng, GitOps, quan sát, bảo mật và độ tin cậy. Mỗi con số trên trang này do GitHub Actions đo trên một cụm Kubernetes tạm và dẫn về đúng lần chạy đó.',
    notLive: 'Đây là trang tĩnh, không phải hệ thống đang vận hành. Cụm Kubernetes chỉ tồn tại trong lúc CI chạy rồi bị xóa.',
    progress: 'Tiến độ', phase: 'Phase',
    building: 'Đang làm', planned: 'Chưa bắt đầu', done: 'Xong',
    recorded: (n: number, total: number) => `${n}/${total} bài kiểm đã có bằng chứng`,
    seeAll: 'Xem từng bài kiểm',
    how: 'Một con số đi từ đâu tới đây',
    steps: ['CI dựng cụm Kubernetes tạm bằng kind.', 'Bài kiểm chạy trên cụm đó và ghi kết quả ra JSON.', 'Bộ kiểm loại mọi bản ghi thiếu link lần chạy.', 'Trang này được build lại từ các bản ghi còn lại.'],
    labels: 'Ba nhãn, không trộn lẫn',
    measuredHelp: 'Đo trên cụm Kubernetes thật trong CI.',
    validatedHelp: 'Chỉ kiểm tĩnh hoặc giả lập, ví dụ module AWS. Chưa từng chạy thật.',
    documentedHelp: 'Mới có tài liệu, chưa có kết quả.',
    missingHelp: 'Chưa có bản ghi nào.',
    evidenceLead: 'Danh sách này công bố trước câu hỏi, kể cả khi chưa có câu trả lời. Bài không đạt vẫn được đăng.',
    missing: 'Chưa đo', measured: 'Đã đo', validated: 'Đã kiểm tĩnh', documented: 'Có tài liệu',
    pass: 'Đạt', fail: 'Không đạt', run: 'Xem lần chạy', source: 'Xem tài liệu', threshold: 'ngưỡng',
    code: 'Mã nguồn', app: 'Ứng dụng TicketPulse',
  },
  en: {
    home: 'Overview', evidence: 'Evidence', other: 'Tiếng Việt', skip: 'Skip to main content',
    tagline: 'Run TicketPulse on Kubernetes, break it, publish the numbers.',
    lead: 'This is the platform layer of a ticketing application: infrastructure, GitOps, observability, security and reliability. Every number here is measured by GitHub Actions on a temporary Kubernetes cluster and links back to that exact run.',
    notLive: 'This is a static page, not a running system. The Kubernetes cluster exists only while CI runs, then it is deleted.',
    progress: 'Progress', phase: 'Phase',
    building: 'In progress', planned: 'Not started', done: 'Done',
    recorded: (n: number, total: number) => `${n} of ${total} checks have evidence`,
    seeAll: 'See every check',
    how: 'How a number gets here',
    steps: ['CI creates a temporary Kubernetes cluster with kind.', 'The check runs on that cluster and writes its result as JSON.', 'The validator rejects any record without a link to its run.', 'This site is rebuilt from the records that remain.'],
    labels: 'Three labels, never mixed',
    measuredHelp: 'Measured on a real Kubernetes cluster in CI.',
    validatedHelp: 'Static or mocked checks only, such as the AWS modules. Never run for real.',
    documentedHelp: 'Written down, with no result yet.',
    missingHelp: 'No record exists.',
    evidenceLead: 'This list publishes the questions before the answers exist. Failed checks are published too.',
    missing: 'Not measured yet', measured: 'Measured', validated: 'Validated', documented: 'Documented',
    pass: 'Pass', fail: 'Fail', run: 'View run', source: 'View document', threshold: 'threshold',
    code: 'Source code', app: 'TicketPulse application',
  },
} as const;

const base = import.meta.env.BASE_URL.replace(/\/$/, '');

/** Path under the base, always with a trailing slash: href('vi', 'evidence') */
export function href(lang: Lang, page: '' | 'evidence' = ''): string {
  return [base, lang === 'en' ? 'en' : '', page].filter(Boolean).join('/') + '/';
}

export const asset = (file: string) => `${base}/${file}`;
