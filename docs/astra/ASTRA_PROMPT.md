Copy everything below the line into Astra, and attach `vireon_register_reference.zip` (same folder).

---

I need you to write a small fictional company case, as data files, for a blind test. Please follow the format exactly.

**Background.** We built a tool for the Atenos hackathon challenge ("See the response before you move"). Atenos keeps a company's strategic decisions in a decision register: decisions, the load-bearing assumptions behind each one, an instrument that watches each assumption (with holding / weakened / not-holding bands), dated readings of those instruments, the people who own them, and the meetings and follow-ups around them. Part of our tool reads a register like that and looks for problems a leadership team would want to know about before committing. So far we've only tested it on one company, Vireon (the challenge's case). I want to test it on a company we've never seen, with problems we don't know about.

**The attached zip** has Vireon's register files and the case README. Use them only as a reference for the format: the exact file names, the exact column names in the exact order, and the style of the values (ids in kebab-case, dates as YYYY-MM-DD, bands written like "below 10", "10 to 15", "15 or more", statuses like "holding" / "weakened" / "not holding"). Don't reuse Vireon's industry, names or story.

**What to create:**

1. A fictional company in a different industry from industrial pumps (for example a software company raising prices, a retailer entering a new country, a hospital group changing suppliers, or anything you like). Pick a case date and keep every date consistent with it.
2. These seven CSV files, with exactly the same columns as the Vireon files in the zip:
   - `decisions.csv`: 4 to 6 decisions, at least one still open and at least one adopted.
   - `assumptions.csv`: 10 to 15 assumptions, each tied to a decision, some load-bearing.
   - `instruments.csv`: one instrument per watched assumption, with holding / weakened / not-holding bands. Not every assumption has to have one.
   - `instrument_readings.csv`: 2 to 4 dated readings per instrument, oldest first, the latest close to the case date.
   - `people.csv`: 5 to 8 people with roles.
   - `meetings.csv`: 2 to 4 meetings.
   - `follow_ups.csv`: 3 to 6 follow-up actions with owners, due dates and statuses.
   - Optional: a `README.md` of a few paragraphs describing the company and the decisions, like the Vireon one.
3. **Hide 5 to 8 problems in the data**, the kind a careful chief of staff would flag before a leadership meeting. Choose them yourself and don't make them obvious. Some ideas, but you don't have to use these, and please include **at least two kinds that are not on this list**:
   - two assumptions on different decisions that can't both be true;
   - a load-bearing assumption that has no instrument or no owner;
   - an instrument whose latest reading crossed its band while the assumption's `latest_status` wasn't updated;
   - a decision whose tripwire has been met but which is still marked adopted;
   - a follow-up that is overdue relative to the case date;
   - a decision labelled reversible whose description commits hard-to-reverse money or hires.
4. Keep the data internally consistent apart from the problems you planted on purpose, so that every problem is something a reader could find in the files, not a typo.

**What to give back, as two separate things:**

- **A zip of the CSV files (and the optional README).** This is the only thing we will see.
- **An answer key, `ANSWER_KEY.md`, kept separate.** For each planted problem: a short title, the files and rows involved, and why it matters. Please give this one only to Frank, not to us, so the test stays blind.

Thanks!
