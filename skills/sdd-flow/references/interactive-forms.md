# HIL forms: blueprints and tools (ask with structured choices, not free-form chat)
Terminology, interaction catalog and record format: the HIL file (linked from SKILL.md).

Use a structured question/choice form at every decision point. People answer by clicking or typing a number, which is faster and less error-prone than free text, and it fits non-technical users.

## Which tool to use (check your own tool list first; never invent a tool name)
| Platform | Tool | Verified facts |
|---|---|---|
| Claude Code | `AskUserQuestion` | Official docs (code.claude.com/docs/en/agent-sdk/user-input): 1-4 questions per call; 2-4 options each (`label` + `description`); `header` max 12 chars; `multiSelect` allowed; the user can type their own answer instead of an option; not available inside subagents; a skill or tool list can disable it (e.g. background loops). |
| Codex | A question tool such as `request_user_input`, if present in your tool list | NOT documented in the official Codex docs I could read. A community post (not official) reports `request_user_input` works only in Plan mode unless a setting is enabled (unverified). The Codex changelog mentions structured questions with answer choices in the terminal UI. So: use it only if it is in your tool list; otherwise use the text form below. |
| Other / unknown | none | Use the text form below. |
If a surface offers its own inline form or widget, use it with the same blueprint. Do not claim a form was shown if no tool was called.

## Rules
1. **Batch.** Put all questions of one decision step in ONE form (max 4 per call; if a 5th is needed, ask it in a second call after reading the answers).
2. **Recommended first** (exception: for questions about numbers, money or business rules the user has not stated, put no "(Khuyến nghị)" on a guessed option; offer "Chưa có số liệu, ghi lại và hỏi sau" and "Tôi nhập số" instead). First option = your recommendation, label ends with "(Khuyến nghị)" or "(Recommended)". 2-4 options, labels <= 5 words, one plain-language sentence in each description (cost/effect, no jargon).
3. **One decision per question.** Do not ask what the repo or earlier answers already tell you.
4. **Long content goes before the form.** Print the summary/spec text first; keep the form itself short.
5. **Free text allowed.** If the user types their own answer, use it verbatim; do not map it onto an option.
6. **After the answer:** echo one line ("Đã chọn: ..."), record it (spec Clarifications, decisions.md, or STATE.md) and continue.
7. **No answer = no for risky items.** If the form is dismissed or unanswered, never assume yes for push, deploy, spending, deleting, or business rules; for reversible items use the recommended option and log it as an assumption.
8. **Never collect secrets** (passwords, API keys, account numbers) in a form.
9. **No form available** (background run, subagent, unattended): do not block independent work, but F3/F4/F7 gates still hold: ask the question in text (or leave it as Q-xxx in STATE.md), never proceed on the gated step, and never treat silence as yes. Write the question as Q-xxx in `.sdd/STATE.md` "Open questions", continue independent work, and ask at the next interactive moment.
10. Write questions in the user's language.

## Blueprints (adapt labels; keep the structure)
**F1 Tier** (header "Mức"): "Việc này thuộc mức nào?" -> T1 Tính năng (Khuyến nghị) | T0 Sửa nhỏ | T2 Sản phẩm / nhiều phiên.
**F2 Intake, non-technical user** (<= 4 questions): header "Người dùng" who uses it; header "Chức năng" top things it must do (multiSelect, options inferred from the idea); header "Không làm" what it must NOT do (multiSelect); header "Ràng buộc" language/currency/budget/time. Add business-rule questions (price, tax, invoice, customer data) as separate questions; never assume them.
**F3 Spec approval** (header "Duyệt spec"): after printing the one-page summary: "Bản tóm tắt đúng ý bạn chưa?" -> Đồng ý, bắt đầu làm (Khuyến nghị) | Cần sửa (nêu chỗ cần sửa) | Dừng lại.
**F4 Risk gate** (header "Cho phép?"): "Cho phép <hành động cụ thể, vd: đẩy code lên nhánh main của repo X>?" -> Không (Khuyến nghị) | Chỉ lần này. Name the exact action and target (repo/branch, server, table). A general chat remark ("deploy luôn", "xóa cho gọn") is NOT permission: still show F4 naming the target. For deleting or overwriting real data add a question "đã có bản sao lưu chưa?" and treat no backup as No. "Chỉ lần này" covers only the one named action. Never offer "luôn luôn".
**F5 Blocker decision** (header "Quyết định"): state what happened and the impact in the question; options = each way forward with its consequence, recommended first, plus "Tạm dừng".
**F6 Resume** (header "Tiếp tục"): "Tiếp tục từ: <Next action>?" -> Tiếp tục (Khuyến nghị) | Đổi hướng | Xem lại spec trước.
**F7 Test change** (header "Sửa test"): when a test assertion would be loosened: show diff first, then "Cho phép nới lỏng test này?" -> Không, sửa code (Khuyến nghị) | Cho phép.

## Text fallback (any model, any tool)
```
Cần bạn chọn (trả lời gọn, ví dụ: 1a 2b,c 3: <ý của bạn>)
1) Ai dùng ứng dụng?   a) Nhân viên bán hàng (Khuyến nghị)   b) Quản lý   c) Khác: ...
2) Cần những gì?  (chọn nhiều)   a) Tạo đơn   b) Xem danh sách đơn   c) In hóa đơn
```
Then stop and wait for the reply; do not proceed on guesses for risky items. A text round has at most 4 questions; if a second round is needed (e.g. business rules after the basics) send it after reading the answers, maximum 2 rounds before writing the spec summary.
