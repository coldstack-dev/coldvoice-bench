# Data licences

The MIT `LICENSE` covers this project's own code and documentation. It does not replace the data licences below. The pack is **not** entirely public domain.

| Data | Licence |
|---|---|
| Track 1, `se-acct-10799424`: 30 Stack Exchange answers and the briefs adapted from them | CC BY-SA 4.0 (20 rows) or CC BY-SA 3.0 (10 rows). Each row in `references.jsonl` has its licence, link and attribution. If you share adapted text or briefs, use the same licence and state your changes. |
| Track 1, `pub-obama`: presidential remarks | US government work, 17 U.S.C. 105 |
| Track 1, `vert-kagan`: US Supreme Court opinions | US government work, 17 U.S.C. 105 |
| Track 2: sparks | MIT, from poseljacob. See `THIRD_PARTY_NOTICES.md`. |
| Track 3: FDA and Board of Veterans' Appeals decisions | US government works, 17 U.S.C. 105 |
| Track 4 | Contains no data files |

- **Withheld references:** 5 `pub-obama` references are withheld because they contain reporters' questions. Each has a SHA-256 and a reason instead of text. The briefs stay in, and none shares a 6-word run with those questions.
- **Changes to Stack Exchange text:** the answers were converted to plain text and may be excerpts. The briefs restate them.
- **Word and hash lists:** `lower_vocab.txt` is a sorted list of single words. It was built from 11 public corpora: the 3 Track 1 authors plus 8 whose text is not included (Sentelle, Chesterton, Bush, Trump, Stack Exchange account 5566, Austen, Scalia and Twain). `copy8_hashes.json` holds shortened hashes of 8-word sequences. Neither contains readable source passages, but short hashes can be tested against a guess.
- **Vocabulary-only sources:** the table below gives the basis for each of the 8. None of their text is in the pack. "Public domain" here means in the United States; other countries may differ.
- **Detector thresholds:** the human texts used to set them were not all cleared for redistribution, so only the resulting numbers are included.
- **People named in the data:** the federal decisions may name people, and some sparks contain public @handles. The handles are kept because the gate checks them.

## Vocabulary-only sources

| Source | Basis |
|---|---|
| Sentelle | Excerpts from D.C. Circuit opinions (Caselaw Access Project), labelled as by Judge David B. Sentelle. US government work, 17 U.S.C. 105. We found no headnotes or syllabus text. Only opening excerpts name the author, so authorship of the rest relies on the source label. The opinions quote other works. |
| Chesterton | Public domain in the US, published before 1931: *Orthodoxy* (Project Gutenberg 130), *Heretics* (470) and *What's Wrong with the World* (1717). |
| Austen | Public domain in the US, published before 1931: *Persuasion* (Project Gutenberg 105), *Mansfield Park* (141), *Sense and Sensibility* (161), *Lady Susan* (946), *Love and Freindship* (1212) and *Pride and Prejudice* (1342). |
| Bush, Trump, Scalia and Twain | Listed as public domain in our source records. We did not recheck each document. |
| Stack Exchange account 5566 | Listed as CC BY-SA in our source records, with no version. |

This file records the checks we did. It is not legal advice.
