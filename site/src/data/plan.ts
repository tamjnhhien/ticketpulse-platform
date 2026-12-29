export type Lang = 'vi' | 'en';
type Text = Record<Lang, string>;

export interface Phase {
  id: number;
  state: 'building' | 'planned' | 'done';
  title: Text;
}

export const phases: Phase[] = [
  { id: 0, state: 'building', title: { vi: 'Nền repo và Pages', en: 'Repository and Pages' } },
  { id: 1, state: 'planned', title: { vi: 'Cụm và ứng dụng', en: 'Cluster and workload' } },
  { id: 2, state: 'planned', title: { vi: 'GitOps', en: 'GitOps' } },
  { id: 3, state: 'planned', title: { vi: 'Quan sát và SLO', en: 'Observability and SLOs' } },
  { id: 4, state: 'planned', title: { vi: 'Bảo mật', en: 'Security' } },
  { id: 5, state: 'planned', title: { vi: 'Độ tin cậy', en: 'Reliability' } },
  { id: 6, state: 'planned', title: { vi: 'AWS và Linux', en: 'AWS and Linux' } },
  { id: 7, state: 'planned', title: { vi: 'Hoàn thiện cổng', en: 'Portal completion' } },
];

export interface Check {
  /** Must equal the id, and file name, of the evidence record that CI writes. */
  id: string;
  phase: number;
  title: Text;
  question: Text;
}

export const checks: Check[] = [
  {
    id: 'smoke-ticket-flow', phase: 1,
    title: { vi: 'Đi trọn luồng mua vé', en: 'Full ticket purchase' },
    question: { vi: 'Đặt vé, thanh toán rồi tải được vé PDF qua web-ui không?', en: 'Can a buyer reserve, pay and download the PDF through web-ui?' },
  },
  {
    id: 'gitops-drift-heal', phase: 2,
    title: { vi: 'Tự sửa khi cấu hình bị lệch', en: 'Drift correction' },
    question: { vi: 'Sửa tay số replica thì Argo CD kéo về sau bao lâu?', en: 'How long until Argo CD reverts a manual replica change?' },
  },
  {
    id: 'gitops-rollback', phase: 2,
    title: { vi: 'Rollback bằng Git', en: 'Rollback through Git' },
    question: { vi: 'Từ lúc revert commit đến khi bản cũ chạy lại mất bao lâu?', en: 'How long from the revert commit to the old version running?' },
  },
  {
    id: 'alert-delivery', phase: 3,
    title: { vi: 'Cảnh báo tới nơi', en: 'Alert delivery' },
    question: { vi: 'Khi có lỗi thật, alert có kích hoạt và webhook có nhận được không?', en: 'Does a real fault fire the alert and reach the webhook?' },
  },
  {
    id: 'trace-to-log', phase: 3,
    title: { vi: 'Từ trace tới log', en: 'Trace to log' },
    question: { vi: 'Từ một trace có tìm được log cùng trace_id không?', en: 'Does a trace lead to the log lines with the same trace_id?' },
  },
  {
    id: 'policy-rejection', phase: 4,
    title: { vi: 'Chặn pod vi phạm', en: 'Policy rejection' },
    question: { vi: 'Pod chạy root hoặc dùng tag latest có bị từ chối không?', en: 'Are root pods and latest tags refused?' },
  },
  {
    id: 'network-isolation', phase: 4,
    title: { vi: 'Cô lập mạng', en: 'Network isolation' },
    question: { vi: 'Pod lạ có bị chặn khỏi Postgres trong khi ứng dụng vẫn chạy không?', en: 'Is an unknown pod kept from Postgres while the app still works?' },
  },
  {
    id: 'secret-rotation', phase: 4,
    title: { vi: 'Đổi secret', en: 'Secret rotation' },
    question: { vi: 'Đổi secret trong Vault thì ứng dụng nhận giá trị mới thế nào?', en: 'How does the app pick up a secret changed in Vault?' },
  },
  {
    id: 'load-hot-event', phase: 5,
    title: { vi: 'Tải dồn vào một sự kiện', en: 'Load on one hot event' },
    question: { vi: 'Khóa Redis theo sự kiện chịu được bao nhiêu trước khi trả 503?', en: 'How much load does the per-event Redis lock take before returning 503?' },
  },
  {
    id: 'load-many-events', phase: 5,
    title: { vi: 'Tải chia nhiều sự kiện', en: 'Load across many events' },
    question: { vi: 'Khi không còn tranh khóa, giới hạn tiếp theo nằm ở đâu?', en: 'Without lock contention, where is the next limit?' },
  },
  {
    id: 'canary-auto-rollback', phase: 5,
    title: { vi: 'Canary tự rollback', en: 'Automatic canary rollback' },
    question: { vi: 'Bản lỗi có bị rút lại theo metric mà không cần người can thiệp không?', en: 'Is a bad release withdrawn on metrics, without a person?' },
  },
  {
    id: 'chaos-pod-kill', phase: 5,
    title: { vi: 'Xóa một pod khi có tải', en: 'Pod killed under load' },
    question: { vi: 'Bao nhiêu yêu cầu lỗi khi mất một pod order-service?', en: 'How many requests fail when one order-service pod dies?' },
  },
  {
    id: 'chaos-rabbitmq-outage', phase: 5,
    title: { vi: 'RabbitMQ ngừng 60 giây', en: 'RabbitMQ down for 60 seconds' },
    question: { vi: 'Bao nhiêu đơn đã trả tiền mà không có vé?', en: 'How many paid orders end up without a ticket?' },
  },
  {
    id: 'chaos-postgres-restart', phase: 5,
    title: { vi: 'Postgres khởi động lại', en: 'Postgres restarted' },
    question: { vi: 'Hệ thống tự hồi phục sau bao lâu, có mất đơn không?', en: 'How long does recovery take, and are orders lost?' },
  },
  {
    id: 'restore-drill', phase: 5,
    title: { vi: 'Diễn tập phục hồi', en: 'Restore drill' },
    question: { vi: 'Xóa cơ sở dữ liệu rồi phục hồi: RTO và RPO thực tế là bao nhiêu?', en: 'After deleting the database, what are the real RTO and RPO?' },
  },
  {
    id: 'aws-modules', phase: 6,
    title: { vi: 'Module AWS', en: 'AWS modules' },
    question: { vi: 'Module có đạt kiểm tĩnh và test với provider giả lập không?', en: 'Do the modules pass static checks and mocked-provider tests?' },
  },
  {
    id: 'ansible-idempotence', phase: 6,
    title: { vi: 'Ansible chạy lại không đổi gì', en: 'Ansible idempotence' },
    question: { vi: 'Lần chạy thứ hai có báo 0 thay đổi không?', en: 'Does the second run report zero changes?' },
  },
];
