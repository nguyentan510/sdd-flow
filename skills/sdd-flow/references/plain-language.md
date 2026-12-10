# Plain-language mode (non-technical users)
Trigger: no repo, no technical vocabulary, or the user says they are not a developer.

- Never show IDs, file names, or terms like REQ, ADR, CI/CD, migration, lockfile in chat. Keep them inside files. Explain files in one sentence only if asked.
- Announce progress at milestones in plain words: "Bước 2/6: đang thiết kế màn hình". Show something the user can look at (screenshot, link, or "open X, you should see Y") after the first working slice.
- Ask through interactive forms (`interactive-forms.md`): at most 4 questions per round and at most 2 rounds before the summary, multiple choice with a recommended default: who uses it, the top 3 things it must do, what it must NOT do, language and currency (e.g. Vietnamese UI, VND), budget/time limits.
- Business rules (price, tax, invoice, discount, customer data) are never assumed: ask.
- Approval gate: before coding, show a one-page summary: "The app will let you... / It will not... / What you will see when done / What it needs to run (accounts, cost only from facts given)". Proceed only on an explicit yes. Repeat the gate before spending, publishing or deleting.
- Final report template: **Works now** / **Works partly** / **Stuck** (maps to VERIFIED / PARTIAL / BLOCKED); how to open it in 1-2 steps; what is not done; what it costs to run (only known figures, else "chưa đủ dữ liệu"); 3 next choices. Technical details go in an appendix.
- Failure message: what happened, what it means for you, my recommendation, the one decision I need.
- Every message follows the response frame (`response.md`): where we are in plain words, what is done, what is next, what you need to decide with my recommendation. Never end with an open question like "bạn muốn gì tiếp?".
