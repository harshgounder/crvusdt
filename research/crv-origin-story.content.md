# Curve DAO Genesis: Builders, Backers, Wallets, and Risk Signals

## Executive Summary

- **StableSwap Was The Founding Edge**: Michael Egorov's **November 10, 2019 [M]** paper designed an AMM that interpolates between constant-sum and constant-product behavior, targeting stable-asset trades with much lower slippage [7][18] -> treat Curve's durable edge as specialized market structure, not branding.
- **The Token Launch Was Permissionless And Chaotic**: an anonymous developer deployed the public CRV/DAO code before the team; after checking for backdoors, the team adopted it on **August 13, 2020 [M]**, after about **80,000 CRV [M]** had already been mined [28][2] -> governance launches can create event risk even without insider intent.
- **CRV Had A Premine, But Zero Initial Float**: **1,303,030,303 CRV [M]** was preminted into vesting contracts while initial circulating supply was **0 CRV [M]**; the allocation included team, investors, employees, early users, and reserve buckets [2] -> reject the common shorthand "no premine" and model vesting and emissions separately.
- **Michael Egorov Is The Main Identifiable Key Person**: the public record identifies Egorov as Curve's founder, a physics PhD, former experimental physicist, and NuCypher co-founder/CTO; no comparably supported Curve co-founder emerged [29][25][15] -> founder-specific leverage and transfer activity deserve a higher risk weight than rumors about an undocumented executive roster.
- **Curve Is DAO-Governed But Development Is Not Leaderless**: CRV holders lock for veCRV, while Swiss Stake AG says it was the initial developer and supports more than **25 contributors [M]** [1][3] -> monitor both formal votes and Swiss Stake funding proposals.
- **Named Early VCs Are Not Reliably Disclosed**: the official allocation proves an investor bucket of **108,129,756 CRV [M]**, or **3.57% [M]**, but the researched records do not identify its beneficiaries; ParaFi and Framework claims remain unverified [2][78][66][62] -> do not invent VC wallet labels.
- **Founder Leverage Is The Clearest Historical Tail Risk**: CRV's roughly **25% [E]** one-day drop in June 2024 triggered liquidation stress, and Arkham reported about **$140M [E]** of CRV-backed positions liquidated [6] -> exchange inflows or renewed collateralization from the founder wallet matter more than its small spot balance alone.
- **Scheduled Supply Is More Predictable Than Team Unlocks Now**: final legacy vesting ended in **August 2024 [M]**, while annual emissions continue to fall by about **15.9% [M]** [12][27] -> watch the Minter and gauge system for routine inflation, and distinguish it from discretionary treasury sales.
- **The Best Small-Trader Watchlist Is Hierarchical**: prioritize the founder EOA, Community Funds, Minter, veCRV lock flows, governance agents, and exchange destinations; the CRV token contract and GaugeController are operational contracts, not automatic sell wallets [1][48][50][59][46] -> alert on behavior, not merely large balances.

## Scope, Evidence Standard, And Number Labels

This report separates documented facts from estimates and unresolved claims. **[M]** means measured on-chain or explicitly recorded by a cited source; **[E]** means an estimate, approximation, simulation, or attributed secondary-source claim; **[P]** means a placeholder or claim that the research could not verify. Citation IDs and hexadecimal addresses are identifiers, not quantities, so they do not receive quantity labels. On-chain balances are point-in-time observations dated **August 11, 2026 [M]** and will change.

| Item | Evidence rule | Practical meaning | Citation |
|---|---|---|---|
| S-A | **[M] measured** | Contract state, official allocation, dated filing, or directly reported event. | [2] |
| S-B | **[E] estimated** | Approximate loss, market-price conversion, simulation, or attributed analytics result. | [7][4] |
| S-C | **[P] placeholder** | Public claim not tied to a sufficiently reliable primary or attributable source. | [78] |
| S-D | Dynamic wallet data | A balance is a snapshot, not proof of ownership beyond the source's label and not total wealth. | [46] |

## Genesis: StableSwap Solved Stablecoin Slippage Before CRV Existed

Egorov began with a market-design problem: ordinary constant-product AMMs use capital inefficiently when two assets should trade near parity. StableSwap concentrates liquidity around the peg by combining constant-sum and constant-product behavior, then moves toward constant-product behavior when a pool becomes imbalanced [18]. The result is not risk-free liquidity. It is a mechanism that offers low slippage near equilibrium while preserving a defensive curve during stress.

