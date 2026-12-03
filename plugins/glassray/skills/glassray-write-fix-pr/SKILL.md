---
name: glassray-write-fix-pr
description: Write the pull request description for a code change that fixes a Glassray issue, so the people who review and release it can decide from the description alone. Use when someone asks to write, draft, shorten or check the PR description for an issue's fix, or to prepare the pull request for a fix that has been tested.
---

# Write the pull request for a fix

Produce a pull request description that lets the reader do three things without asking anyone: decide whether to merge, know where to look in the diff, and release the change and roll it back.

The reader is the developer who reviews and releases the change. They know their product and their code. They did not see the investigation, the evaluator or the experiments. Every sentence has to help with one of the three things above. What does not help is left out; the full detail stays in the fix test in Glassray.

This skill writes the description and shows it to the user. It does not change the branch: leave code changes uncommitted, and do not commit, push, rebase, open a pull request, replace a description that is already there or reply to comments on one. Tell the user what is needed and let them do it or ask for it. Run nothing that calls a model or spends money. Keep traces, replays and customer text out of the description: use made-up details in examples and say that they are made up.

## Gather the facts

1. **The issue.** Use the Glassray MCP connection for the requested workspace and project. Call `list_projects` to see which project this connection works in. If the person means another project, confirm it with them, then call `switch_project` with `project_for_chat` and carry its returned `glassray_project_id` on every project tool call in this chat. On an unpinned OAuth connection, also pass the default project's ID for writes and model calls when working in that project. If the tool only offers the old `project` argument, use a connection already scoped to the intended project. A connection that cannot switch is the wrong one to use, so say so and stop. Short IDs repeat across projects, so tell the user the issue's name before writing. Read the issue with `get_issue`: its short ID (`ISS-12`), its name exactly as Glassray shows it, the branch name a fix should use (`git_branch_name`), the token that links a pull request to it (`tracking_token`) and the pull requests already linked to it.
2. **The rate today.** Take it from the issue's latest evaluation in Glassray (`get_issue` gives the latest run; `get_run_results` gives its counts), with the count behind it and the dates or sample it covers. If you cannot read it, ask the user for it. This is the only "today" figure the description uses.
3. **The test of the fix.** List the issue's saved fix tests with `get_fix_test` and use the one whose fix commit is the commit that will be reviewed, with the settings the rollout turns on. Read the commits compared, the settings, the number of runs and the count in every outcome group: fixed, still flagged, broke, unstable, and any trace that was skipped, failed or got no verdict. When the newest test is of an older commit or other settings, say in the description which commit was tested and what changed since, and tell the user a retest would settle it. If there is no saved fix test, say so to the user and offer the `glassray-test-fix` skill. Without a test, write the description with no results and say plainly in it that the change is untested.
4. **The change.** Read the diff against the base branch at the commit that will be reviewed. List the files that matter, every flag or setting it adds, what it does when it fails, and what has to be run at release. Give the extra cost and time per unit of the product's work (per report, per reply, per call) from the fix test's runs or from figures the user has, and say whether they were measured in production or estimated. Do not run the code to measure them; if there is no figure, say so in the description.

Check each fact against the branch, not against notes or an earlier draft. A description that names a flag the branch does not have is worse than no description.

## The sections

Use these sections in this order. Aim for 500 to 800 words in total. Leave a section out only where the list says it can be.

1. **Issue line.** One line: the ID and name as they show in Glassray. `Issue: ISS-12, "Replies quote a refund window the policy doesn't give"`.
2. **The problem.** One paragraph: what goes wrong for the product's user, the rate today with its count, and how it was measured.
3. **One bold sentence.** What the pull request does, the rate today and the rate expected with the fix, the extra cost and time, and how many good cases it broke. A reader who stops here knows the trade.
4. **What goes wrong today.** Three or four short examples, labelled as made up. One line each: what was written, and why it is wrong.
5. **What the fix does.** One short block per change, numbered. Each names the file, the flag that turns it on and what it does in the product's terms. Say what does not change.
6. **What stops it doing harm.** What happens when the new code fails or times out, what it never touches, and what is logged. Put this in section 5 when it is one or two lines.
7. **Results.** Today against this pull request, and nothing else: one table of at most four columns, every rate with its count, the sample sizes, and what is still wrong after the fix. Give unstable, skipped and failed cases their own counts; never count them as fixed. Say once how the expected rate was worked out. Link the fix test or the issue in Glassray when the reader can open it; otherwise give no link.
8. **Rolling it out.** Numbered steps with the exact commands, who goes first, how the result will be checked after release, and the rollback. Any cost that starts at deploy, before a switch is turned on, goes in step 1.
9. **Needs your decision.** Each thing the reader has to choose, with what happens under each choice. Write "Nothing" when there is nothing; keep the heading so the reader knows it was considered.
10. **Tests.** One line: what the new tests cover and the result of the full suite.

The title starts with the issue ID and says what changes for the product: `ISS-12: replies only quote refund windows the policy gives`. Glassray links a pull request to the issue only when its branch, title or description carries the issue's `tracking_token` (`glassray-iss-12`); `ISS-12` alone does not link. A branch named with `git_branch_name` already has it. For any other branch, put the token on a last line of the description: `Glassray: glassray-iss-12`.

## The numbers

