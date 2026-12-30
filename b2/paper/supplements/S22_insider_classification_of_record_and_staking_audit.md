# Supplementary File S22: Insider Classification of Record and Staking-Attribution Audit

**Corrected (December 29, 2026).** Until then this file called eleven of seventeen traced Safes independent and counted five untraced ones as insiders by default. The trace of May 30, 2026 had asked whether the deployer or a signer carries a public label. Now the signers of every Safe among the ten largest holders are read from the chains and compared with those of the projects' own Safes. Nine of the eleven share enough signers with a Safe of the project to count as the team's, and so do two of the five. Sections 1.1 to 1.3 and Part 2 say so now.

This file is the reviewer-facing index to the insider-classification and staking-attribution materials in the replication package. It documents, in three parts: (1) the evidence-traced per-survivor insider classification that the main text relies on for the insider-retention measure and the six-scheme robustness check; (2) the deployer-and-signer tracing of the Safes among the ten largest holders that resolves the team-confirmed-multisig rule; and (3) the two staking-attribution methodology results (token-level insider-share attribution for the two largest liquid-staking wrappers, and orchestrator-level bloc-voting concentration for Livepeer).

Every numeric value cited here reproduces from the one-command reproduction script and the persisted inputs in the replication repository (no scratch-directory dependency, no live-API calls at reproduction time). Reproduction entry points are listed in Part 4.

---

## Part 1: Insider classification of record (per survivor)

### 1.1 What the classification is

For each protocol, the top ten post-exclusion holders (the survivors of the protocol-controlled-address exclusion methodology) are classified as insider or non-insider. The classification of record uses Nansen entity labels as the primary signal, supplemented by on-chain deployer-and-signer tracing where the label is a bare or generic Safe or multisig with no protocol attribution. An insider is a protocol team, foundation, treasury, named investor or venture fund, vesting or lock contract holding a team or investor allocation, or a multisig demonstrably controlled by the protocol team. Centralized-exchange custody, decentralized-exchange liquidity pools, reward and emission distributor contracts, bridge and migration infrastructure, market makers absent project-seeding evidence, behavioral whale labels (for example "Token Millionaire" or "High Balance"), and bare unlabeled externally-owned accounts are not insiders.

The classification differs from a keyword-only rule in one load-bearing way: a bare Safe or multisig is not automatically counted as insider. It is counted as insider only when deployer-and-signer tracing establishes a protocol-team tie (the team-confirmed-multisig rule). By its signers a Safe is the team's when the signers that it shares with one Safe of the project are enough to move one of the two. A Safe of the project is one that the exclusions log or a public label gives to it, or one that owns a contract in that log. This rule de-counts the Safes that a keyword rule would over-count, and is what separates the classification of record from the keyword-floor lower bound used in the robustness sweep.

### 1.2 Per-survivor insider count (insiders of ten top-holder survivors)

The table below records, for each protocol with at least one insider survivor, the insider count over the ten survivors and the resolved insider entities with their roles. Nine protocols (Axelar, Curve, Grass, io.net, Jupiter, Livepeer, Optimism, Render, Wormhole) have zero insider survivors under the classification of record and are omitted from the entity column; their top-ten survivors are exchange custody, liquidity pools, distributor or bridge contracts, market makers, or unlabeled retail.