| Item | Atomic origin fact | Why it matters | Citation |
|---|---|---|---|
| G-A | Michael Egorov authored the StableSwap paper. | Establishes the identifiable protocol inventor. | [7] |
| G-B | The paper is dated **November 10, 2019 [M]**. | Places the design before Curve's 2020 launch. | [7] |
| G-C | It described the mechanism as "Uniswap with leverage." | Captures the intended capital concentration. | [7] |
| G-D | The design targeted stablecoins and other similarly priced assets. | Explains Curve's original niche. | [7][18] |
| G-E | The AMM operates without order books or human market makers. | Liquidity rules are encoded in contracts. | [7] |
| G-F | StableSwap blends constant-sum and constant-product formulas. | This is the core technical innovation. | [18] |
| G-G | Under imbalance it shifts toward constant-product behavior. | The curve adds protection away from the peg. | [18] |
| G-H | The amplification coefficient, A, controls curve shape. | A governs concentration and imbalance sensitivity. | [7] |
| G-I | The paper used **A = 100 [M]** as a practical example. | The design was numerically specified, not only conceptual. | [7] |
| G-J | Tests used DAI, USDC, and USDT price feeds from May through October **2019 [M]**. | The design was calibrated on then-current stablecoins. | [7] |
| G-K | The paper claimed slippage could be about **100x [E]** lower than a reference AMM. | This was a modeled claim, not a universal guarantee. | [7] |
| G-L | A simulation reported up to **300% APR [E]**. | Historical simulation must not be treated as expected yield. | [7] |
| G-M | The first implementation was written in Vyper. | The language choice later became security-relevant. | [7] |
| G-N | Curve launched as an Ethereum exchange liquidity pool in **January 2020 [M]**. | Establishes the protocol's first release window and venue. | [71] |
| G-O | Its initial proposition was efficient stablecoin trading, low risk, and supplemental LP fee income. | This was the original product pitch. | [17] |
| G-P | Curve's pools are smart contracts holding two or more tokens. | Defines the operational venue. | [18] |
| G-Q | CRV's official launch date was **August 13, 2020 [M]**. | The token arrived months after the AMM. | [2] |
| G-R | The widely repeated "four-pool launch" detail remains **[P]**: the reviewed primary material did not establish exactly four original gauges. | Avoids turning lore into fact. | [2][74] |

### Case study: the anonymous CRV deployment

CRV did not follow a conventional exchange listing. The code was already public on GitHub when an anonymous developer assembled and deployed it. A Curve employee initially warned that the contract might be a scam; the team then reviewed the bytecode and checked for backdoors, with Aragon helping assess the deployment [28]. The team ultimately accepted the contracts as the official launch.

That sequence produced a real fairness tension. The team had indicated that users would receive **24 hours [M]** between deployment and first issuance, yet about **80,000 CRV [M]** was mined before the deployment received the team's approval [28]. The case reveals both permissionless composability and weak launch control: public code made an unauthorized but valid genesis possible.

## Michael Egorov: Physicist, Cryptography Founder, And Visible Risk Node

The evidence supports one clear founder, Michael Egorov. His path connects experimental physics, software engineering, privacy infrastructure, and AMM design. It does not support a clean list of multiple Curve co-founders.

| Item | Founder fact | Current interpretation | Citation |
|---|---|---|---|
| F-A | Egorov holds a PhD in physics. | His technical background predates crypto. | [29] |
| F-B | He worked in experimental physics on laser cooling and Bose-Einstein condensates. | Curve's inventor came from quantitative laboratory work. | [25] |
| F-C | He completed PhD and postdoctoral work before moving toward entrepreneurship in **2013 [M]**. | Marks his career transition. | [25] |
| F-D | He worked as a Python/Django developer on WorkLifeGroup tools. | Shows pre-blockchain software experience. | [29] |
| F-E | He briefly worked at LinkedIn. | Adds large-technology-company experience. | [25] |
| F-F | He co-founded NuCypher. | Curve was not his first crypto venture. | [25] |
| F-G | He served as NuCypher's CTO. | His prior role combined founding and engineering leadership. | [15] |
| F-H | NuCypher later became part of Threshold. | His earlier cryptography project continued through consolidation. | [25] |
| F-I | He founded Curve Finance. | He is the principal attributable creator. | [15] |
| F-J | He also founded Yield Basis. | His current building activity extends beyond Curve. | [15] |
| F-K | His public handle is "michwill." | Useful for governance and wallet attribution. | [26][79] |
| F-L | A widely attributed Ethereum EOA is `0x7a16ff8270133f063aab6c9977183d9e72835428`. | This is the primary founder watch address. | [35][46] |
| F-M | That EOA held **0.014381833226607091 ETH [M]** at the research snapshot. | The native balance is small and not total wealth. | [46] |
| F-N | It held **0.71718753 CRV [M]** at the snapshot. | Spot CRV balance alone understates historical exposure. | [46] |
| F-O | It had **18,187 transactions [M]**, with activity within roughly **5 hours [M]** of the snapshot. | It remains operationally active. | [46] |
| F-P | No additional Curve co-founder was verified **[P]**. Julien Bouteloup calls himself the first core-team member, not an evidenced co-inventor of StableSwap. | Separate contribution from founding attribution. | [76] |

### Case study: collateral concentration became market structure

In June **2024 [M]**, CRV fell roughly **25% [E]** in a day and put Egorov's positions at liquidation risk [6]. Arkham reported approximately **$140M [E]** in liquidated CRV-backed positions across protocols, while additional UwU Lend liquidations exceeded **$5M [E]** [6]. The founder's financing choices thus linked personal leverage, protocol-token liquidity, and broad market sell pressure.

For a trader, this history matters more than personality. A founder wallet can show little CRV today while still being relevant through collateral transfers, OTC counterparties, or new borrowing. The correct signal is a transaction pattern - CRV accumulation followed by lending-protocol deposits, debt growth, and transfers to exchange-tagged wallets - rather than a static wallet balance.