- **Give every rate with its count.** "14% (182 of 1,300 replies)", never a bare percentage. An expected rate has no count of its own: give the counts it was worked out from, once, in the results.
- **One "today".** The rate today is the one from production. A fix test's traces are chosen, mostly flagged ones with some clean ones, so the share flagged in the replay says nothing about production and is never given as a rate today. Lead with production's rate, give the replay's counts in the results, and connect the two in one sentence: "the replay fixed 26 of the 30 flagged replies and broke none of the 30 clean ones; applied to today's 14%, that is about 2%".
- **Expected rate.** Work it out the way the fix-testing skill does: today's rate × the share of flagged cases not fixed, plus the share of clean cases × the break rate. Count unstable cases as not fixed, or give a range. Call it expected, and say it is from replays.
- **Say what is unknown.** How much one run moves, whether cost and time were measured on the production key or estimated, and when the counts are too small to tell a modest change from chance.
- **The cases still wrong.** Say how many and what kind. A reader trusts the fixed ones more when the unfixed ones are named.
- **Leave the experiment out.** Variants that were tried and dropped, earlier versions and the order things were discovered in stay out of the description. One sentence may say why two changes ship together.

## The words

- Use the reader's words for their product: the names they give their outputs, steps and customers. Take them from their code and their own pull requests.
- No names from the investigation that the reader never saw: evaluator versions, internal labels for variants, sample nicknames.
- One name for each thing. If the flag is `refund_window_check`, it is never also "the guard" and "the validator". The issue has one ID, the one Glassray shows.
- Short sentences, plain verbs. Say what the code does, in the order it does it. "If the check fails, the reply is sent as it was written."
- State costs as plainly as benefits, in the same place.
- Write "we" for the people who made the change. When the reviewers are another team or company, say "your reports" and "your replies" for their product and data, and say who does each rollout step.
- No footer that says a tool generated the description, unless the repository's own pull requests carry one.

## Before it goes up

Check these and tell the user the result of each. Fix what is wrong in the description. For anything that needs a change to the branch or a reply on the pull request, say what is needed and leave it to the user.

1. **The description matches the branch.** Every file, flag, command and log message named in it exists at the head commit under that exact name. Check again after any new commit.
2. **The fix test is of this commit.** The test's fix commit is the head commit and its settings are the ones the rollout turns on. A commit, a rebase or a lint fix after the test makes the results older than the code.
3. **The branch is up to date with its base.** Say how many commits behind it is. A branch far behind is tested against old code.
4. **Automated review comments are dealt with.** Say how many lint and bot comments are open, so the user can fix or answer them before the reviewer has to sort them.
5. **Every link opens for the reader.** A page in a workspace they cannot sign in to is no use to them. Put the figures the reader needs in the description and link only what they can open. Never publish results, traces or replays somewhere else to make a link work: they are customer data.
6. **The numbers agree with each other.** The bold sentence, the table and the fix test in Glassray give the same figures.
7. **The length.** Over 800 words, cut the experiment, repeated caveats and detail the diff already shows. Under 400, check that rollout and results are complete.

## An example

Every detail here is made up. It shows the shape and the depth, for a product that drafts replies to customer emails.

```markdown
Issue: ISS-12, "Replies quote a refund window the policy doesn't give"

About 14% of replies about refunds tell the customer a refund window that is not in the policy (182 of 1,300 replies evaluated between 1 and 14 March). We measured this with the ISS-12 evaluator on your replies.

**This PR checks each refund window in a reply against the policy before the reply is sent and corrects the ones that differ. In replays on your replies, the rate is expected to go from 14% (182 of 1,300) to about 2%, for about 0.4¢ and 2 s more per reply. No reply that was right before became wrong.**

## What goes wrong today

The examples use made-up details.

- "You have 60 days to return it." The policy gives 30 days for that product.
- "Refunds are available within 14 days of delivery." The policy counts from the purchase date.
- "As a member you have 90 days." The policy has no separate window for members.

## What the fix does

**1. A check after the reply is written** (`app/replies/refund_window_check.rb`). Code finds each sentence that states a number of days next to "refund" or "return". One model call reads those sentences and the policy text for the product, and says which windows differ. Code replaces the number and the start date; no other wording changes.

The switch `refund_window_check` turns it on per account. With it off, nothing new runs. If the check fails or takes more than 10 s, the reply is sent as it was written, and `refund_window_check failed` is logged. Each correction is logged with the old and new window.

## Results in replays on your replies

We replayed 60 replies twice each at today's code and at this branch: 30 the evaluator flagged in production and 30 it passed. The same evaluator read every run.

| | Wrong window | Right replies made wrong |
|---|---|---|
| Today's code | 30 of 30 flagged replies | - |
| This PR | 4 of 30 flagged replies | 0 of 30 |

The fix corrected 26 of the 30 in both runs. Applied to today's 14%, that is about 2% (14% × 4/30). With 30 clean replies we can't rule out that it breaks up to about 1 in 10; the first accounts will show it.

The 4 still wrong all state the window as a date ("by 12 April") instead of a number of days, which the code does not look for.

Cost and time are averages over the 120 replayed runs on a test key, not measured in production.

## Rolling it out

1. Deploy the branch. Nothing changes and nothing extra is spent until the switch is on.
2. Turn on `refund_window_check` for five accounts of your choice.
3. After a week we measure ISS-12 on their new replies and send you the rate.
4. If it holds, turn it on for everyone.

**Rollback:** turn `refund_window_check` off. No deploy needed.

## Needs your decision

- **Which five accounts go first.** Any accounts with at least 50 refund replies a week will give a clear answer in a week.
- **Windows written as dates.** The 4 of 30 still wrong are all of this kind, about 2% of replies. We can extend the check to dates in a second PR; tell us if you want it.

## Tests

New specs for the sentence finder, the check and the switch. Full suite: 2,140 examples, 0 failures.

Glassray: glassray-iss-12
```

End by showing the user the description, the result of each check in "Before it goes up", and anything you could not verify. Opening or updating the pull request, merging, and changing the issue's status are the user's to do or to ask for separately.
