# Interactions (append-only; T2)
```yaml
- id: I-001
  form: F3               # F1..F7, see references/hil.md
  kind: approval         # intake | approval | risk_gate
  phase: specify
  asked_at: YYYY-MM-DDTHH:MM:SSZ   # from `date -u +%FT%TZ`; text-fallback forms are logged too
  questions:
    - header: "Duyệt spec"       # <= 12 chars
      text: "Bản tóm tắt đúng ý bạn chưa?"
      multi: false
      options: ["Đồng ý, bắt đầu làm (Khuyến nghị)", "Cần sửa", "Dừng lại"]
  status: resolved       # resolved | declined | cancelled | open
  answer: "Đồng ý, bắt đầu làm"   # verbatim; no secrets
  recorded_in: spec.md#Changes
  channel: AskUserQuestion        # or text-fallback | other form tool
```