| Protocol | Insiders / 10 | Resolved insider entities (role) | Evidence basis |
|---|---|---|---|
| AAVE | 1 | Aave Ecosystem Reserve (treasury) | Entity label |
| Anyone | 1 | Vesting contract (vesting lock) | Entity label |
| ARB | 1 | Lightspeed Fund (investor) | Entity label |
| ATH (Aethir) | 4 | Aethir (treasury); MerkleVester (vesting); two Aethir Investment Recipients (investor) | Entity label |
| BAL | 1 | Balancer Shareholder (investor) | Entity label |
| COMP | 3 | Compound COMP Multisig (team multisig, signer-traced); Geoffrey Hayes (founder); Sablier Vesting (vesting) | Entity label + signer tracing |
| DIMO | 3 | three team multisigs (signers of the DIMO Foundation's Safe) | Signer tracing |
| DRIFT | 4 | Drift (treasury); Drift Investment Recipient (investor); Drift Foundation (foundation); Drift Custody Vaults (treasury) | Entity label |
| ENS | 1 | Nick Johnson (founder) | Entity label |
| ETHFI | 4 | three ETHFI Investment Recipients (investor); ether.fi DAO Treasury (treasury) | Entity label |
| GEOD (Geodnet) | 4 | ParaFi Capital (investor); three team multisigs (signers of GEODNET's treasury) | Entity label + signer tracing |
| GMX | 4 | two team SafeProxies (deployer-traced); GMX Timelock (treasury); GMX Vester (vesting) | Entity label + deployer tracing |
| GRT | 1 | The Graph Multisig (team multisig) | Entity label |
| HNT (Helium) | 1 | Helium (treasury) | Entity label |
| HONEY (Hivemapper) | 2 | two Hivemapper team wallets (treasury) | Entity label |
| IOTX | 2 | IOTX Investment Recipient (investor); machinefi.eth (team) | Entity label |
| LDO | 4 | Lido DAO Multisig (multisig); KR1 (investor); two Lido treasury wallets (treasury) | Entity label |
| META (MetaDAO) | 4 | MetaDAO (treasury); MetaDAO Custody Vaults (treasury); Investment Recipient (investor); Variant (investor) | Entity label |
| MKR | 2 | two team-controlled multisigs (deployer-and-signer-traced) | Signer tracing |
| MOR (Morpheus) | 5 | two Big Brain Holdings wallets (investor); three team multisigs (signers of the Safe that Morpheus's contract mints to) | Entity label + signer tracing |
| MPL_SYRUP (Maple) | 5 | SYRUP Foundation (treasury); SYRUP Token Vault (team multisig); SYRUP Investment Recipient (investor); Framework Ventures (investor); Castle Island Ventures (investor) | Entity label + signer tracing |
| POL | 1 | Polygon MATIC-to-POL Migration (treasury) | Entity label |
| RPL (Rocket Pool) | 1 | RPL Investment Recipient (investor) | Entity label |
| UNI | 3 | two Uniswap Team allocations (team); a16z crypto UNI Tokens (investor) | Entity label |
| WXM (WeatherXM) | 5 | five team multisigs (signers of the Safe that owns WeatherXM's treasury contract) | Signer tracing |
| ZRO (LayerZero) | 7 | LayerZero ZRO Multisig and ZRO Multisig (multisig, signer-traced); three LayerZero team addresses; LayerZero Strategic Partnerships (investor-partner allocation); LayerZero Foundation (foundation) | Entity label + signer tracing |

These per-survivor insider counts are the insider-retention regressor used in the powered model and in the six-classification robustness sweep. With these counts that model gives, on the data of the first publication, a DePIN p of 0.0083 and an insider-retention p of 0.38 (with the counts of May 30, 2026, 0.0050 and 0.33). The full per-holder spine (rank, share, Nansen label, entity type, classification reason, and traced source for all ten survivors of every protocol) is persisted in the replication package as the traced classification table (see Part 4).

### 1.3 Where the classification of record sits among the six schemes

The main text reports that the DePIN sector coefficient stays positive and significant under six independent insider-classification schemes, with two-sided p-values from 0.0013 to 0.0082 (all below 0.01). The six schemes and their reproduced retention-specification DePIN p-values are:

| Scheme (descriptive label) | DePIN p |
|---|---:|
| Keyword-floor lower bound (any treasury or multisig keyword counted insider) | 0.0013 |
| Reliability-gated reviewed (reviewed where the current label reliably matches; prior coding retained elsewhere) | 0.0037 |
| Evidence-traced classification of record (entity labels plus deployer-and-signer tracing) | 0.0050 |
| Adversarially reviewed (full adoption of the reviewed labels) | 0.0054 |
| Original cohort-baseline classification | 0.0072 |
| Gap-filled resolved (most permissive gap-filled variant) | 0.0082 |

**Two dates.** The table has the counts of May 30, 2026. With the counts by the signers of December 29, 2026 (Part 2) the classification of record gives 0.0083 and not 0.0050, still below 0.01, and the other five schemes do not change. `reproduce.py` prints the May vector, and `b2/paper/analysis_n52_2026-05-29/nansen_reclass_2026-05-29/b2_nansen_v4_headline_impact_2026-05-29.py` the other (row `of_record_by_the_signers`). The cohort baseline has 49 rows, because Hivemapper has no value there, and prints 0.0073 with the HHIs that `reproduce.py` computes from the lists. On the corrected data of the article's next version none of the six is significant: 0.051 to 0.118.

The classification of record sits inside this range at 0.0050. Because it corrects the over-count present in keyword-only coding (the team-confirmed-multisig rule de-counts Safes that show no tie to the project), the sector signal is, if anything, sharpest at the keyword floor and remains comfortably significant under the more conservative classification of record. The insider-retention regressor itself is not significant under five of the six schemes (p = 0.33 under the classification of record), and it is under the keyword floor (p = 0.037). The result is carried by the sector channel rather than the insider-retention channel (the channel-shift noted in the main text). The table has the counts of May 30, 2026; with those of Section 1.2 the classification of record gives 0.0083, just above the top of the range.

---

## Part 2: The Safes among the ten largest holders, traced

### 2.1 Which Safes, and how

Twenty-eight Safes without a public name are among the ten largest holders on the lists that the classification uses. Their label is empty, or "Multisig", "SafeProxy", "Gnosis Safe Proxy" or "Token Vault" with no protocol name attached. (MakerDAO's list of the first publication had three more. It was replaced in December 2026, and the new one has none.) A keyword-only rule would count every one that its label calls a multisig. The team-confirmed-multisig rule traces each one instead.

The trace of May 30, 2026 took seventeen Safes through their deployer, their first funder, and the public labels of their current and previous signers. It confirmed six for a protocol team and called eleven independent. It did not compare the signers with those of the projects' own Safes. That was done on December 29, 2026 for every Safe among the ten largest holders. The owners, the number of signatures needed, and the owner of each project contract were read from the chains at the last block at or before May 29, 2026, 03:00 UTC, the day of the entity labels: Ethereum 25,198,189, Arbitrum 467,760,607, Optimism 152,212,411, and Polygon 87,590,788. On the days of the holder lists (March 30 to April 1, 2026) the rule gives the same verdict for every one of them.

### 2.2 The team's

By their deployer, their first funder, or their label (six Safes of the trace of May 30, 2026):

| Survivor | Resolved controlling entity | Tracing evidence |
|---|---|---|
| COMP top-holder Safe | Compound Timelock / Compound governance | Signers include the Compound Timelock and a TimelockController; the Safe's own label is the Compound COMP Multisig |
| GMX Safe (first instance) | GMX (gmxresearch.eth) | First funder is gmxresearch.eth, the GMX team and research funding wallet |
| GMX Safe (second instance) | GMX (gmxresearch.eth) | Deployed by gmxresearch.eth, tying the Safe directly to the GMX team |
| MKR DeFi Manager Safe | MakerDAO DeFi Manager | Deployed and signed by an address labeled MakerDAO DeFi Manager |
| ZRO Safe (first instance) | LayerZero (ZRO) Multisig | The Safe itself carries the explicit LayerZero multisig entity label |
| ZRO Safe (second instance) | LayerZero (ZRO Multisig) | The input address carries the dispositive LayerZero ZRO Multisig entity label |

By their signers (fourteen Safes without a public name, and Maple's token vault):

| Survivor | Safe | Signatures needed | Signers in common with a Safe of the project | They are enough to move | Verdict of May 30, 2026 |
|---|---|---|---|---|---|
| WeatherXM, holder 3 | `0xf20168e8...` | 4 of 6 | 2, with `0xdf3e8d74...` (2 of 3), the owner of WeatherXM's treasury contract `0x93f1a412...` | the project's | independent |
| WeatherXM, holder 5 | `0xe4b785d9...` | 5 of 8 | 3, with `0xdf3e8d74...` (2 of 3), the owner of WeatherXM's treasury contract `0x93f1a412...` | the project's | independent |
| WeatherXM, holder 6 | `0xb99401db...` | 3 of 5 | 3, with `0xdf3e8d74...` (2 of 3), the owner of WeatherXM's treasury contract `0x93f1a412...` | this Safe and the project's | not recognized as a Safe |
| WeatherXM, holder 9 | `0xff1ad996...` | 5 of 7 | 3, with `0xdf3e8d74...` (2 of 3), the owner of WeatherXM's treasury contract `0x93f1a412...` | the project's | not traced, counted by default |
| WeatherXM, holder 10 | `0xe09471ab...` | 5 of 7 | 2, with `0xdf3e8d74...` (2 of 3), the owner of WeatherXM's treasury contract `0x93f1a412...` | the project's | not traced, counted by default |
| GEODNET, holder 1 | `0x3a6906e4...` | 2 of 3 | 3, with `0xca3e874b...` (2 of 3), GEODNET's treasury | this Safe and the project's | a token vault, not counted |
| GEODNET, holder 5 | `0xcecccb3e...` | 2 of 3 | 3, with `0xca3e874b...` (2 of 3), GEODNET's treasury | this Safe and the project's | independent |
| GEODNET, holder 6 | `0xcdfd8ec5...` | 3 of 4 | 2, with `0xca3e874b...` (2 of 3), GEODNET's treasury | the project's | independent |
| Morpheus AI, holder 3 | `0xbd5d3a6d...` | 2 of 3 | 3, with `0x18b68344...` (5 of 9), the Safe that Morpheus's contract mints to | this Safe | independent |
| Morpheus AI, holder 4 | `0xb1972e86...` | 5 of 9 | 5, with `0x18b68344...` (5 of 9), the Safe that Morpheus's contract mints to | this Safe and the project's | independent |
| Morpheus AI, holder 5 | `0xb19b3b7b...` | 2 of 3 | 3, with `0x18b68344...` (5 of 9), the Safe that Morpheus's contract mints to | this Safe | independent |
| Maple, holder 3 | `0x58be0049...` | 3 of 5 | 3, with `0xd6d4bcde...` (4 of 7), the owner of Maple's staking contract | this Safe | a token vault, not counted |
| DIMO, holder 1 | `0xccfa7c80...` | 2 of 3 | 2, with `0xc97bf974...` (3 of 5), the DIMO Foundation's Safe | this Safe | the team's |
| DIMO, holder 4 | `0x62b98e01...` | 2 of 4 | 2, with `0xc97bf974...` (3 of 5), the DIMO Foundation's Safe | this Safe | independent |
| DIMO, holder 8 | `0xced3c922...` | 3 of 5 | 4, with `0xc97bf974...` (3 of 5), the DIMO Foundation's Safe | this Safe and the project's | independent |

Nine of the eleven Safes that the trace of May 30, 2026 called independent are in this table. The account that deployed both of GEODNET's, labeled only "Token Millionaire", is itself a signer of GEODNET's treasury. On Morpheus AI's list the third and the fifth holder have the same three signers, and all three also sign for the fourth. WeatherXM's five draw on nine signers in all, among them the three who sign for the Safe that owns the treasury contract. In the corrected version of the paper the holdings of these fifteen Safes are left out of the two staking treatments of Section 4.6.2 as the projects' own.

### 2.3 No tie to the project

Twelve Safes without a public name show no tie to the project. None has a signer in common with a Safe that the exclusions log or a public label gives to the project, or that owns one of its contracts. For Polygon no such Safe is on record to compare with. The twelve do not count as insiders.

| Survivor | Safe | Signatures needed | What was found | Verdict of May 30, 2026 |
|---|---|---|---|---|
| Aave, holder 8 | `0x22740deb...` | 3 of 5 | no signer of Aave's four Safes on record | not recognized as a Safe |
| DIMO, holder 2 | `0x354698f0...` | 2 of 7 | deployed by an account with a marketplace name only; no signer of DIMO's two Safes | independent |
| DIMO, holder 3 | `0x3ace81a9...` | 2 of 2 | one signer in common with 76 other Safes on the list | not recognized as a Safe |
| DIMO, holder 5 | `0x0daf0607...` | 2 of 2 | one signer in common with 76 other Safes on the list | not recognized as a Safe |
| DIMO, holder 6 | `0x7b3d491d...` | 2 of 2 | one signer in common with 76 other Safes on the list | not recognized as a Safe |
| DIMO, holder 7 | `0xc20d25fb...` | 2 of 2 | one signer in common with 76 other Safes on the list | not recognized as a Safe |
| DIMO, holder 9 | `0x597a1df6...` | 2 of 2 | one signer in common with 76 other Safes on the list | not recognized as a Safe |
| DIMO, holder 10 | `0xe2c966cd...` | 2 of 2 | one signer in common with 76 other Safes on the list | not recognized as a Safe |
| ENS, holder 9 | `0x4e5cb586...` | 3 of 5 | no signer of ENS's two Safes on record | not traced, counted by default |
| Livepeer, holder 7 | `0x2d93af57...` | 2 of 3 | no signer of the Safe labeled Livepeer: LPT Multisig | not traced, counted by default |
| Livepeer, holder 9 | `0x2be5a5ce...` | 2 of 4 | no signer of the Safe labeled Livepeer: LPT Multisig | not traced, counted by default |
| Polygon, holder 10 | `0x3f43b560...` | 2 of 6 | no Safe of Polygon is on record to compare with | not recognized as a Safe |

Who controls these Safes is not known. The six two-of-two Safes on DIMO's list look like a lock-up with one co-signer (`0xc929abc7...`): 77 Safes on that list, with 19 percent of its balance, have this signer in common, all of them two of two, and one has a signer of DIMO's second Safe in the exclusions log beside it. No public label names the co-signer. MakerDAO's list of the first publication had one more Safe that the trace called independent (`0x959bfcae...`, 3 of 5). No Safe of MakerDAO is on record to compare it with either.

### 2.4 Net effect

The twelve Safes without a tie are the difference that the rule makes against a tally by keyword, which gives every multisig to a team. On the data of the first publication the keyword-floor scheme reads as a lower bound on the DePIN p-value (0.0013), and the classification of record is more conservative (0.0050 with the counts of May 30, 2026, and 0.0083 with those of Section 1.2). There the sector coefficient stays below 0.01 under every scheme. Safes that a public label gives to a team by name are counted in Part 1 directly.

---

## Part 3: Staking-attribution audit

The holder-concentration measure is computed over current token holders. For protocols with a large liquid-staking wrapper, insider tokens can sit inside the staking contract and become invisible to a holder snapshot, which holds the wrapper, not the underlying insiders. This part documents two attribution exercises and one orchestrator-level governance recomputation. The first two (token-level insider attribution) do not change the frame holding-HHI beyond display precision; the third (staking-pool pass-through, Section 3.4) is load-bearing for the sector-contrast magnitude and is the basis for the consistent-treatment headline in Section 4.6.2.

### 3.1 AAVE and ENA: insider tokens inside the staking wrapper

For AAVE, the staking wrapper (stkAAVE) holds 3,005,689 AAVE: 21.67 percent of the balance of the 1,000 listed holders, and 18.79 percent of the supply of 16 million. Attributing the insider portion of that staked balance back to its underlying insider holders reveals that 3.8 percent of AAVE supply (4.4 percent of the listed balance) is clearly insider AAVE held inside the wrapper, rising to 5.5 percent of supply (6.3 percent of the listed balance) with a Safe that has no known owner, and to 5.8 percent (6.7 percent) with a second such wallet. This insider AAVE is invisible to the holder snapshot, which sees only the wrapper contract. The address-level holding HHI is essentially unchanged when the attribution is performed (0.012790 baseline against 0.012744 attributed, a change below display precision and, if anything, marginally dilutive because attribution redistributes a single large wrapper balance across several smaller insider holders). The finding is the insider share and its visibility, not an HHI movement. This is consistent with the manuscript's argument that holding-HHI understates effective concentration.

For ENA, the equivalent attribution moves a much smaller share: 0.43 percent of ENA supply is insider ENA held inside the staking wrapper, and the address-level holding HHI again moves below display precision and dilutively (0.047164 baseline against 0.046662 attributed). The frame holding-HHI is left at the baseline for both tokens. Both are reported as consistency methodology notes supporting the Section 3.8 staking treatment and the Section 4.4 AAVE methodology paragraph.

### 3.2 LPT: orchestrator-level bloc-voting concentration

Livepeer governance operates a delegated bloc-voting model: delegators bond LPT to orchestrators, who then vote the aggregate bonded stake through the bonding manager. The governance-relevant concentration is therefore the distribution of bonded stake across orchestrators, not the raw token-holder distribution. Computed over the 100 active orchestrators (as of the Arbitrum block recorded in the replication artifact), the orchestrator-level bloc-voting HHI is 0.0535, against a raw post-exclusion token-holder HHI of 0.198868 for the same protocol. The orchestrator-level concentration is roughly 3.7 times lower than the holding concentration (a ratio of about 0.27). Including the inactive-but-bonded orchestrators moves the figure only from 0.0535 to 0.0524, so the result is not an artifact of the active-set cutoff.

This makes Livepeer the most pronounced DePIN governance disperser, at a 0.27 ratio, joining the delegation-disperses exceptions documented for ENS, GMX, Helium, and Jupiter. Helium is the other DePIN-sector disperser, so Livepeer is the most pronounced rather than the only DePIN dispersion exception. The frame holding-HHI for Livepeer is unchanged at 0.198868; the orchestrator-level figure is reported as an additional voting-versus-holding data point in Section 4.5, not as a substitute for the holding measure.

### 3.3 What the staking audit does not change

All three exercises leave the frame holding-HHIs used in the regressions unchanged within display precision. The DePIN-versus-DeFi sector contrast, the multivariate specifications, and the six-classification robustness sweep are all computed on the holder-concentration frame and are unaffected. The staking audit documents that the holder snapshot understates insider visibility for staked protocols (AAVE and ENA) and that delegated bloc-voting can disperse rather than concentrate governance (Livepeer), both of which strengthen, rather than revise, the main-text reading.

---

### 3.4 Per-pool staking decomposition (staking-aggregation contracts as distributed voter pools)

Staking-aggregation contracts pool the stake of many independent governance-eligible holders; treating each as a single holder (which retaining it would do) or excluding it outright both distort the holding-concentration measure. The voter-inclusive treatment in Section 4.6.2 distributes each material staking pool across its measured underlying stakers. The internal staker concentration (HHI among a pool's stakers, as shares of the pool) was measured per pool; the breakpoint at which the headline contrast loses significance is an internal HHI of approximately 0.10.

| Pool | sector | pool share of supply | internal staker-HHI | dominant staker | stakers |
|---|---|---|---|---|---|
| GMX staked tracker | DeFi | 64% | 0.008 | 4.5% | 68,127 |
| Rocket Pool RPL | DeFi | 49% | 0.023 | 9.1% | 1,655 |
| Curve veCRV | DeFi | 40% | 0.278 | 49.5% (Convex) | 8,617 |
| Synthetix V3 SNX | DeFi | 38% | 0.142 | 28.2% | 3,268 |
| stkAAVE | DeFi | 22% | 0.029 | 10.7% (20.5% team excluded) | distributed |
| ether.fi ETHFI | DeFi | 11% | 0.041 | 10.8% | 7,108 |
| IoTeX staking | DePIN | 20% | 0.018 | 5.0% | 1,095 |
| ANyONe staking | DePIN | 13% | 0.025 | 8.6% | 451 |
| Livepeer bonding | DePIN | 1.8% | 0.047 | 17.1% | 3,067 |

The big DeFi staking pools are highly distributed (GMX 68,127 stakers; Rocket Pool 1,655 node operators), with vote-escrowed CRV (49.5 percent Convex-controlled) and Synthetix V3 (top 28 percent) the concentrated exceptions. Distributing the pools to their stakers (excluding only the team/foundation slice, e.g. stkAAVE 20.5 percent) yields the voter-inclusive sector contrast reported in Section 4.6.2 (Cohen's d = 0.65, Mann-Whitney p = 0.028, mean-based permutation borderline at approximately 0.08). The earlier inconsistent-treatment exclusion dropped the DeFi-side pools outright while retaining one DePIN-side pool (Livepeer), the asymmetry that inflated the legacy large effect (Cohen's d = 1.05, reported as superseded, not the headline).

## Part 4: Reproduction and replication-package pointers

All numbers in this file reproduce from the persisted inputs in the replication repository linked in Section 5.9 (github.com/Research-Publications-and-Data/Tokenomics-As-Institutional_Design). Reproduction is deterministic, with no scratch-directory dependency and no live-API calls at reproduction time.

**One-command headline reproduction.** The reproduction script at the repository root regenerates the headline regression results from the raw top-1000 holder lists and the persisted covariate frame:

```
python reproduce.py
```

It reconciles, and this file has reproduced, the following load-bearing numbers:

- maturity-specification DePIN coefficient, log-HHI, p = 0.0107 (exact); same-signed and significant on the untransformed-HHI measure (coefficient +0.036, p = 0.019), so the sector result holds under both the log and the raw concentration measures;
- retention-specification DePIN coefficient under the evidence-traced classification of record, p = 0.0050 (exact);
- full-frame Mann-Whitney DePIN against DeFi reproduces directionally (the manuscript publishes no full-frame point p or d; significance on that frame is sensitive to the staking-aggregation treatment); the balanced-30 recompute at p = 0.0114, d = 1.048 is the superseded S10 Spec A specification (inconsistent staking-aggregation treatment), NOT the of-record headline. Relabel note (2026-07-10): the current headline is the voter-inclusive pass-through frame (MW p = 0.028, Cohen's d = 0.65), with the uniform staking-aggregation exclusion as robustness (p = 0.018, d = 0.75) per Section 4.6.2;
- insider-retention de-tautology on the established-protocol cohort, Spearman rho = 0.544 (the regressor remains not significant at the full sample, the channel-shift).

**Six-classification re-estimation harness.** The harness that re-estimates the retention specification under all six insider-classification schemes, producing the per-scheme DePIN p-values tabulated in Part 1.3, is persisted in the insider-reclassification subdirectory of the replication package, together with the six insider-retention vectors it reads.

**Persisted artifacts cited by this file.** The traced per-survivor classification spine (all ten survivors of every protocol, with rank, share, label, entity type, classification reason, and traced source), the insider-retention vector of record, the deployer-and-signer verdicts of May 30, 2026, the signers of every Safe among the ten largest holders with the program that read them (`safe_signers.json`, `safe_signers.py`), the insider counts of Section 1.2 as a vector, the AAVE and ENA staking-attribution recomputation, and the Livepeer orchestrator-level bonded-stake table and HHI computation are all persisted in the insider-reclassification and staking-audit subdirectories of the replication package. The address-by-address exclusion methodology that produces the survivors is documented in Supplementary File S6; the empirical pipeline specification is in Supplementary File S5; the per-scheme classification robustness across the broader specification grid is in Supplementary Files S10 and S12.