## Team And Contributors: DAO Governance With A Swiss Development Center

Curve has a deliberately low-profile human structure. Public evidence supports Egorov, Swiss Stake AG, distributed contributors, and prominent ecosystem actors. It does not support a conventional, current CEO/CTO/employee directory.

| Item | Person or organization | Documented role and status | Citation |
|---|---|---|---|
| T-A | Michael Egorov | Founder of Curve; active through governance and Yield Basis. | [15][3] |
| T-B | Swiss Stake AG | Says it was the initial developer of Curve's software repositories. | [3] |
| T-C | Swiss Stake AG | Funded mainly through the August **2020 [M]** CRV allocation. | [3] |
| T-D | Swiss Stake AG | Supports more than **25 contributors [M]**, directly and indirectly. | [3] |
| T-E | Swiss Stake AG | Covers backend, frontend, business development, education, and communications. | [22] |
| T-F | Curve GitHub organization | Publicly lists Switzerland and uses Vyper, Python, JavaScript, TypeScript, and Vue. | [20] |
| T-G | Julien Bouteloup | Describes himself as Curve's first core-team member and former business-development and partnerships lead for **4 years [M]**. | [76] |
| T-H | Julien Bouteloup | Also founded Stake Capital and is associated with Stake DAO, BlackPool, and Rekt. | [67] |
| T-I | Convex Finance team | Anonymous team launched Convex in May **2021 [M]** to improve access to Curve rewards. | [73] |
| T-J | Convex Finance | Became a major veCRV aggregation layer during the Curve Wars. | [13][68] |
| T-K | Yearn | Participated in the governance-accumulation competition alongside Convex. | [63] |
| T-L | Current CTO | No publicly verified incumbent was found **[P]**. NuCypher CTO was Egorov's prior job, not proof of a Curve CTO title. | [15][78] |
| T-M | Current employees | No complete public employee roster was found **[P]**; contributor counts should not be read as payroll headcount. | [3][78] |
| T-N | Current leadership model | DAO agents control parameters and ownership, while Swiss Stake coordinates development work. | [1][3] |

### Case study: the Curve Wars externalized distribution

CRV holders can lock tokens for veCRV from **1 week [M]** to **4 years [M]**; a **4-year [M]** lock gives **1 veCRV [M]** per CRV, and voting power then decays linearly [5]. Gauge votes steer emissions, creating a market for governance influence rather than a simple shareholder vote.

Convex's anonymous team launched in May **2021 [M]** because LPs could not all maximize rewards through individual veCRV positions [73]. Protocols accumulated CRV, delegated through Convex, or paid incentives for gauge votes. The "team" that determines CRV demand therefore includes external aggregators and DAOs, not just Curve contributors. This also creates concentration risk: an incentive layer can become a powerful governance intermediary without being a Curve employee.

## Early Capital, Token Allocation, And Backer Claims

Curve's capital history is easier to reconstruct from token allocation than from corporate round databases. The official schedule proves that investors and insiders received vested CRV, but it does not name every beneficiary.

| Item | Capital fact | Classification | Citation |
|---|---|---|---|
| C-A | Maximum CRV supply is approximately **3.03B [M]**. | Fixed token ceiling. | [12] |
| C-B | Initial premint was **1,303,030,303 CRV [M]**. | Premine into vesting contracts. | [2] |
| C-C | Initial circulating supply was **0 CRV [M]**. | Premine did not equal immediate float. | [2] |
| C-D | Community emissions received **1,727,272,729 CRV [M]**, or **57% [M]**. | Farm-distributed majority. | [2] |
| C-E | Pre-CRV liquidity providers received **151,515,152 CRV [M]**, or **5% [M]**. | Retroactive early-user allocation. | [2] |
| C-F | Core team received **800,961,153 CRV [M]**, or **26.43% [M]**. | Largest insider bucket. | [2] |
| C-G | Investors received **108,129,756 CRV [M]**, or **3.57% [M]**. | Directly contradicts "no VC allocation." | [2] |
| C-H | Employees received **90,909,091 CRV [M]**, or **3% [M]**. | Separate from the core-team bucket. | [2] |
| C-I | Community reserve received **151,515,152 CRV [M]**, or **5% [M]**. | DAO ecosystem funding pool. | [2] |
| C-J | Early users vested for **1 year [M]**; team for **4 years [M]**; investors and employees for **2 years [M]**. | Unlock schedules differed by stakeholder. | [2] |
| C-K | Legacy vesting finished in August **2024 [M]**. | Old insider unlock overhang is now historical. | [12] |
| C-L | First-year emissions were **274,815,283 CRV [M]**. | Establishes initial farm inflation. | [2] |
| C-M | Annual emissions decline by about **15.9% [M]**. | Ongoing dilution is programmatic. | [27] |
| C-N | Binance Labs committed **$5M [M]** to CRV tokens in August **2023 [M]**. | Token investment, not proof of a genesis equity round. | [80] |
| C-O | PitchBook reports a later **$5M [E]** financing and names Electric Capital, Platinum Capital, YZi Labs, and Cluster Capital among **11 investors [E]**. | Aggregator evidence, not an early-round cap table. | [30] |
| C-P | ParaFi and Framework as early Curve investors remain **[P]**; searched portfolio pages and Tracxn did not establish a Curve-specific round or beneficiary wallet. | Do not label wallets from repetition alone. | [78][66][62] |

