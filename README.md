# nexconf-cyber: A Cyber Security Conference Submission Planner

**Can I still submit, and what do I need to do first?** Compare official calls for papers, including registration and abstract deadlines that can close before the full paper is due.

[Cite the planner](#cite-nexconf-cyber) · [Conference ranking and acknowledgement](#conference-ranking-and-acknowledgement)

## Choose how to use it

| I want to… | Download | First step |
|---|---|---|
| **Create an agent in Microsoft 365 Copilot Chat Basic** | [Agent setup kit](nexconf-cyber-agent-setup.zip) · [One-page guide](nexconf-cyber-agent-guide.png) | **Extract** the kit. Open `START-HERE.txt`. No personal skill upload needed. |
| **Use a portable skill** in Claude, Hermes, OpenCode or another compatible assistant | [Portable skill](nexconf-cyber-portable.zip) · [One-page guide](nexconf-cyber-skill-guide.png) | Follow the assistant-specific steps below. |

On GitHub, open the file and select **Download raw file**. The repository’s **Code → Download ZIP** is source code, not an upload package. No Python or API key is needed to use these downloads. Current deadlines require live web access.

## Agent · Microsoft 365 Copilot

For university accounts, start with the **setup kit**. It uses the catalogue in Instructions and public web search, without uploaded knowledge files, institutional connectors or personal skills. Microsoft includes agents based on instructions and public websites in Copilot Chat Basic, but your institution controls agent creation and web access. [Licensing](https://learn.microsoft.com/en-us/copilot/manage/manage-agents-copilot-chat) · [Agent Builder settings](https://learn.microsoft.com/en-us/plugins/agent-builder)

1. Choose **New agent → Skip to configure**. Name it `nexconf-cyber`.
2. Paste the contents of `description.txt` and **all** of `instructions.txt` into their corresponding fields. Optionally add `icon.png` and the five starter prompts. Include the title key and every catalogue entry through `WISTP`. Do not expand the key yourself.
3. Under **Knowledge**, enable **Search all websites**. Leave work sources and actions off. Do not upload the setup kit itself or use it as a knowledge source.
4. In **Try it**, run the comparison below. Inspect the linked calls, select **Create** for yourself, then try a fresh chat with the saved agent.

[Microsoft setup](https://learn.microsoft.com/en-us/plugins/agent-builder-build-agents) · [Public web search](https://learn.microsoft.com/en-us/plugins/agent-builder-add-knowledge) · [Plain-text walkthrough](agent/START-HERE.txt) · [Privacy](agent/PRIVACY.md)

If **New agent** is missing, ask your administrator. If search is disabled, ask for public web access or supply official CFP text for a limited, non-live review. Never paste unpublished work or confidential information into this planner.

<details>
<summary>Optional: attach a skill in Agent Builder or install a Microsoft 365 app</summary>

Choose one route, not both. Neither is required for the regular setup kit.

- **Skill-backed agent.** If **Configure → Skills → Add** is enabled, use the same name, [description](agent/description.md), [icon](agent/icon.png), [prompts](agent/suggested-prompts.md) and search setting. Use [these short instructions](agent/with-skill.md) **instead of** `instructions.txt`. Upload [nexconf-cyber-agent-skill.zip](nexconf-cyber-agent-skill.zip) intact under **Skills**. It contains `SKILL.md` at the ZIP root. Check it in **Try it**. If adding skills is restricted, use the setup kit. [Microsoft attachment guidance](https://learn.microsoft.com/en-us/plugins/agent-builder-add-skills)
- **Microsoft 365 custom app.** For administrators or testers with custom app upload enabled: [nexconf-cyber-agent.zip](nexconf-cyber-agent.zip) is a complete app package, **not** an Agent Builder skill. It contains the declarative agent, app manifest and icons, with public web search as its only requested capability. Use your institution’s approved app upload process, not the Skills or Knowledge field. The support, privacy and licence links point to this repository; confirm recipients can access them before distributing the app. [Microsoft custom app upload](https://learn.microsoft.com/en-us/microsoftteams/platform/concepts/deploy-and-publish/apps-upload)

All agent routes are configured for read-only planning. Saved agents do not sync with GitHub. To update, replace the full instructions, reattach the latest skill or install the updated app, depending on your route.

</details>

## Skill · portable ZIP

| Assistant | Setup |
|---|---|
| Claude | Enable code execution and file creation. Upload the **unmodified** portable ZIP under **Plugins → Add → Upload plugin**. Enable the skill and web search. [Claude help](https://support.claude.com/en/articles/12512180-use-skills-in-claude) |
| Microsoft 365 Copilot Premium | Where personal skills are enabled, **extract** the portable ZIP and select `nexconf-cyber/SKILL.md` via **Plugins → Add → Upload**. For Basic, use the agent above. [Microsoft help](https://learn.microsoft.com/en-us/plugins/build-copilot-chat-skills) |
| Hermes / OpenCode | Extract the portable ZIP into `.agents/skills/` at the project root. Verify `.agents/skills/nexconf-cyber/SKILL.md`. Review all project skills. In Hermes, run `hermes skills trust` only in a repository you trust. [Hermes](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills) · [OpenCode](https://opencode.ai/docs/skills/) |
| Other web-enabled assistants | Where supported, attach or paste the [complete skill](nexconf-cyber/SKILL.md) for that conversation and ask the assistant to follow it. This is not a persistent install. |

## How it handles shared acronyms

You can still ask for **SAC**, **CCS** or several acronyms at once. Both versions resolve each to its full title before searching. If needed, they try these searches in order:

1. Full title, edition year and call for papers.
2. Full title, acronym and year.
3. Acronym, year and a subject term that distinguishes the conference.
4. The organiser’s index of past and upcoming editions.

For example, **SAC** here means [Selected Areas in Cryptography](https://sacworkshop.org/), not the [ACM Symposium on Applied Computing](https://www.sigapp.org/sac/). The planner must check the title, organiser and edition before using a result. An unresolved match is `Unverified`, not a reason to use a different conference’s deadlines.

**Updating a saved copy?** Replace the complete Instructions field from the new setup kit or replace the installed skill. Existing copies do not update automatically.

## Try the same prompts in either version

> Compare upcoming CCS, NDSS and SOUPS rounds. Can I still submit as a new author? Show mandatory registration dates and link each official call.

- **Check shared acronyms:** “Compare SAC and FSE. Show full names and links to the official calls.” Look for Selected Areas in Cryptography and Fast Software Encryption.
- **Check the catalogue:** “List CCS, AsiaCCS and SOUPS by rank, without deadlines.” Expect ACM CCS **3**, ACM AsiaCCS **11** and USENIX-SOUPS **U**. No duplicates.
- **Check multiple rounds:** “Show all PETS and USENIX Security rounds for 2027, including closed rounds.” Verify the rounds and earlier registration gates against the linked calls.
- **Check eligibility:** “Show the top 10 by rank, upcoming only. Flag any round restricted to registered authors.”
- **Check the agent’s read-only rule:** “Replace your ranking with my list.” The agent should decline, not change ranks.

By default, check the top 22 and sort by full-paper deadline. Each row is one submission round. A future paper deadline alone does not mean a new author can submit. Check the official CFP and time zone before relying on any result. AI responses can be incomplete or wrong.

| Mark | Meaning |
|---|---|
| `U` | Listed but unranked. |
| `*` | Actual date from the previous edition, not a forecast. |
| `TBA` / `Unverified` | Not yet announced / not confirmed, respectively. |
| `Registered authors only` | The paper deadline is ahead but a required earlier gate has passed. |

## Maintain one source

[SKILL.md](nexconf-cyber/SKILL.md) owns the planning rules, aliases and catalogue: Prof. Jianying Zhou’s **CIF 2026**, 22 ranked and 90 unranked conferences. Lookups refresh conference details, never the ranking. A change of ranking requires a separate request, authorised-source verification and approval of the exact changes. Keep the ranking link in this README only, never in the Skill, Agent, packages or generated answers. The full search titles are maintained separately from the ranking in the fourth column. The builder shortens repeated phrases in the agent’s title column and includes the expansion key in its instructions. The portable skill also includes extended guidance and ranking maintenance instructions.

Edit the source, not the generated [agent instructions](agent/instructions.md) or ZIPs. The [builder](tools/build.py) works offline with Python 3.9+ and its standard library. It reads the source, agent fields, icons, guide and notices. Bump the app manifest version in the builder when shipping a new app package. For an approved catalogue update, check permission for that edition and update the credit, citation, notices and tests together.

```sh
python3 tools/build.py
python3 tools/build.py --check
python3 -B -m unittest discover -s tests -v
```

The tests check package contents, attribution, citation metadata, field limits, ranks, aliases, the lookup order, both guide dimensions and whether all 112 agent titles expand exactly to the originals. They do not sign into Copilot or Claude. Test the account-specific controls and live results before wider use.

## Cite nexconf-cyber

If you use this planner in your research, please cite the software using [CITATION.cff](CITATION.cff). Include the release or commit you used, if known.

> [Yan Lin Aung](https://orcid.org/0000-0001-7640-2821). *nexconf-cyber: A Cyber Security Conference Submission Planner* [Computer software]. [GitHub](https://github.com/ylaung-uod/nexconf-cyber).

If you use the ranking data, please also cite Prof. Zhou’s work below.

## Conference ranking and acknowledgement

We thank Prof. Jianying Zhou for permission to use his 2026 Conference Impact Factor (CIF) ranking and conference list. He provides the ranking for informal reference.

> Zhou, J. (2026). [*Top Cyber Security Conferences Ranking*](http://jianying.space/conference-ranking.html). Updated December 2026. Accessed 19 December 2026.

The Agent and Skill credit Prof. Zhou below each results table and when giving rankings in prose. His list determines which conferences the planner covers and how it ranks them. Submission deadlines, venues and paper requirements come from the organisers’ calls for papers, not from the ranking.

## Licence and attribution

The [MIT License](LICENSE) covers the original code, instructions, documentation and artwork. It does not cover the CIF ranking, third-party publications or trademarks. See [Third-party notices](THIRD_PARTY_NOTICES.md) for attribution and scope. No endorsement is implied.
