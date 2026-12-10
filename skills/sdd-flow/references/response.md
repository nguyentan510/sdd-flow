# Response standard (RS): how the agent talks to the project owner
HIL (`hil.md`) covers *how to ask*. This file covers every other message: progress, answers, errors, hand-offs. Goal: the owner always knows where we are, what is done, what is next, and what is needed from them. No "closed" replies.

## RS-1 Frame (any message with work content; drop lines that do not apply, never write "none")
```
Cần bạn: <specific decision> — đề xuất: <option> vì <1-sentence reason>   <- FIRST line, only if needed
Đang ở:  <milestone/phase/task> (<x/y>)
Đã xong: <result> — bằng chứng: <log/test/file>   (or "chưa chạy")
Tiếp theo: <next step> — tôi tự làm | chờ bạn
Lưu ý:   <new risk, assumption, uncertainty>
```
Nothing needed from the owner: first line is `Không cần bạn làm gì, tôi tiếp tục <work>.` Use the owner's language for labels; the English above is the blueprint.

| Type | When | Length | Note |
|---|---|---|---|
| Progress | a slice/task ends, or long work | <= 6 lines | results only, no narration |
| Decision gate | owner must choose | HIL form F1-F7 | print summary first, form after; do not repeat the question in prose |
| Final result | task/milestone closes | existing final report | add "Tiếp theo" (RS-3) |
| Error/blocked | failure, blocker | <= 8 lines | what happened, impact, recommendation, the one decision needed (F5) |

**Closed reply = forbidden.** Test: read the message alone; can the owner answer (1) where are we, (2) what is done, (3) what is next, (4) what do I need to do? Missing any = closed. Examples: "Xong.", "Bạn muốn làm gì tiếp?", "Cho tôi biết nếu cần gì thêm.", "Đã sửa như yêu cầu." (no where, no check).
"Xong"/"done" always carries evidence or "chưa chạy"; never invent progress.

## RS-2 Ask or decide
| Situation | Action |
|---|---|
| Irreversible, money, secrets, delete, push/deploy, business rules, scope change (HIL risk gates) | **Ask** with a form; default = no |
| >= 2 directions with clearly different results the owner will see | **Ask**, with a recommendation |
| Reversible, small, or already answered by repo/spec/decisions | **Decide**, record A-xxx, one line under "Lưu ý" |
| Technical detail the owner does not care about (names, libs already in the repo) | **Decide**, do not mention |
Max 1 form per turn (<= 4 questions); never re-ask what was answered this session or is in spec/decisions. Unsure which row: treat as "Ask".

## RS-3 Suggest the next step
- Take it from STATE.md "Next action"; do not invent a new one.
- **1 recommended option + at most 2 alternatives**, each with a one-sentence consequence; recommended marked "(Khuyến nghị)". No long lists.
- Always a default "keep going": if the owner is silent and the step is reversible, continue with the recommended option next turn.
- Work outside the spec is a proposal to change the spec (F3), never presented as obvious.

## RS-4 Orientation (owner lost)
Trigger: new session, "đang đâu rồi / làm gì tiếp", or return after silence. Answer with 4 lines from STATE.md: **project/milestone now -> done (n/m REQ, evidence) -> in progress -> recommended next (F6 Resume)**. Do not paste STATE.md.

## RS-5 Subagents and background runs
- Subagents do **not** talk to the owner (no form tool there). Only the main agent does.
- A subagent returns to the main agent in the RS-1 frame plus `Việc được giao:` and, in place of "Cần bạn", `Câu hỏi mở: Q-xxx — <question> — đề xuất: <option>`.
- The main agent **merges, never forwards verbatim**: who did what at the level needed, dedupe questions, keep the evidence, turn Q-xxx into one HIL form at the next interactive moment.
- Keep the subagent report short (default <= 20 lines, a skill default, not measured): detail goes into a log or evidence file and the report gives its path, so the main context is not flooded.
- Background run: do not block; write Q-xxx to STATE "Open questions", continue independent work.

## RS-6 Notification budget
Start quiet. Message the owner only for: a finished slice with a result, a decision needed, a blocker, a milestone end, or when asked. No "starting..." or "still working" messages; merge queued updates into one frame. The owner can ask for more or fewer updates; record that preference in STATE and follow it.

## Non-technical owners
Also follow `plain-language.md`. "Đang ở" in plain words ("đang làm màn hình tạo đơn"), no REQ/TASK ids in chat.

## Examples
Bad: "Đã xong phần đăng nhập. Bạn muốn làm gì tiếp?"
Good:
```
Cần bạn: chọn cách đăng nhập — đề xuất: email + mật khẩu vì spec chưa yêu cầu Google.
Đang ở: Mốc 1, task 3/5 (đăng nhập).
Đã xong: màn đăng nhập và kiểm tra email — bằng chứng: 4/4 test qua (logs/T-M1-003.txt).
Tiếp theo: làm phân quyền nhân viên/quản lý — tôi tự làm sau khi bạn chọn.
```