Swiss Stake's proposed **2026 [M]** development budget provides the clearest modern capital map. It requested **17,450,000 CRV [M]**, valued in the proposal at about **CHF5.3M [E]**, vesting over **1 year [M]** to a multisig and paired with quarterly reporting [3]. This is DAO-funded operating capital, not a venture round.

## Public Wallets And Contracts: What Each Address Actually Signals

The table distinguishes externally owned accounts, custody contracts, and control contracts. A large contract balance may represent thousands of users and should never be treated automatically as a whale poised to sell.

| Item | Full public address | Role or snapshot | Trading interpretation | Citation |
|---|---|---|---|---|
| W-A | `0x7a16ff8270133f063aab6c9977183d9e72835428` | Michael Egorov-attributed EOA. | Highest-priority human-risk watch. | [35][46] |
| W-B | `0x7a16ff8270133f063aab6c9977183d9e72835428` | **0.71718753 CRV [M]** at snapshot. | Small spot balance does not erase leverage history. | [46] |
| W-C | `0x7a16ff8270133f063aab6c9977183d9e72835428` | More than **249 token types [M]**, about **$1,281.88 [E]** displayed. | Dust and spam tokens make headline portfolio values noisy. | [46] |
| W-D | `0xD533a949740bb3306d119CC777fa900bA034cd52` | CRV ERC-20 token contract. | Operational token address, not founder treasury. | [55] |
| W-E | `0xD533a949740bb3306d119CC777fa900bA034cd52` | Self-held **65,393.27276675 CRV [M]** at snapshot. | Do not classify self-balance as an insider sale by itself. | [55] |
| W-F | `0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2` | VotingEscrow, or veCRV lock contract. | Aggregate conviction and unlock trajectory. | [5][42] |
| W-G | `0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2` | **860,318,499.929602 CRV [M]**, about **$297,508,423.19 [E]** displayed. | Custodied user locks, not one sell wallet. | [42] |
| W-H | `0x2F50D538606Fa9EDD2B11E2446BEb18C9D5846bB` | GaugeController. | Watch votes and weights, not token outflows. | [1][48] |
| W-I | `0x2F50D538606Fa9EDD2B11E2446BEb18C9D5846bB` | **36,168 transactions [M]**; a vote occurred within about **1 hour [M]**. | Confirms active gauge governance. | [48] |
| W-J | `0xd061D61a4d941c39E5453435B6345Dc261C2fcE0` | CRV Minter. | Baseline scheduled emission source. | [1][50] |
| W-K | `0xd061D61a4d941c39E5453435B6345Dc261C2fcE0` | **2,187.98006373 CRV [M]** at snapshot; recent mint within about **31 minutes [M]**. | Routine minting is not automatically bearish. | [50] |
| W-L | `0xe3997288987E6297Ad550A69B31439504F513267` | Curve Community Funds. | Primary discretionary treasury watch. | [59] |
| W-M | `0xe3997288987E6297Ad550A69B31439504F513267` | **7,095,144.1881043 CRV [M]**, about **$2,636,153.91 [E]** displayed. | Transfers toward exchanges or market makers merit alerts. | [59] |
| W-N | `0x40907540d8a6C65c637785e8f8B742ae6b0b9968` | DAO Ownership Agent. | Contract-upgrade and ownership-risk watch. | [5][44] |
| W-O | `0x40907540d8a6C65c637785e8f8B742ae6b0b9968` | **0 ETH [M]**, no displayed CRV, and **3 transactions [M]**. | Control authority matters more than balance. | [44] |
| W-P | `0xA464e6DCda8AC41e03616F95f4BC98a13b8922Dc` | Fee Distributor. | Revenue-distribution contract, not a team wallet. | [26] |
| W-Q | `0xbFcF63294aD7105dEa65aA58F8AE5BE2D9d0952A` | Ethereum 3pool gauge. | LP custody and gauge activity, not treasury inventory. | [45] |
| W-R | Undisclosed **[P]** | Individual team, employee, and original-investor beneficiary wallets were not reliably mapped. | No ParaFi/Framework sell alert can be honestly configured from current evidence. | [2][78] |

Location evidence is organizational, not personal surveillance. Curve's GitHub organization lists Switzerland [20], PitchBook places the company in Zug [30], and Swiss Stake AG appears in Curve governance as the development entity [3]. These records do not prove where individual contributors live or trade.

## Timeline: From 2019 Invariant To 2026 Development Grants

