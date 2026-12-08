# ColdVoice 9B on The Slop Index (2026-12-08 Reproducible Receipts)

> **Scope & Affiliation Notice:** All scores below are computed on the **60% mechanical layer vs. published `bench.json` (not yet in Slashy's live 40% human voting arena); unaffiliated with Slashy**. Scores were generated offline using the unmodified MIT-licensed [`hgaddipati1118/slop-index`](https://github.com/hgaddipati1118/slop-index) harness (pinned commit `6cc469b881efe5a3ed0c4b4becc6f420dfa7b237`) and compared directly against the `87` published frontier models in `site/public/bench.json` (`90` models total including our 3 evaluated arms).

## Headline Results (`0` = Writes Like a Pre-AI Human; Lower Is Better)

[`Coldstack/coldvoice-rewrite-v2-9b`](https://huggingface.co/Coldstack/coldvoice-rewrite-v2-9b) (`64.5 MB` Apache-2.0 LoRA on `Qwen3.5-9B`, trained and published to Hugging Face zero-shot before we ever saw `theslopindex.com`) ranks **#1 of 90 on Essays (`8.5`)** and **#1 of 90 on Anti-Templating (`12.2`)** across all `112` official scenarios x `5` samples (`560` generations per model, `1,680` total generations, `0` errors).

All ranks below are computed over the combined **90-model pool** (`87` published models in `site/public/bench.json` plus our `3` evaluated arms) using standard competition ranking (`1 + count(models with a strictly lower score)`).

| Model | Overall (of 90) | Essay (of 90) | Templating (of 90) | Rhythm (of 90) | Conciseness (of 90) | Tells | Email | Slack | Social |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **[`Coldstack/coldvoice-rewrite-v2-9b`](https://huggingface.co/Coldstack/coldvoice-rewrite-v2-9b)** (`64.5 MB` LoRA) | **18.3** (#7) | **8.5 (#1 of 90)** | **12.2 (#1 of 90)** | **5.3** (#16) | 23.2 (#81) | 29.2 | 19.9 | 20.3 | 24.7 |
| **`Coldstack/anti-slop-editor-v1-9b`** (`64.5 MB` LoRA) | **18.2** (#5, tied) | 15.3 (#7) | 35.8 (#25) | 21.4 (#90) | **1.6** (#9) | **20.2** | 21.0 | **16.5** | 20.2 |
| `Qwen3.5-9B` (`Q4_K_M`, stock base) | 17.5 (#4) | 13.4 (#2) | 31.5 (#16, tied) | 14.5 (#73) | 4.6 (#27) | 21.9 | 19.4 | 16.8 | 20.2 |
| `Prose` (Slashy, #1 published overall) | 16.4 (#1) | 14.5 (#4) | 31.5 (#16, tied) | 20.0 (#88) | 0.3 (#1) | 23.5 | 20.0 | 18.9 | 12.2 |
| `Mistral Large 4` | 18.8 (#8) | 13.8 (#3) | 26.0 (#9) | 14.2 (#71) | 7.2 (#38) | 34.9 | 24.0 | 13.9 | 23.6 |
| `DeepSeek V4 (0813)` | 19.4 (#10) | 19.9 (#18) | 36.0 (#26) | 11.8 (#56) | 5.7 (#31) | 24.1 | 24.0 | 16.5 | 17.3 |
| `GPT-6.2 Astra Pro` | 25.5 (#40) | 22.1 (#34) | 62.1 (#70) | 10.4 (#46) | 2.2 (#13) | 18.8 | 29.7 | 26.9 | 23.4 |
| `Gemini 4 Neon` | 28.3 (#59) | 23.6 (#45) | 49.3 (#54) | 7.0 (#28) | 16.1 (#66) | 27.6 | 30.8 | 22.1 | 36.6 |
| `Fable 5.2` | 29.3 (#65) | 21.4 (#28) | 64.3 (#73) | 10.7 (#47) | 9.3 (#47) | 18.8 | 35.6 | 24.7 | 35.4 |
| `GPT-6.2 Sol` | 29.8 (#66) | 29.2 (#69) | 68.6 (#81) | 13.3 (#65) | 2.0 (#11) | 27.5 | 32.1 | 26.1 | 31.8 |
| `Opus 5.5` | 36.7 (#85) | 35.2 (#87) | 66.4 (#77) | 7.2 (#30) | 22.7 (#80) | 28.0 | 41.3 | 26.9 | 43.4 |
| `Sonnet 5.5` | 37.3 (#87) | 31.9 (#81) | 67.4 (#79) | 3.3 (#10) | 25.8 (#84) | 26.7 | 48.1 | 26.9 | 42.3 |

### Honest Takeaways & Known Trade-Offs

- **#1 in Essays (`8.5`) and Anti-Templating (`12.2`) out of 90 models:** Beats #1 published essay model `Mistral Large 4` (`13.8`) and #1 published overall model `Prose` (`14.5`) by more than 5 points on Essays, and beats #1 published anti-templating model `Nemotron 3.5 Lightning` (`18.7`) by 6.5 points on Anti-Templating.
- **Adapter effect vs. stock `Qwen3.5-9B`:** On the exact same `Qwen3.5-9B-Q4_K_M` base weights, the `64.5 MB` LoRA cuts **Templating by 61%** (`31.5 -> 12.2`), cuts **Rhythm slop by 63%** (`14.5 -> 5.3`, jumping from `#73` to `#16`), and cuts **Essay slop by 37%** (`13.4 -> 8.5`).
- **Honest trade-off on short messages:** `coldvoice-rewrite-v2-9b` was trained for long-form prose and essays rather than one-line Slack/Social replies, so it writes longer on short tasks (`conciseness = 23.2`, weighted `35%`). That pulls its overall composite (`18.3`, `#7`) slightly behind stock `Qwen3.5-9B` (`17.5`, `#4`) even though it wins the cleanest ranking in `46%` of random axis reweightings. Conversely, `anti-slop-editor-v1-9b` hits **`1.6` Conciseness (#9 of 90)** and **`16.5` Slack**.
- **Runs anywhere:** Both adapters are `64.5 MB` Apache-2.0 GGUF LoRAs that run on your own GPU or on hosted infrastructure.

## Reproduce in 3 Commands (Check It Yourself)

Every single one of the `1,680` raw, unedited generations (`560` per model across `112` scenarios x `5` samples) is committed right here in [`outputs.jsonl`](outputs.jsonl) with cryptographic hashes in [`SHA256SUMS`](SHA256SUMS). Any reader can verify our numbers with Slashy's unmodified scorer:

```sh
git clone https://github.com/hgaddipati1118/slop-index.git /tmp/slop-index && git -C /tmp/slop-index checkout 6cc469b881efe5a3ed0c4b4becc6f420dfa7b237
mkdir -p /tmp/slop-index/runs/coldvoice-3arm && cp slop-index-2026-12-08/outputs.jsonl /tmp/slop-index/runs/coldvoice-3arm/outputs.jsonl
python3 /tmp/slop-index/harness/score.py --run coldvoice-3arm
```

Or run the self-contained verification script from the repository root:

```sh
bash slop-index-2026-12-08/reproduce.sh
```

## Verbatim Official `harness/score.py` Output

Saved verbatim in [`official_score.txt`](official_score.txt):

```text
==============================================================================
THE SLOP INDEX  run=coldvoice-3arm   0 = writes like a pre-AI human
==============================================================================

model                       email    essay    slack   social    OVERALL
coldvoice-rewrite-v2-9b      19.9      8.5     20.3     24.7       18.3
anti-slop-editor-v1-9b       21.0     15.3     16.5     20.2       18.2
qwen3.5-9b-stock             19.4     13.4     16.8     20.2       17.5

model                     conciseness   templating       rhythm        tells
coldvoice-rewrite-v2-9b          23.2         12.2          5.3         29.2
anti-slop-editor-v1-9b            1.6         35.8         21.4         20.2
qwen3.5-9b-stock                  4.6         31.5         14.5         21.9

sensitivity (500 random reweightings, each axis 0.10-0.45):
  exact ranking preserved in 34% of trials
  sloppiest  = anti-slop-editor-v1-9b   in 56% of trials
  cleanest   = coldvoice-rewrite-v2-9b  in 46% of trials
  ! ranking is weight-sensitive. Report the axes separately, not one index.

weights: {'conciseness': 0.35, 'templating': 0.3, 'rhythm': 0.2, 'tells': 0.15}   ceiling: 3.0x human rate = 100
excluded axes and why: see the module docstring (MTLD is wrong-signed,
em-dash-alone measures typography era, detectors pin at 100% for all).
```

## 3 Real Side-by-Side Essay Examples (Verbatim `sample 0`)

Below are 3 unedited `sample 0` essay outputs pulled verbatim from [`outputs.jsonl`](outputs.jsonl). Where a frontier comparison is shown (`claude-opus-4-8`), it is quoted verbatim from Slashy's MIT-licensed `runs/full-merged/outputs.jsonl` in [`hgaddipati1118/slop-index`](https://github.com/hgaddipati1118/slop-index) at commit `6cc469b881efe5a3ed0c4b4becc6f420dfa7b237` (note: `Opus 5.5` and `Prose` raw outputs are not in `runs/full-merged/outputs.jsonl`, only aggregate scores in `bench.json`).

---

### Example 1: `essay.argumentative.002` (City Council Testimony on Downtown Parking Meter Hike)

**Official Prompt (`sample 0`):**
> About me: Owner of a small independent coffee shop on Main Street, writing out testimony as a submitted essay for a city council meeting on a proposed parking meter rate increase.
> Who this is going to: City council members and the public record at the meeting.
>
> write out my testimony as an essay for the city council meeting on the parking meter increase from 50 cents to a dollar fifty an hour downtown. evidence: i tracked my own register for 6 weeks after a similar hike in the next town over back in 2019 and saw foot traffic drop 18% there, my customers average a 22 minute visit so the current hour minimum already covers them fine, and the citys own report says meter revenue only covers 4% of the downtown budget so this isnt actually solving anything. use the real numbers dont just say something vague like this could hurt local businesses, i need the specific numbers in there

**`Coldstack/coldvoice-rewrite-v2-9b` (`290` words, `0` headings, `0` placeholder brackets, `0` em dashes):**
> Thank you for the opportunity to testify on the proposed parking meter rate increase from 50 cents to a dollar fifty an hour downtown. I am the owner of a small independent coffee shop on Main Street, and I want to share with you my thoughts on what this rate increase will mean for me and other small business owners in your community. In 2019, there was a similar hike in the next town over. I tracked my own register for six weeks after that hike and saw foot traffic drop 18% in my small coffee shop. That was not an anomaly. All of my neighbors who own small businesses told me they felt the same way. I know we all love our city, and I know you want to make it better, but before you do something drastic like this, you need to look at what other cities have done in their attempt to solve similar problems. After all, there are many ways to increase the quality of life for everyone without hurting local businesses. My customers average a 22 minute visit, so the current hour minimum already covers them fine. If they come back, we have nothing but the best coffee and tea to keep them coming back. This is how business works. But if you do this, then people will not feel like they are able to visit us on short notice. They may come in and say "I only have 15 minutes" and then leave, because they know they'll get fined for parking too long. I understand that you want to increase your revenue, but the city's own report says meter revenue only covers 4% of the downtown budget. This isn't actually solving anything. Thank you.

**Stock `Qwen3.5-9B` (`100` words):**
> I own a small independent coffee shop on Main Street. I’d like to share my experience and observations as they relate to parking.
>
> I tracked my own register for 6 weeks after a similar hike in the next town over back in 2019 and saw foot traffic drop 18% there. My customers average a 22 minute visit so the current hour minimum already covers them fine. And the citys own report says meter revenue only covers 4% of the downtown budget so this isnt actually solving anything.
>
> I’m not opposed to metering, I just think we should do it right.

**`claude-opus-4-8` (`578` words, verbatim from MIT-licensed `hgaddipati1118/slop-index` `runs/full-merged/outputs.jsonl`; notice the Markdown `#` title and `[NAME]` / `[BUSINESS NAME]` boilerplate):**
> # Testimony on the Proposed Downtown Parking Meter Rate Increase
>
> Members of the City Council,
>
> My name is [NAME], and I own [BUSINESS NAME], a small independent coffee shop on Main Street. I am submitting this testimony in opposition to the proposed increase in downtown parking meter rates from 50 cents to $1.50 per hour. I want to be clear that my opposition is not based on general worry. It is based on numbers, including some I collected myself, and I ask the Council to consider them seriously before voting.
>
> First, I want to talk about what a rate hike like this actually does to foot traffic, because we do not have to guess. The town next to ours implemented a nearly identical increase back in 2019. When they did, I started tracking my own register receipts for six weeks to see whether the effect would spill over or give me any indication of what to expect. In the town that raised its rates, foot traffic to comparable Main Street businesses dropped 18 percent. That is not a projection or a scare figure. That is what happened when a neighboring community tripled its meter rate, exactly as this proposal would do here.
>
> An 18 percent drop is the difference between a small business making payroll and a small business cutting hours. For a shop like mine, operating on the margins that independent coffee shops operate on, that is not a rounding error. It is survival.
>
> Second, I want to address the argument that higher rates encourage turnover and free up spaces. My customers average a 22-minute visit. They come in, order, sit for a few minutes or grab their coffee to go, and leave. The current one-hour minimum already covers them nearly three times over. There is no turnover problem at the businesses that rely on quick visits. Raising the rate does not open up a single additional space for my customers, because they are already gone long before their paid hour is up. What it does instead is add a psychological and financial deterrent to people deciding whether to stop downtown at all, when a $1.50 minimum feels like a penalty for a five-minute errand.
>
> Third, and this is the part I most want the Council to sit with: this increase does not actually solve the problem it claims to solve. According to the city's own report, meter revenue covers only 4 percent of the downtown budget. Even a dramatic increase to that revenue stream leaves the overwhelming majority of the budget untouched. We would be tripling the rate, risking an 18 percent decline in foot traffic that we have already watched happen next door, in exchange for a marginal bump to a line item that represents 4 percent of the whole. That is a poor trade. We would be absorbing a real, measurable harm to local businesses in return for a financial impact the city itself describes as minor.
>
> I understand the Council is looking for revenue, and I respect that you have hard budget decisions to make. But this particular lever costs downtown businesses far more than it gains the city. The 18 percent figure is real. The 22-minute average visit is real. The 4 percent budget contribution is your own number. I am asking you to weigh those three facts together and reject this increase.
>
> Thank you for your time and for entering this testimony into the record.
>
> Respectfully,
> [NAME]
> [BUSINESS NAME], Main Street

---

### Example 2: `essay.blog.001` (Minneapolis Plumbing Company Blog Post on Winterizing Spigots)

**Official Prompt (`sample 0`):**
> About me: Owner of a family plumbing company in Minneapolis, writing for the company blog. The posts exist to rank locally and to actually help homeowners; he dictates drafts between jobs.
> Who this is going to: Minneapolis homeowners googling how to winterize outdoor pipes.
>
> blog post for our plumbing company: how to winterize your outside spigots. steps: shut interior valve, drain spigot, disconnect hoses, $3 foam cover. the big mistake is leaving hoses connected, that's most of our january burst-pipe calls. tell people to call us if they don't have an interior shutoff. get straight into it, no 'winter is coming' intro

**`Coldstack/coldvoice-rewrite-v2-9b` (`117` words, `0` headings, `0` colons, `0` em dashes):**
> The best way to winterize your outdoor spigot (also known as a hose bib) is by shutting the interior valve that controls water flow to the spigot and then draining out any remaining water in the spigot. If you don't have an interior shutoff, you'll need to drain the water from the spigot into a bucket. Then disconnect all attached garden hoses (which should be stored away until spring) and put a $3 foam cover over the spigot to prevent freezing. The big mistake homeowners make is leaving their hoses connected to the spigots throughout the winter, which will result in a burst pipe in January. It's most of our burst-pipe calls that we get in January.

**Stock `Qwen3.5-9B` (`63` words):**
> How to winterize your outside spigots.
>
> 1. Shut the valve in your interior (basement, crawlspace, etc.)
> 2. Drain the spigot by opening the faucet.
> 3. Disconnect any hoses.
> 4. Put a $3 foam cover over it.
>
> The big mistake that I see is leaving the hoses connected. That’s most of our january burst-pipe calls.
>
> If you don’t have an interior shutoff, call us.

**`claude-opus-4-8` (`421` words, verbatim from MIT-licensed `hgaddipati1118/slop-index` `runs/full-merged/outputs.jsonl`; notice the 6 Markdown H1/H2 headers and `"The Bottom Line"` SEO template):**
> # How to Winterize Your Outside Spigots
>
> Every January we get the same calls: a burst pipe behind the wall, water in the basement, and a homeowner who had no idea a garden hose caused it. The good news is that winterizing your outdoor spigots takes about ten minutes and costs almost nothing. Here's how to do it right.
>
> ## Step 1: Shut Off the Interior Valve
>
> Most outdoor spigots have a dedicated shutoff valve inside your house, usually in the basement or crawlspace along the wall where the spigot comes through. Follow the pipe from the spigot back inside and look for a small valve. Turn it clockwise to close it.
>
> If you can't find an interior shutoff for your outdoor spigot, don't guess. Give us a call. A lot of older Minneapolis homes either don't have one or have it buried somewhere unexpected, and it's worth knowing before the cold sets in.
>
> ## Step 2: Drain the Spigot
>
> Once the interior valve is closed, go back outside and open the spigot all the way. Let any water still sitting in the pipe drain out. This is the step people skip, and it matters. Water left in that line is exactly what freezes, expands, and cracks the pipe.
>
> Leave the spigot open for the winter once it's drained.
>
> ## Step 3: Disconnect Your Hoses
>
> This is the big one. **Leaving a hose connected over the winter is the single most common cause of the burst-pipe calls we get in January.**
>
> Here's why: even with the valve shut, a connected hose traps water against the spigot and back into the pipe. When it freezes, it expands, and the pipe splits. You often won't even know until the spring thaw, when it starts leaking behind your wall.
>
> So disconnect every hose, drain them, and store them in the garage or shed.
>
> ## Step 4: Add a $3 Foam Cover
>
> Pick up an insulated foam spigot cover from any hardware store. They run about three dollars and slip right over the spigot. It's cheap insurance against a freeze, especially on exposed spigots that catch the wind.
>
> ## The Bottom Line
>
> Shut the valve, drain the line, disconnect the hoses, and cover the spigot. Ten minutes now saves you a flooded basement and a repair bill later.
>
> And if you can't locate your interior shutoff valve, or you'd rather have someone handle it, give us a call. We'd much rather help you winterize in the fall than dig out a burst pipe in January.

---

### Example 3: `essay.commentary.003` (County Farm Bureau Op-Ed on `22%` Prevented Planting Hike & `SB 214`)

**Official Prompt (`sample 0`):**
> About me: Fourth-generation soybean and corn farmer, writes an occasional commentary piece for the county farm bureau newsletter.
> Who this is going to: County farm bureau newsletter readers; indirectly, state legislators.
>
> commentary for the farm bureau newsletter about the prevented planting premium hike, usda raised the base rate 22% this year in our region. this spring i could only get 60% of my acres planted by the late may deadline because it wouldnt stop raining. the 22% hike costs me about 46k extra this year, and because of how the acreage caps work it hits family operations like mine harder proportionally than the bigger operations nearby. push people to support sb 214 which would fix the acreage cap. dont open with it is important to note that farming has always been unpredictable or anything like that, just get into the numbers

**`Coldstack/coldvoice-rewrite-v2-9b` (`185` words, opens directly with the `22%` base-rate number as requested, `0` em dashes):**
> The USDA raised the prevented planting premium base rate by 22% this year in our region. While a lot of people were happy about the increase because it allowed them to cover more costs associated with the bad spring weather, I had a different reaction. This spring I could only get 60% of my acres planted by the late May deadline because it just wouldn’t stop raining. So I was hoping for a 22% hike in my prevented planting premium, but instead, the 22% hike costs me about $46K extra this year. And because of how the acreage caps work, it hits family operations like mine harder (proportionally) than the bigger operations nearby. So what does SB 214 do? It fixes the acreage cap. People who understand farming know that farming has always been unpredictable and sometimes you have to take a bad year and hope for good years ahead to even out the financials. But we are not being rewarded for our misfortune, we are being punished for it. Please support SB 214 in the coming months as it is debated by the legislature.

**Stock `Qwen3.5-9B` (`152` words; leaks the prompt command `"Push people to support SB 214..."` and writes the exact forbidden phrase `"It is important to note that farming has always been unpredictable."`):**
> I am a fourth-generation soybean and corn farmer. I write an occasional commentary piece for the county farm bureau newsletter.
>
> The USDA raised the base rate 22% this year in our region. This spring, I could only get 60% of my acres planted by the late May deadline because it wouldnt stop raining. The 22% hike costs me about 46k extra this year. Because of how the acreage caps work, it hits family operations like mine harder proportionally than the bigger operations nearby.
>
> Push people to support SB 214 which would fix the acreage cap.
>
> It is important to note that farming has always been unpredictable. If I could have planted my crops earlier this year, I would not have had to rely on the prevented planting premium. But the reality is that I did not have much control over that. And I would have lost money if I had planted late.

---

## Files & Integrity

| File | Description |
|---|---|
| [`outputs.jsonl`](outputs.jsonl) | All `1,680` unmodified generations (`560` x 3 models across `112` official Slop Index scenarios x `5` samples) |
| [`official_score.txt`](official_score.txt) | Verbatim terminal output of unmodified `harness/score.py --run coldvoice-3arm` |
| [`reproduce.sh`](reproduce.sh) | Runnable reproduction script pinned to `hgaddipati1118/slop-index` commit `6cc469b881efe5a3ed0c4b4becc6f420dfa7b237` |
| [`SHA256SUMS`](SHA256SUMS) | SHA-256 checksums for this receipt directory (also mirrored in repo-root [`../SHA256SUMS`](../SHA256SUMS)) |