| Item | Date | Event and consequence | Citation |
|---|---|---|---|
| L-A | November 10, **2019 [M]** | Egorov dates the StableSwap paper. | [7] |
| L-B | May-October **2019 [M]** | DAI/USDC/USDT feeds provide the paper's test data. | [7] |
| L-C | January **2020 [M]** | Curve launches its Ethereum stablecoin AMM. | [71] |
| L-D | Early **2020 [M]** | CRV remains absent; LP economics initially center on fees and external incentives. | [17][2] |
| L-E | August 13, **2020 [M]** | Anonymous developer deploys public DAO/token code ahead of the team. | [28] |
| L-F | August 13, **2020 [M]** | Team review leads Curve to adopt that deployment officially. | [28][2] |
| L-G | Launch day **2020 [M]** | About **80,000 CRV [M]** is mined before the green light. | [28] |
| L-H | August **2020 [M]** | Premint enters vesting with **0 CRV [M]** initial circulation. | [2] |
| L-I | Late **2020 [E]** | Governance competition that becomes known as the Curve Wars begins. | [68] |
| L-J | **2021 [M]** | Egorov introduces CryptoSwap for volatile assets. | [25] |
| L-K | May **2021 [M]** | Convex launches as an anonymous Curve-reward aggregation layer. | [73] |
| L-L | **2021-2022 [E]** | Protocols accumulate CRV and use bribes or aggregators to steer gauges. | [26][68] |
| L-M | April **2022 [M]** | The Curve Wars narrative centers on Convex and Yearn competition. | [63] |
| L-N | July **2022 [M]** | Egorov publicly reveals Curve is exploring a stablecoin. | [26] |
| L-O | November **2022 [M]** | The crvUSD white paper is released. | [26] |
| L-P | May 3, **2023 [M]** | crvUSD contracts go live; Egorov opens the first **$1M [M]** loan. | [26] |
| L-Q | May 17, **2023 [M]** | crvUSD's public user interface opens. | [26] |
| L-R | July 30, **2023 [M]** | Vulnerable Vyper versions enable reentrancy attacks across several pools. | [4] |
| L-S | July **2023 [M]** | Losses are reported at approximately **$70M [E]**. | [4] |
| L-T | August 10, **2023 [M]** | Binance Labs commits **$5M [M]** to CRV tokens. | [80] |
| L-U | June 13, **2024 [M]** | CRV decline triggers founder-liquidation stress and systemic concern. | [6] |
| L-V | August **2024 [M]** | Final legacy vesting completes and emissions continue their scheduled annual reduction. | [12][27] |
| L-W | **2024 [M]** | Curve reports LlamaLend, scrvUSD, Curve-Lite, UX work, and institutional integrations. | [8] |
| L-X | June-August **2025 [M]** | Swiss Stake reports work across core engineering, frontend, business development, and communications. | [22] |
| L-Y | January **2026 [M]** | A new **12-month [M]** Swiss Stake grant period begins. | [3] |
| L-Z | **2026 [M]** | Proposal seeks **17,450,000 CRV [M]** for development with quarterly reporting. | [3] |
| L-AA | Through **2026 [M]** | No verified replacement of CRV or wholesale token redesign was found **[P]**; the documented path is declining emissions plus product and governance evolution. | [27][3] |

### Case study: the Vyper exploit separated protocol design from implementation risk

On July 30, **2023 [M]**, several Curve pools were exploited because specific Vyper compiler versions produced faulty reentrancy protection. Reported losses were approximately **$70M [E]** [4]. StableSwap's invariant was not the direct failure; implementation and compiler behavior were. This distinction matters because traders often price "protocol risk" as one undifferentiated category.

The attack also created second-order CRV risk. Pool losses reduced confidence and liquidity, while Egorov's large CRV-backed loans raised liquidation concerns. The episode shows why a CRV trader must watch security disclosures, pool TVL, founder leverage, and token liquidity together rather than relying solely on chart mean reversion.

## Trader Verdict: A Sell-Pressure Watchlist For Small CRVUSDT Positions

A **$5-$40 [M]** position is small enough that execution mechanics dominate elaborate governance forecasts. Use the origin story to define event filters and risk controls, not to predict every short-term move.

| Item | Watch signal | Severity and action | Evidence | Citation |
|---|---|---|---|---|
| V-A | Founder EOA sends CRV to a tagged centralized exchange. | **Critical**: pause long mean-reversion entries until destination and size are understood. | Founder is identifiable and historically leveraged. | [35][6] |
| V-B | Founder deposits CRV into lending protocols and borrows stablecoins. | **Critical**: track health factor and liquidation levels. | June **2024 [M]** showed leverage can become forced supply. | [6] |
| V-C | Community Funds sends CRV to an exchange or market maker. | **High**: distinguish grant execution from discretionary sale. | Treasury held **7.095M CRV [M]** at snapshot. | [59] |
| V-D | Minter creates CRV for gauges. | **Low by default**: compare with the published emission schedule. | Only Minter can mint within inflation limits. | [1][27] |
| V-E | Minter output materially diverges from the schedule. | **High**: verify contract and governance changes before trading. | Expected emissions are deterministic and declining. | [27] |
| V-F | VotingEscrow receives CRV. | **Constructive**: supply is becoming nontransferable for the lock period. | Locks are irreversible and veCRV is nontransferable. | [5] |
| V-G | Large veCRV locks approach expiry. | **Medium-high**: model possible re-lock versus liquid supply. | Voting power decays linearly toward unlock. | [5] |
| V-H | Gauge vote or bribe changes sharply. | **Medium**: anticipate liquidity migration among pools. | Gauge weights direct CRV emissions. | [1][26] |
| V-I | Ownership Agent executes an unexpected change. | **High**: control action matters even with no token balance. | Agent owns DAO-controlled contracts. | [5][44] |
| V-J | Old team or investor vesting-contract movement. | **Lower structural risk** after August **2024 [M]**, but verify labels. | Legacy vesting has ended. | [12] |
| V-K | Wallet labeled ParaFi, Framework, or another alleged seed backer. | **Do not act without verification [P]**. | Beneficiary mappings and early-round identities are not established. | [2][78][66][62] |
| V-L | CRV token contract or GaugeController shows a large balance. | **Do not infer selling** from balance alone. | These are protocol contracts, not ordinary holder wallets. | [55][48] |

Practical setup: alert on transfers from the founder EOA and Community Funds, then enrich destinations with exchange and lending-protocol labels. Separately track daily Minter output, total CRV in VotingEscrow, major lock expiries, and governance-agent calls. Require two confirming signals - for example, founder outflow plus exchange inflow, or collateral deterioration plus spot-volume expansion - before overriding a mean-reversion entry. That reduces false alarms from routine contract activity.

## Synthesis: Decentralized Launch, Concentrated Influence, Predictable Inflation

| Dimension | Curve core | Founder and developer entity | External power centers | Trader implication |
|---|---|---|---|---|
| Mechanism | StableSwap concentrates liquidity near parity. | Egorov designed the invariant; Swiss Stake maintains software. | Convex and other lockers aggregate veCRV influence. | Separate product value from governance concentration. |
| Scope | DAO votes govern gauges and agents. | Development still requires coordinated contributors and grants. | Bribe markets and aggregators influence distribution. | "DAO" does not mean no key-person or intermediary risk. |
| Capital | Farm emissions dominate the allocation. | Team, employee, investor, and reserve premints were real. | Later token purchases and grants add capital without proving a seed round. | Model each supply source separately. |
| Time horizon | Emissions decline over a very long schedule. | Legacy vesting ended in August **2024 [M]**. | Lock expiries and collateral events can create short shocks. | Long-run dilution is predictable; near-term liquidity is not. |
| Evidence base | Contracts and official docs are strong. | Founder address and Swiss entity are public, but full staff and beneficiary lists are not. | Many VC and whale labels are social repetition. | Prefer contract labels and transaction paths over lore. |
| Main trade-off | Low-slippage specialization versus stablecoin and smart-contract risk. | Fast technical execution versus founder/developer concentration. | Vote aggregation improves access but concentrates governance. | Size trades for event gaps, not only normal volatility. |

The non-obvious conclusion is that Curve combines decentralization at deployment with concentration at several other layers. Nobody needed team permission to deploy CRV, yet Egorov remains a key market-risk node; anyone can lock CRV, yet Convex-like aggregators can concentrate voting influence; emissions are transparent, yet grants and treasury transfers are discretionary. These are not contradictions to dismiss. They are the architecture.

For a small trader, the best edge is therefore classificatory. Scheduled minting, locked CRV, a contract self-balance, a DAO grant, an exchange deposit, and a liquidation transfer are all on-chain movements, but they imply radically different sell pressure. The origin story tells you which is which.

## References

1. *http://github.com/curvefi/curve-dao-contracts/blob/master/doc/README.md*. http://github.com/curvefi/curve-dao-contracts/blob/master/doc/README.md
2. *http://resources.curve.finance/crv-token/supply-distribution*. http://resources.curve.finance/crv-token/supply-distribution
3. *http://gov.curve.finance/t/funding-proposal-for-swiss-stake-ag-grant-proposal-2026/10953*. http://gov.curve.finance/t/funding-proposal-for-swiss-stake-ag-grant-proposal-2026/10953
4. *http://chainalysis.com/blog/curve-finance-liquidity-pool-hack*. http://chainalysis.com/blog/curve-finance-liquidity-pool-hack
5. *http://docs.curve.finance/developer/curve-dao/voting-escrow*. http://docs.curve.finance/developer/curve-dao/voting-escrow
6. *http://theblock.co/news/defi/2024-06-13-curve-founder-loan-positions-liquidation-risk-299864*. http://theblock.co/news/defi/2024-06-13-curve-founder-loan-positions-liquidation-risk-299864
7. *http://berkeley-defi.github.io/assets/material/StableSwap.pdf*. http://berkeley-defi.github.io/assets/material/StableSwap.pdf
8. *http://news.curve.finance/2024-report*. http://news.curve.finance/2024-report
9. *Investing in Convex | Andreessen Horowitz*. https://a16z.com/announcement/investing-in-convex
10. *Explained The Vyper Bug Hack July 2023*. https://www.halborn.com/blog/post/explained-the-vyper-bug-hack-july-2023
11. *Medium*. https://pothu.medium.com/curve-wars-9ef25a33b8d4
12. *CRV | Curve Knowledge Hub*. http://docs.curve.finance/user/curve-tokens/crv
13. *Convex*. https://convexfinance.com/
14. *Curve Tokenomics: The veCRV Model That Defined DeFi Value Accrual | Tokenomics.com*. https://tokenomics.com/articles/curve-tokenomics-the-vecrv-model-that-defined-defi-value-accrual
15. *Michael Egorov - Founder at Curve Finance | CryptoSlate*. http://cryptoslate.com/people/michael-egorov
16. *GaugeController | Curve Knowledge Hub*. https://docs.curve.finance/developer/gauges/gauge-controller
17. *Curve.finance*. http://classic.curve.fi/
18. *Curve StableSwap Exchange: Overview | Curve Knowledge Hub*. https://docs.curve.finance/developer/amm/legacy/stableswap-overview
19. *Michael Egorov - Co-founder of Curve and Nucypher  | CoinMarketCap*. https://coinmarketcap.com/academy/people/michael-egorov
20. *Curve · GitHub*. https://github.com/curvefi
21. *Curve Founder Seeks $6.6M CRV Grant for 2026 Protocol Development*. https://cryptonews.net/news/altcoins/32139054
22. *Quarterly Progress Report: June 2025 - August 2025*. http://gov.curve.finance/t/quarterly-progress-report-june-2025-august-2025/10931
23. *System prepended metadata*. https://hackmd.io/zzEeuxynThu-JcWgW1hz7Q
24. *Curve Founder's Sold CRV via OTC Comes with a 6-Month Lock-up Period | Binance News on Binance Square*. https://www.binance.com/en/square/post/891551
25. *Podcast: Building DeFi's $25B Liquidity Engine, with Curve Founder Michael Egorov*. https://lex.substack.com/p/podcast-building-defis-25b-liquidity
26. *crvUSD: a novel stablecoin design by Curve | Galaxy*. http://galaxy.com/insights/research/curve-stablecoin-crvusd
27. *description: Another August, another CRV Emission Rate cut: ~137.4M → ~115.5M CRV/year (≈15.9%) as Epoch 5 starts. Permissionless, hardcoded, and just in time for Curve’s 5th anniversary. title: CRV Emission Rate Gets a Cut - As Programmed image: https://storage.ghost.io/c/84/bd/84bdf1ce-3211-4e56-85ff-6bf76cbb2657/content/images/size/w1200/2025/08/image.png*. https://news.curve.finance/crv-emission-rate-gets-a-cut-as-programmed/
28. *How Curve Finance’s CRV Token Launched Without Anyone Knowing*. https://cryptobriefing.com/curve-finances-crv-token-launched-without-anyone-knowing
29. *Michael Egorov*. http://linkedin.com/in/michael-egorov
30. *Curve Finance 2026 Company Profile: Valuation, Funding & Investors | PitchBook*. https://pitchbook.com/profiles/company/463111-75
31. *Contract Addresses*. https://docs.convexfinance.com/convexfinance/faq/contract-addresses
32. *Swiss Stake AG, Zug, Switzerland, Schweizer Handelsregister CHE-482.934.709: Network, Financial information*. https://www.northdata.com/Swiss%20Stake%20AG%2C%20Zug/CHE-482.934.709
33. *Curve DAO agrees to $44m compensation for July hack victims – DL News*. https://www.dlnews.com/articles/defi/curve-votes-44-million-usd-in-crv-tokens-for-lp-hack-victims
34. *Contract Deployments | Curve Knowledge Hub*. https://docs.curve.finance/user/deployments
35. [
	Michael Egorov | Address: 0x7a16ff82...e72835428 | Etherscan
](http://etherscan.io/address/0x7a16ff8270133f063aab6c9977183d9e72835428)
36. [
	Curve DAO Token (CRV) | ERC-20 | Address: 0xD533a949...bA034cd52 | Etherscan
](https://etherscan.io/token/0xD533a949740bb3306d119CC777fa900bA034cd52)
37. *veCRV | Curve Knowledge Hub*. https://docs.curve.finance/user/curve-tokens/vecrv
38. *crvUSD's exploit trilogy: three shocks, no collapse | Pharos*. https://pharos.watch/learn/case-studies/crvusd-exploit-trilogy
39. *Analysis of wallets involved in CRV OTC deals amid news of Curve founder's position liquidation*. https://paragraph.com/@stsoien/analysis-of-wallets-involved-in-crv-otc-deals-amid-news-of-curve-founder-s-position-liquidation
40. *502 Bad Gateway*. https://etherscan.io/address/0x41af8cC0811DD07F167752B821CF5B11DBa7Ca85
41. [
	Curve: Voting Ownership | Address: 0xe478de48...ed7db3356 | Etherscan
](https://etherscan.io/address/0xe478de485ad2fe566d49342cbd03e49ed7db3356)
42. [
	Address: 0x5f3b5DfE...2a494e2A2 | Etherscan
](https://etherscan.io/address/0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2)
43. [
	Curve: crvUSD Token | Address: 0xf939E0A0...E57ac1b4E | Etherscan
](https://etherscan.io/address/0xf939E0A03FB07F59A73314E73794Be0E57ac1b4E)
44. [
	Curve: Ownership Agent | Address: 0x40907540...e6b0b9968 | Etherscan
](https://etherscan.io/address/0x40907540d8a6C65c637785e8f8B742ae6b0b9968)
45. [
	Curve: DAI/USDC/USDT Gauge | Address: 0xbfcf6329...2d9d0952a | Etherscan
](https://etherscan.io/address/0xbfcf63294ad7105dea65aa58f8ae5be2d9d0952a)
46. [
	Michael Egorov | Address: 0x7a16fF82...e72835428 | Etherscan
](https://etherscan.io/address/0x7a16fF8270133F063aAb6C9977183D9e72835428)
47. [
	Curve: eDAO | Address: 0x467947EE...3C96B1E0c | Etherscan
](https://etherscan.io/address/0x467947EE34aF926cF1DCac093870f613C96B1E0c)
48. [
	Curve: Gauge Controller | Address: 0x2F50D538...C9D5846bB | Etherscan
](https://etherscan.io/address/0x2F50D538606Fa9EDD2B11E2446BEb18C9D5846bB)
49. [
	Curve: scrvUSD Token | Address: 0x0655977F...7aAb84367 | Etherscan
](https://etherscan.io/address/0x0655977FEb2f289A4aB78af67BAB0d17aAb84367)
50. [
	Curve: Minter | Address: 0xd061D61a...261C2fcE0 | Etherscan
](https://etherscan.io/address/0xd061D61a4d941c39E5453435B6345Dc261C2fcE0)
51. [
	Address: 0x6508ef65...33b2d290b | Etherscan
](https://etherscan.io/address/0x6508ef65b0bd57eabd0f1d52685a70433b2d290b)
52. [
	Curve: Parameter Agent | Address: 0x4EEb3bA4...2DF948c5f | Etherscan
](https://etherscan.io/address/0x4EEb3bA4f221cA16ed4A0cC7254E2E32DF948c5f)
53. [
	Address: 0x4e6bb6b7...48bf57939 | Etherscan
](https://etherscan.io/address/0x4e6bb6b7447b7b2aa268c16ab87f4bb48bf57939)
54. [
	Address: 0x9a873656...Ab466a0B0 | Etherscan
](https://etherscan.io/address/0x9a873656c19Efecbfb4f9FAb5B7acdeAb466a0B0)
55. [
	Curve: CRV Token | Address: 0xD533a949...bA034cd52 | Etherscan
](https://etherscan.io/address/0xD533a949740bb3306d119CC777fa900bA034cd52)
56. [
	Address: 0xc840e5ed...151b2fd6e | Etherscan
](https://etherscan.io/address/0xc840e5ed7a1b6a9c1a6bf1ecaca6ddb151b2fd6e)
57. [
	Curve: Voting Parameter | Address: 0xbcff8b0b...9cf330399 | Etherscan
](https://etherscan.io/address/0xbcff8b0b9419b9a88c44546519b1e909cf330399)
58. [
	Address: 0xE7e86c60...F2b62795d | Etherscan
](https://etherscan.io/address/0xE7e86c6055B964C7894d33e037eaD34F2b62795d)
59. [
	Curve.fi: Community Funds | Address: 0xe3997288...04f513267 | Etherscan
](https://etherscan.io/address/0xe3997288987e6297ad550a69b31439504f513267)
60. *Framework Ventures*. https://framework.ventures/
61. *Curve gauge*. https://curve.readthedocs.io/dao-gauges.html
62. *Portfolio - framework.ventures*. https://www.framework.ventures/portfolio
63. *Curve Gauge Wars - The Game Behind $2B of Stablecoin ...*. https://defi-explained.dev/curve/gauge-wars/
64. *Curve DAO: veCRV Governance Model — ZUG DAO*. https://zugdao.com/profiles/curve-dao
65. *Curve.finance :: Pools*. https://classic.curve.finance/pools
66. *Portfolio | ParaFi*. http://parafi.com/portfolio
67. *Julien Bouteloup - People in crypto - IQ.wiki*. http://iq.wiki/wiki/julien-bouteloup
68. *The Curve Wars: How DeFi Learned to Buy Votes | LeveX*. https://levex.com/en/blog/curve-wars
69. *Julien Bouteloup | Coinpedia User Profile*. http://app.coinpedia.org/bneiluj
70. *Convex Finance (CVX) - What it is, how it works and verified ...*. https://entropikaizen.com/en/library/convex-finance/
71. *Curve Finance - Crunchbase Company Profile & Funding*. https://www.crunchbase.com/organization/curve-finance
72. *The Curve Wars Explained - flovtec*. https://flovtec.com/post/the-curve-wars-explained
73. *Convex Finance | New York Asset Manager | Altss*. https://altss.com/profile/convex-finance
74. *Pools - Curve*. https://www.curve.finance/dex/ethereum/pools
75. *Curve (CRV): Key Information*. https://www.coinhouse.com/curve
76. *Julien Bouteloup*. http://julienbouteloup.com/
77. *Julien Bouteloup*. http://linkedin.com/in/jbouteloup
78. *Tracxn Private Data*. https://tracxn.com
79. *http://debank.com/profile/0x7a16ff8270133f063aab6c9977183d9e72835428/history*. http://debank.com/profile/0x7a16ff8270133f063aab6c9977183d9e72835428/history
80. *http://theblock.co/post/244183/binance-labs-commits-5-million-to-invest-in-curve-dao-tokens*. http://theblock.co/post/244183/binance-labs-commits-5-million-to-invest-in-curve-dao-tokens
