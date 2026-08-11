# CRV Ownership Map: Locked Supply, Exchanges, and Whale Risk

## Executive Summary

- **Escrow Dominates The Headline**: Curve's voting-escrow contract holds [M] **850.910M CRV**, or [M] **35.3242%** of the [M] **2.409B CRV** live Ethereum supply; this is pooled locked collateral, not one freely selling whale [2][3] -> exclude it from naive "single-whale" alarms, but monitor unlock and wrapper demand.
- **Direct Concentration Remains High**: The top [M] **10** addresses hold [M] **57.7899%** and the top [M] **100** hold [M] **82.3619%** of supply [2][4] -> treat address labels and contract type as part of every concentration calculation.
- **Exchange Custody Is Material**: Publicly tagged exchange and custodian addresses in the top [M] **100** hold [M] **513.443M CRV**, [M] **21.315%** of supply; Binance tags alone account for [M] **203.611M**, [M] **8.453%** [2][4] -> Binance clusters are the highest-priority liquidity watch, but their balances are customer custody, not proprietary inventory.
- **A Large Recent Transfer Deserves An Alert**: Rank [M] **71** sent [M] **110.000M CRV** to `0x8aeF392ed1D608045609aE5586a23fE8f609469c` on [M] **2026-07-23** [7] -> trace the destination and subsequent exchange hops before fading any related impulse.
- **Sampled Exchange Flows Need Classification**: The [M] **67.022M** inflow to Binance rank [M] **2** came from another Binance-tagged wallet, while rank [M] **25** received [M] **9.515M** from Bitvavo and rank [M] **72** received [M] **812,439.837** from Binance [12][6][8] -> distinguish internal reshuffles from true deposits and withdrawals.
- **Institution Claims Are Mostly Historical Or Unverifiable**: Galaxy Digital has a currently tagged top-[M] **100** wallet with [M] **3.509M CRV**; ParaFi, Framework, BlockTower, Wintermute, Jump, and a16z do not have a current beneficial CRV balance proven by the public evidence reviewed [4][27][22][19] -> publish "not publicly verified," not zero.
- **The Curve Wars Are A Control Layer, Not A Direct-Holder List**: Convex, Yearn, and Stake DAO aggregate governance through wrappers and voter proxies; current controller-level veCRV amounts were not exposed by the available public pages, and the accessible Dune query is deprecated and [M] **4 years** stale [23][28][21] -> do not invent a current voting-share league table.
- **OTC Overhang Is Historical, Not A Live Lock**: Egorov sold [M] **72M CRV** to [M] **15** entities at [M] **$0.40** in [M] **2023**, with a reported [M] **3-6 month** handshake lock [26][24] -> those restrictions have long expired, so only current wallet activity is actionable.
- **Mean Reversion Needs A Flow Filter**: One-hour reversals are least trustworthy when a newly detected external whale-to-exchange transfer, wrapper depeg, or liquidation is still propagating -> pause entries until destination classification, spot volume, and order-book absorption agree.

## Method, Scope, And Data Quality

| Field | Treatment |
|---|---|
| Snapshot | [M] Ethereum CRV holder snapshot researched on [M] **2026-08-11**. Blockscout reports raw total supply equivalent to [M] **2,408,860,500.267785 CRV** and [M] **105,597** holders [3]. |
| Denominator | [M] Live minted Ethereum supply, not the [M] approximately **3.03B** fixed maximum. Curve says remaining emissions continue gradually and vesting completed in [M] **August 2024** [20]. |
| Holder unit | One Ethereum address. Exchange omnibus wallets, bridges, pools, wrappers, and the veCRV escrow are not single beneficial owners. |
| Entity labels | [M] Public Blockscout labels at snapshot time. "Unidentified" is not evidence that the address is an individual. |
| Flow window | [M] [M] **90 days**, cutoff [M] **2026-05-13**. A working address feed was obtained for [M] **18/100** rows; the other [P] **82/100** are "feed unavailable," not dormant. |
| Number tags | **[M]** measured directly or deterministically calculated from measured data; **[E]** estimated/inferred; **[P]** unavailable placeholder. Addresses, transaction hashes, citation IDs, and source-list numbering are identifiers, not quantities. |

This is a direct Ethereum wallet map, not a universal beneficial-ownership registry. It excludes CRV represented only inside centralized exchange ledgers, multisig signers, undisclosed prime-broker accounts, and indirect positions that cannot be resolved from public data.

## Top 100 Ethereum CRV Holders

Balances and shares below are [M] measured against [M] **2,408,860,500.267785 CRV**. "Recent movement" reports the latest material transfer visible in the successfully retrieved [M] **90-day** feed; a [P] entry must not be read as inactivity [3].

| Rank | Full address | CRV balance | Supply | Public entity label | Analytical type | Recent movement |
|---:|---|---:|---:|---|---|---|
| [M] 1 | `0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2` | [M] 850.909895M | [M] 35.324167% | Curve.fi; Voting Escrow; Vyper_contract | Protocol escrow | [M] ACTIVE; [M] 2026-08-11 IN [M] 473.636 CRV [35] [2] |
| [M] 2 | `0x5a52E96BAcdaBb82fd05763E25335261B270Efcb` | [M] 172.043745M | [M] 7.142122% | Binance 28; Binance: Hot Wallet; HOT WALLET; Exchange; Binance | Exchange/custodian | [M] ACTIVE; [M] 2026-06-11 IN [M] 67.022M, Binance internal [12] [2] |
| [M] 3 | `0x300d1a01b2C8fc34d5D15071B2611560D7AB9d61` | [M] 64.910637M | [M] 2.694662% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 4 | `0x7cD7dB9D5F402E5a27774BEE9d61aB8F21cC51FD` | [M] 64.786992M | [M] 2.689529% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 5 | `0x72402cE4d16619E88cEFF669634997c360b0f0ad` | [M] 64.786992M | [M] 2.689529% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 6 | `0xBE7BE7023902f09CC28f0101a3E6E313Bf2Bc626` | [M] 47.370265M | [M] 1.966501% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 7 | `0x611f7bF868a6212f871e89F7e44684045DdFB09d` | [M] 33.315101M | [M] 1.383023% | OKX: Cold Wallet; Exchange; OKX | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 8 | `0xd2DD7b597Fd2435b6dB61ddf48544fd931e6869F` | [M] 33.247690M | [M] 1.380225% | Kraken 246; Exchange; Kraken | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 9 | `0x8Fa129F87B8a11ee1ca35Abd46674F8b66984d4a` | [M] 31.403886M | [M] 1.303682% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 10 | `0x3a5cc8689D1b0cEf2c317bC5C0aD6Ce88B27D597` | [M] 29.303713M | [M] 1.216497% | BitGo: MultiSig 2; Luno: Hot Wallet; HOT WALLET; Exchange; Luno 4; BitGo; Luno; WalletSimple | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 11 | `0x7DAFbA1d69F6C01AE7567Ffd7b046Ca03B706f83` | [M] 25.576344M | [M] 1.061761% | Kraken 245; Exchange; Kraken | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 12 | `0x77FB357f55BEf5a70d30663955F8C9f35794DF0E` | [M] 25.464483M | [M] 1.057117% | eToro 4; Exchange; note_0 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 13 | `0x5dC61282CdCf58a27f7a5C9612AEA3d2330964bE` | [M] 20.864162M | [M] 0.866142% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 14 | `0xa3A7B6F88361F48403514059F1F16C8E78d60EeC` | [M] 18.910146M | [M] 0.785025% | Arbitrum One: L1 ERC20 Gateway; Layer 2; Bridge; Nitro; Arbitrum One | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 15 | `0xF977814e90dA44bFA03b6295A0616a897441aceC` | [M] 18.000000M | [M] 0.747241% | Binance: Hot Wallet 20; HOT WALLET; Exchange; Binance 8; Binance | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 16 | `0x88a1493366D48225fc3cEFbdae9eBb23E323Ade3` | [M] 15.000092M | [M] 0.622705% | Exchange; ByBit; Bybit 2 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 17 | `0x841ed663F2636863D40be4EE76243377dff13a34` | [M] 14.744625M | [M] 0.612100% | Robinhood 5; Exchange; note_0 | Exchange/custodian | [M] ACTIVE; [M] 2026-08-10 IN [M] 188,160.267 [5] [2] |
| [M] 18 | `0xCFE1a29dEb1F3729072Cad4e57F8b6E00487d500` | [M] 13.789456M | [M] 0.572447% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 19 | `0xafca625321Df8D6A068bDD8F1585d489D2acF11b` | [M] 13.566775M | [M] 0.563203% | LLAMMA-crvUSDAMM | DeFi contract | [M] ACTIVE; [M] 2026-08-11 IN [M] 355.920 [10] [2] |
| [M] 20 | `0x15Da7556D5ED888306839bed06f868AeaeDCb0d7` | [M] 11.397533M | [M] 0.473150% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 21 | `0x9b0c45d46D386cEdD98873168C36efd0DcBa8d46` | [M] 10.827107M | [M] 0.449470% | Revolut 3; Exchange; Revolut; note_0 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 22 | `0x575CCD8e2D300e2377B43478339E364000318E2c` | [M] 10.302751M | [M] 0.427702% | Curve: pre-CRV Liquidity Providers; Vyper_contract; Curve | Legacy distributor | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 23 | `0x326D9f47BA49BBAac279172634827483af70a601` | [M] 9.819981M | [M] 0.407661% | Bitkub: Deposit Address; Bitkub 1; DEPOSIT ADDRESS; Exchange; note_0; Bitkub | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 24 | `0x3B2c50268B2225e2286e49162837D5744Ae024cd` | [M] 9.646940M | [M] 0.400477% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 25 | `0x3A3488940069c59a412F8DEF76772C402596D4c2` | [M] 9.515280M | [M] 0.395012% | Unidentified | Unidentified contract | [M] ACTIVE; [M] 2026-07-20 IN [M] 9.515M from Bitvavo [6] [2] |
| [M] 26 | `0x7B95Ec873268a6BFC6427e7a28e396Db9D0ebc65` | [M] 9.231447M | [M] 0.383229% | Aave v3 CRV | DeFi contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 27 | `0x377b8CE04761754E8Ac153B47805A9Cf6B190873` | [M] 9.226276M | [M] 0.383014% | Upbit 59; Exchange; note_0 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 28 | `0xdCE24C26d548E22495018A814892f1d174C335A4` | [M] 9.050306M | [M] 0.375709% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 29 | `0x98ADeF6F2ac8572ec48965509d69A8Dd5E8BbA9D` | [M] 8.698826M | [M] 0.361118% | Binance 93; Exchange; Binance | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 30 | `0xf510Dc673c5E4A8c274A98c758FE33Fc4838Be79` | [M] 8.622817M | [M] 0.357962% | Unidentified | Unidentified contract | [M] ACTIVE; [M] 2026-07-27 OUT [M] 100.094 to Binance [36] [2] |
| [M] 31 | `0xAFCD96e580138CFa2332C632E66308eACD45C5dA` | [M] 8.550001M | [M] 0.354940% | Gemini: Deposit Address; Gemini_Deposit_0xafcd; Gemini: Cold Wallet; DEPOSIT ADDRESS; Exchange; Gemini 12; Gemini | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 32 | `0xcC282E2004428939ee5149A9e7872F0B4d5d5ec7` | [M] 8.384113M | [M] 0.348053% | Kraken: Hot Wallet 3; Exchange; Kraken | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 33 | `0xffa8DB7B38579e6A2D14f9B347a9acE4d044cD54` | [M] 8.171356M | [M] 0.339221% | Bitget 35; Exchange; note_0 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 34 | `0xc420C9d507D0E038BD76383AaADCAd576ed0073c` | [M] 7.922062M | [M] 0.328872% | GnosisSafeProxy | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 35 | `0x5F633CfA283402e8B4855D9a3db4A3c1A1a9C6f5` | [M] 7.397028M | [M] 0.307076% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 36 | `0x91D40E4818F4D4C57b4578d9ECa6AFc92aC8DEbE` | [M] 7.326500M | [M] 0.304148% | OKX 193; Exchange; note_0 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 37 | `0xB1C33b391C2569B737eC387E731E88589e8ec148` | [M] 7.193402M | [M] 0.298623% | CRV/ETH Exploiter 2; Exploit; note_0 | Exploit-linked | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 38 | `0xD347Ce96266d99aC67DEbb15b3edD43a9E94B751` | [M] 6.916734M | [M] 0.287137% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 39 | `0xCFFAd3200574698b78f32232aa9D63eABD290703` | [M] 6.915114M | [M] 0.287070% | Crypto.com Exchange: Hot Wallet; HOT WALLET; Crypto.com Exchange | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 40 | `0x1503753b6849267fDcE121FD6DFb671239357b33` | [M] 6.869121M | [M] 0.285161% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 41 | `0xe444DD3939d81c335Fcdd158C4361625bebb71bb` | [M] 6.591968M | [M] 0.273655% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 42 | `0x99C9fc46f92E8a1c0deC1b1747d010903E884bE1` | [M] 6.414845M | [M] 0.266302% | Optimism: Gateway; Layer 2; Optimism | Exchange/custodian | [M] ACTIVE; [M] 2026-08-06 IN [M] 124.884 [37] [2] |
| [M] 43 | `0xE4F02AcCC88A3000f11aFeC71C04896127a3aeB5` | [M] 6.071093M | [M] 0.252032% | Proxy_e4f0_aeb5; Smart Account by Safe | Unidentified contract | [M] ACTIVE; [M] 2026-08-10 OUT [M] 39,225.707 to GPv2 [38] [2] |
| [M] 44 | `0x88A3BC674eC3c8D589F460dda027bB7013a1003E` | [M] 5.780256M | [M] 0.239958% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 45 | `0x8370a7fc08190B3233a5694b042529E75F2252Eb` | [M] 5.780255M | [M] 0.239958% | Unidentified | Unidentified contract | [M] ACTIVE; [M] 2026-06-04 OUT [M] 31 to Coinbase [39] [2] |
| [M] 46 | `0x1887FA9EdADeaB7562B01CC3F4FA246AcE2c3Cdd` | [M] 5.489442M | [M] 0.227885% | Robinhood 9; Robinhood; Exchange | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 47 | `0xAF4211Afd150947b5018b337454Db874C562a711` | [M] 5.458884M | [M] 0.226617% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 48 | `0xDbB53a6ef7aFe05b7B009624Fd6101333367372F` | [M] 5.392768M | [M] 0.223872% | Exchange; Bithumb 421; note_0 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 49 | `0x71956a1Cd5a4233177F7Bf9a2d5778851e201934` | [M] 5.197700M | [M] 0.215774% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 50 | `0xA9D1e08C7793af67e9d92fe308d5697FB81d3E43` | [M] 5.162563M | [M] 0.214316% | Coinbase Exchange: Hot Wallet; Exchange Gateway 10; HOT WALLET; Coinbase10; Coinbase Exchange | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [2] |
| [M] 51 | `0x6D6CC65E2060D0A280FCd47b6c22Ec5636797FEc` | [M] 4.934713M | [M] 0.204857% | ERC1967Proxy / Vault | DeFi contract | [M] DORMANT-90D; last [M] 2025-11-20 IN [M] 4.933M [16] [4] |
| [M] 52 | `0x667413B859CA5DF5Da0705c48DCa7632d44409D5` | [M] 4.912065M | [M] 0.203917% | Unidentified | Unidentified contract | [M] DORMANT-90D; last [M] 2026-03-26 IN [M] 1.200M from Coinbase [14] [4] |
| [M] 53 | `0x8CB5416edBce99AA1cAf3e16b594F97272E7b500` | [M] 4.888843M | [M] 0.202953% | VestSplitter | Vesting contract | [M] ACTIVE; [M] 2026-08-08 OUT [M] 592.707 [13] [4] |
| [M] 54 | `0x28C6c06298d514Db089934071355E5743bf21d60` | [M] 4.868231M | [M] 0.202097% | Binance: Hot Wallet | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 55 | `0xC882b111A75C0c657fC507C04FbFcD2cC984F071` | [M] 4.854041M | [M] 0.201508% | Gate.io: Deposit Address | Exchange/custodian | [M] ACTIVE; [M] 2026-07-18 IN [M] 4.854M, Gate internal [40] [4] |
| [M] 56 | `0xF4E6DEEA1B4DA85C2d68DB8d771d37EC1148B853` | [M] 4.712217M | [M] 0.195620% | Coinhako 7 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 57 | `0x0fa5B9B2805e2D0f25dee42730CF4E30C9e7e0b1` | [M] 4.608548M | [M] 0.191317% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 58 | `0x28cC933fecf280E720299b1258e8680355D8841F` | [M] 4.580258M | [M] 0.190142% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 59 | `0xf35A6bD6E0459A4B53A27862c51A2A7292b383d1` | [M] 4.556812M | [M] 0.189169% | Coinspot | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 60 | `0x40ec5B33f54e0E8A33A975908C5BA1c14e5BbbDf` | [M] 4.513576M | [M] 0.187374% | RootChainManagerProxy / Polygon (Matic): ERC20 Bridge | Bridge escrow | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 61 | `0x76eC5A0D3632b2133d9f1980903305B62678Fbd3` | [M] 4.379854M | [M] 0.181823% | BtcTurk 14 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 62 | `0x41A7F817bC60298073BB84af7cbd999C94Cf402A` | [M] 4.378447M | [M] 0.181764% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 63 | `0x440888714A6afeD60ff44e9975A96E6a36f7Fac4` | [M] 4.339355M | [M] 0.180141% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 64 | `0xa5946A2C7A6C4232224b89a696AE51879bf5aED1` | [M] 4.227032M | [M] 0.175478% | WalletSimple | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 65 | `0xaa0C3f5F7DFD688C6E646F66CD2a6B66ACdbE434` | [M] 4.188866M | [M] 0.173894% | CvxCrvStakingWrapper | DeFi contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 66 | `0x3CC936b795A188F0e246cBB2D74C5Bd190aeCF18` | [M] 4.156816M | [M] 0.172564% | Mexc 3 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 67 | `0x120368E46c4F15622f81a1d094ec639AfF7C4a67` | [M] 4.068100M | [M] 0.168881% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 68 | `0x9c87E5EFc511e27739aBC88Ad2bD8Db304De3E27` | [M] 4.062585M | [M] 0.168652% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 69 | `0xA023f08c70A23aBc7EdFc5B6b5E171d78dFc947e` | [M] 4.050314M | [M] 0.168142% | Crypto.com 22 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 70 | `0xd367E507282Cd1b461891bD86051F4cb6d10069B` | [M] 3.975857M | [M] 0.165051% | Fake_Phishing5939391 | Exploit-linked | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 71 | `0x9d38093CbCfAB5EbA3983b54b43292bc14e82e84` | [M] 3.960653M | [M] 0.164420% | Unidentified | Unidentified contract | [M] ACTIVE; [M] 2026-07-23 OUT [M] 110.000M to 0x8aeF392ed1D608045609aE5586a23fE8f609469c [7] [4] |
| [M] 72 | `0x845030307099dd389Ffe72481D0639F2cf780624` | [M] 3.908015M | [M] 0.162235% | Unidentified | Unidentified contract | [M] ACTIVE; [M] 2026-05-24 IN [M] 812,439.837 from Binance [8] [4] |
| [M] 73 | `0xf44a3Ff846057732AFc26ef9b25a0a747566c790` | [M] 3.895059M | [M] 0.161697% | Unidentified | Unidentified contract | [M] ACTIVE; [M] 2026-07-21 IN [M] 3,895.058 [11] [4] |
| [M] 74 | `0xa3F74537F048B893D726C173CB322Fd21A28b18A` | [M] 3.790898M | [M] 0.157373% | WalletSimple / Bitstamp 59 | Exchange/custodian | [M] DORMANT-90D; last [M] 2026-05-11 OUT [M] 988,535, Bitstamp internal [15] [4] |
| [M] 75 | `0xedC6BacdC1e29D7c5FA6f6ECA6FDD447B9C487c9` | [M] 3.767226M | [M] 0.156390% | Bitvavo: Cold 1 | Exchange/custodian | [M] DORMANT-90D; last [M] 2026-01-04 OUT [M] 40,000, Bitvavo internal [9] [4] |
| [M] 76 | `0xa94bEC732593e4eE6a8D8687A9c35af7d9977E2c` | [M] 3.750000M | [M] 0.155675% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 77 | `0xb0A3A2B60E969AFD26561429Aa4c1444C57E4411` | [M] 3.688775M | [M] 0.153134% | Bitvavo: Deposit Address | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 78 | `0x15abb66bA754F05cBC0165A64A11cDed1543dE48` | [M] 3.508692M | [M] 0.145658% | Galaxy Digital: 0x15a...E48 | Institution/fund | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 79 | `0x0D0707963952f2fBA59dD06f2b425ace40b492Fe` | [M] 3.487324M | [M] 0.144771% | Gate.io: Hot Wallet | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 80 | `0xB0A27099582833c0Cb8C7A0565759fF145113d64` | [M] 3.478710M | [M] 0.144413% | OKX 153 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 81 | `0x93228d328c9c74c2BFE9f97638bbb5ef322f2Bd5` | [M] 3.398356M | [M] 0.141077% | Bybit: Wallet 4 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 82 | `0x73C0B7bC23796513699A5415b9F8F3D295002cE8` | [M] 3.362357M | [M] 0.139583% | Coinbase Prime Custody | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 83 | `0x504Ce9e51E508C85a161058C12e970a903d482fc` | [M] 3.273739M | [M] 0.135904% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 84 | `0xB51Bf9029d778899d42e96ebCdc0498bd061006d` | [M] 3.262763M | [M] 0.135448% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 85 | `0x4a2D57d669f2194Fa7B5DF619cbA9F33CceA26BD` | [M] 3.239977M | [M] 0.134502% | Bitstamp 51 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 86 | `0x4A4aaA0155237881FBD5C34BfaE16e985A7B068D` | [M] 3.232384M | [M] 0.134187% | OKX 154 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 87 | `0x730C2da31e6a183bA4486B6D72c3B9192BAE7d75` | [M] 3.191040M | [M] 0.132471% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 88 | `0x00654A72132B81E479CC781401495196FfE48df5` | [M] 3.099892M | [M] 0.128687% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 89 | `0xd8521f74E45771436BC8960ca63F592D18Af801b` | [M] 3.068920M | [M] 0.127401% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 90 | `0x436F6186cD323ABd8433bf1311389e561356B3B5` | [M] 3.037461M | [M] 0.126095% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 91 | `0x7f604D597c15b2e2F60DC645844f68b1D781b752` | [M] 2.981230M | [M] 0.123761% | Bitstamp 61 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 92 | `0xB9B13BA314ac71A5A72E6eDD84Cc78a77d90A818` | [M] 2.932551M | [M] 0.121740% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 93 | `0x4eBdF703948ddCEA3B11f675B4D1Fba9d2414A14` | [M] 2.910499M | [M] 0.120825% | Curve: crvUSDETHCRV Pool | DeFi contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 94 | `0x07B1c12BE0d62fe548a2b4b025Ab7A5cA8DEf21E` | [M] 2.904448M | [M] 0.120574% | UniswapV3Pool | DeFi contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 95 | `0x29eA0aB02778E4F014e803af697f9204319Ca4ae` | [M] 2.864955M | [M] 0.118934% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 96 | `0x184F50CF09eee1baA1F28090c07f950fc938eD3c` | [M] 2.778430M | [M] 0.115342% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 97 | `0x0529ea5885702715e83923c59746ae8734c553B7` | [M] 2.688786M | [M] 0.111621% | Bitpanda 18 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 98 | `0x916ED5586bB328E0eC1a428af060DC3D10919d84` | [M] 2.679114M | [M] 0.111219% | CoinSpot 14 | Exchange/custodian | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 99 | `0xA17DE10b843F4D5c38caCe3cB1D6AFC4063F1e59` | [M] 2.664238M | [M] 0.110602% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |
| [M] 100 | `0x5898210880085C4065d6A3C04Df3cD6F1dEa9BBa` | [M] 2.601392M | [M] 0.107993% | Unidentified | Unidentified contract | [P] 90d transfer feed unavailable; not classified as dormant [4] |

**Decision-ready takeaway:** the table contains [M] **100** addresses but fewer than [M] **100** independent economic actors. The escrow, bridges, pools, wrappers, and omnibus exchanges aggregate many users; summing them as whales materially overstates coordinated sell power.

## Concentration: High, But Contract-Heavy

| Metric | Result | Interpretation |
|---|---:|---|
| Top-[M] **1** direct address | [M] **35.324167%** | Voting-escrow contract, not one liquid whale [2]. |
| Top-[M] **10** direct addresses | [M] **57.789935%** | Includes escrow and multiple exchange/contract addresses [2]. |
| Top-[M] **10** excluding rank [M] **1** | [M] **22.465768%** | Better liquid-headline sensitivity proxy, but still includes custodians and contracts [2]. |
| Top-[M] **100** direct addresses | [M] **82.361925%** | Leaves [M] **17.638075%** across the long tail [2][4]. |
| HHI contribution from top [M] **100** | [M] **0.134157**, or [M] **1,341.57** on a [M] **0-10,000** scale | A lower bound for whole-distribution HHI because omitted tail squares are positive. |
| Gini within top [M] **100** only | [M] **0.735756** | Describes inequality among these [M] **100** rows; it is not the all-holder Gini. |
| Universal DeFi holder average | [P] **Not available** | Research finds DeFi voting rights highly concentrated, but supplies no universal holder-balance average [29]. |
| External voting benchmark | [M] Gini **above 0.94** in a Uniswap governance analysis | Not apples-to-apples with CRV wallet balances or this top-[M] **100** subset [30]. |

The observation is strong direct-address concentration. The mechanism is mixed: permanent/long-lived locking, custodial aggregation, bridge escrow, and genuine whales all occupy the same holder ranking. The implication is that raw concentration is useful for operational monitoring but weak as a standalone manipulation score. Use the type-adjusted map rather than comparing [M] **82.36%** to an invented "DeFi average."

## Exchange Holdings And Sampled Flows

| Exchange or custodian tag | Top-100 CRV | Supply | Attribution caveat |
|---|---:|---:|---|
| Binance | [M] 203.610802M | [M] 8.452578% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Kraken | [M] 67.208147M | [M] 2.790039% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| OKX | [M] 47.352695M | [M] 1.965772% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Luno/BitGo | [M] 29.303713M | [M] 1.216497% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| eToro | [M] 25.464483M | [M] 1.057117% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Robinhood | [M] 20.234067M | [M] 0.839985% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Bybit | [M] 18.398448M | [M] 0.763782% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Crypto.com | [M] 10.965427M | [M] 0.455212% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Revolut | [M] 10.827107M | [M] 0.449470% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Bitstamp | [M] 10.012105M | [M] 0.415637% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Bitkub | [M] 9.819981M | [M] 0.407661% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Upbit | [M] 9.226276M | [M] 0.383014% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Gemini | [M] 8.550001M | [M] 0.354940% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Coinbase | [M] 8.524920M | [M] 0.353898% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Gate.io | [M] 8.341366M | [M] 0.346278% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Bitget | [M] 8.171356M | [M] 0.339221% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Bitvavo | [M] 7.456001M | [M] 0.309524% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| CoinSpot | [M] 7.235926M | [M] 0.300388% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Bithumb | [M] 5.392768M | [M] 0.223872% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Coinhako | [M] 4.712217M | [M] 0.195620% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| BtcTurk | [M] 4.379854M | [M] 0.181823% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| MEXC | [M] 4.156816M | [M] 0.172564% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| Bitpanda | [M] 2.688786M | [M] 0.111621% | [M] Direct Ethereum wallets carrying that public tag; beneficial owners may be customers [2][4] |
| **Tagged total** | [M] **532.033263M** | [M] **22.086512%** | [M] Sum of public top-[M] **100** tags; lower bound if untagged exchange wallets exist. |

The exchange total measures addresses, not the exchanges' own economic positions. It can rise because users deposit, because an exchange consolidates hot wallets, or because a market maker transfers collateral. That distinction is visible in the sampled events:

| Venue/event | [M] Observed transfer | Classification | Signal |
|---|---|---|---|
| Binance rank [M] **2** | [M] **67.022M IN** on [M] **2026-06-11** [12] | [M] Binance-tag to Binance-tag | Internal reshuffle; weak sell signal. |
| Bitvavo to rank [M] **25** | [M] **9.515M OUT** from Bitvavo on [M] **2026-07-20** [6] | Exchange withdrawal | Usually reduces immediately exchange-ready supply, though destination can later redeposit. |
| Binance to rank [M] **72** | [M] **812,439.837 OUT** on [M] **2026-05-24** [8] | Exchange withdrawal | Accumulation/custody candidate, not proven beneficial accumulation. |
| Rank [M] **30** to Binance | [M] **100.094 IN** on [M] **2026-07-27** [36] | External deposit | Too small relative to venue inventory to be a standalone alarm. |
| Gate rank [M] **55** | [M] **4.854M IN** on [M] **2026-07-18** [40] | Gate-tag to Gate deposit | Likely internal; weak directional signal. |
| Robinhood rank [M] **17** | [M] **188,160.267 IN** on [M] **2026-08-10** [5] | Destination tagged | Potential customer deposit or consolidation; beneficial intent unknown. |
| Bitstamp rank [M] **74** | Last [M] **988,535 OUT** on [M] **2026-05-11** [15] | Bitstamp internal, outside cutoff | No [M] **90-day** external-flow conclusion. |
| Bitvavo rank [M] **75** | Last [M] **40,000 OUT** on [M] **2026-01-04** [9] | Bitvavo internal, outside cutoff | Dormant in retrieved feed, not evidence of venue-wide dormancy. |

No defensible [P] **90-day net exchange flow** can be calculated from this partial address sample. The correct trading signal is a newly observed *external* deposit into a tagged venue, followed by exchange-side volume or order-book pressure, not a raw tagged-wallet balance change.

## Institution, Fund, DAO, And Organization Map

| Entity | Current direct CRV proven here | Entry/cost evidence | Current status and interpretation |
|---|---:|---|---|
| Curve voting escrow | [M] **850.910M** | [P] Not an investment entry | Aggregate locked CRV in the core veCRV contract [2]. |
| Curve community reserve/treasury | [P] Current wallet and balance not verified | [M] Initial allocation **152M CRV**, [M] **5%** [20] | Historical allocation is not a current treasury balance. |
| Convex Finance | [M] **4.188866M** in top-[M] **100** `CvxCrvStakingWrapper`; [P] total controlled veCRV | [P] Mixed user deposits | Voter proxy `0x989AEb4d175e16225E39E87d0D97A3360524AD80`; depositor `0x8014595F2AB54cD7c604B00E9fb932176fDc86Ae` [28]. Do not equate wrapper balance with all Convex control. |
| Yearn | [P] Current amount | [P] User mint/deposit basis | [M] **1 yCRV** represents [M] **1 max-locked veCRV** and cannot be redeemed for underlying CRV [21]. |
| Stake DAO | [P] Current CRV/sdCRV amount | [P] User deposits and treasury operations | Official Ethereum treasury is `0xf930ebbd05ef8b25b1797b9b2109ddc9b0d43063`, a [M] **4-of-7** multisig [25]; current CRV amount was not disclosed. |
| Galaxy Digital | [M] **3.508692M** | [P] Not public | Rank [M] **78** is publicly tagged Galaxy Digital [4]. |
| ParaFi | [P] Current balance not verified | [P] Not public | ParaFi reports [M] **$1.9B AUM** as of [M] **2026-03-31** and invests across public/private digital assets [27]. Litigation identifies ParaFi as a plaintiff and alleges inducement into investment/shareholder agreements, but does not prove a current CRV wallet [31]. |
| Framework Ventures | [P] Current balance not verified | [P] Not public | Official site says typical checks are [M] **$5M-$40M** and references a [M] **$400M** fund, but does not disclose current CRV [22]. |
| BlockTower | [P] No verified current public wallet | [P] Not public | Absence of a proved public address is not proof of no economic exposure. |
| Wintermute | [P] No explicit current CRV balance | [P] Not public | Runs OTC, liquidity, DeFi, ventures, and algorithmic trading; says entities trade assets belonging to them, but the reviewed page names BTC, ETH, DOGE, DYDX, OP, AAVE, UNI, and SOL, not CRV [19]. |
| Jump | [P] No verified current public wallet | [P] Not public | Do not infer CRV inventory from general market-making activity. |
| a16z | [P] No verified current public wallet | [P] Not public | No current beneficial CRV balance was established. |
| DWF Labs | [P] Current amount | [M] Historical [M] **2.5M CRV** at [M] **$0.40** | Named [M] **2023** OTC buyer; current position cannot be carried forward without wallet proof [24]. |
| Cream Finance | [P] Current amount | [M] Historical [M] **2.5M CRV** at [M] **$0.40** | Historical OTC buyer, not a verified current balance [24]. |
| Justin Sun | [P] Current amount | [M] Historical [M] **5M CRV** for [M] **$2M** | Historical buyer; no current wallet balance proved here [26][24]. |
| Jun Du | [P] Current amount | [M] Historical [M] **10M CRV** for [M] **$4M** | Historical buyer; current position unknown [26]. |
| DCFGod | [P] Current amount | [M] Historical [M] **4.25M CRV** at [M] **$0.40** | Historical buyer; current position unknown [26]. |
| Jeffrey Huang / Machi | [P] Current amount | [M] Historical [M] **3.75M CRV** at [M] **$0.40** | Historical buyer; current position unknown [26][24]. |
| Andrew Kang | [P] Amount and current balance | [M] Named as a buyer; amount not given | Source attribution is not enough to assign a current wallet [24]. |
| Sifu | [P] Amount and current balance | [M] Named as a buyer; amount not given | Source attribution is not enough to assign a current wallet [24]. |
| Anonymous `0xf510dc673c5e4a8c274a98c758fe33fc4838be79` | [M] Top-[M] **100** current balance shown in holder table | [M] Historical [M] **17.5M CRV** at [M] **$0.40** | Sent [M] **100.094 CRV** to Binance on [M] **2026-07-27** [26][36]. |
| Anonymous `0x4d3...` OTC wallet | [P] Current amount | [M] Historical [M] **2.5M CRV** at [M] **$0.40** | Historical on-chain purchase; current position not verified [24]. |

**OTC case study.** In [M] **August 2023**, Egorov sold [M] **72M CRV** to [M] **15** entities for [M] **$0.40** per token to reduce debt and liquidation risk [26]. The reported agreement was a [M] **3-6 month** handshake restriction, with an alternative sale threshold of [M] **$0.80** [24]. [E] Even if honored, that window would have ended by [M] **February 2024**; it is not a current lock.

A failure case shows why transfer direction matters. An OTC counterparty sent [M] **609,000 CRV** to Binance when CRV fell below [M] **$0.40**, then returned the tokens a few hours later [18]. The first hop looked bearish, but the reversal invalidated a simplistic deposit-equals-sale rule.

## veCRV, Wrappers, And The Curve Wars

| Layer/controller | Public address or instrument | Current amount | What it controls or changes |
|---|---|---:|---|
| Core voting escrow | `0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2` | [M] **850.910M CRV**, [M] **35.3242%** of live supply | Aggregate locked underlying. Voting power decays with remaining lock time, so CRV balance is not equal to current veCRV votes [2]. |
| Convex voter proxy | `0x989AEb4d175e16225E39E87d0D97A3360524AD80` | [P] Current veCRV/CRV not exposed on retrieved page | Officially labeled Convex voter proxy; page reports [M] **2,380,868** transfers but no usable CRV control total [33]. |
| Convex depositor | `0x8014595F2AB54cD7c604B00E9fb932176fDc86Ae` | [P] Current amount | Accepts CRV into Convex's locking path; cvxCRV token is `0x62B9c7356A2Dc64a1969e19C23e4f579F9810Aa7` [28]. |
| Convex wrapper | `0xaa0C3f5F7DFD688C6E646F66CD2a6B66ACdbE434` | [M] Direct top-[M] **100** CRV balance **4.188866M** | Wrapper inventory is not the same as Convex's total veCRV control [4][28]. |
| Yearn voter contract | `0xF147b8125d2ef93FB6965Db97D6746952a133934` | [P] Current CRV/veCRV not shown | Blockscout names `CurveYCRVVoter`; retrieved page shows [M] **148,046** transfers, but not a current control total [32]. |
| Yearn yCRV | yCRV and yvyCRV/st-yCRV | [P] Current supply/control | [M] **1 yCRV = 1 max-locked veCRV**; it is not redeemable for CRV but can trade on DEXs [21]. |
| Stake DAO treasury | `0xf930ebbd05ef8b25b1797b9b2109ddc9b0d43063` | [P] Current CRV/sdCRV not shown | Treasury supports yield generation and sdToken liquidity/vote incentives [25]. |
| Candidate voter contract | `0x52f541764E6e90eeBc5c21Ff570De0e2D63766B6` | [P] Current CRV/veCRV not shown | Page names `CurveYCRVVoter` and [M] **609,477** transfers, but does not itself prove Stake DAO beneficial ownership [34]. |
| Remaining direct lockers | Inside core escrow | [P] Current owner-by-owner split | Public top-controller query available in this research is deprecated and was last updated [M] **4 years** ago [23]. |

The mechanism separates underlying liquidity from governance control. Locking CRV reduces immediately transferable CRV, while transferable wrappers such as cvxCRV and yCRV let users exit economically through secondary markets without unlocking the underlying. Convex says locked CVX can direct emissions every [M] **14 days** across boosted platforms, linking CVX governance to Curve gauge outcomes [17].

The sell-pressure implication is two-sided. More CRV deposited into permanent wrapper systems lowers liquid CRV supply. But a widening cvxCRV/CRV or yCRV/CRV discount can weaken demand for new locking and shift speculative pressure to wrapper pools. Current controller percentages are [P] unavailable from the validated public sources, so no current "Convex controls X%" claim is made.

## Cross-Holdings And Contagion Web

| Entity/path | CRV connection | Other exposure | Link mechanism and limit |
|---|---|---|---|
| Convex | [M] Wrapper is top-[M] **100** holder; voter proxy/depositor are public | CVX, cvxCRV, Curve, Frax, f(x) governance | CVX-lock votes redirect emissions, which changes LP incentives and potential farmed-CRV selling [28][17]. |
| Yearn | [M] yCRV represents max-locked veCRV | yCRV, yvyCRV/st-yCRV, Yearn vault strategies | Wrapper price and vault yield affect demand to lock new CRV; underlying is not redeemable [21]. |
| Stake DAO | [P] Current amount; public CRV ecosystem participation | SDT, sdTokens, protocol-owned liquidity across Ethereum, Polygon, Arbitrum, Optimism, BSC, Avalanche | Treasury votes/incentives support sdToken liquidity; multi-chain assets add smart-contract and liquidity contagion, not a direct commodity linkage [25]. |
| Galaxy Digital | [M] **3.509M CRV** tagged wallet | Broader digital-asset and infrastructure business | A firm-level risk reduction could affect crypto inventory, but a tagged wallet does not reveal mandate, hedge, or cost basis [4]. |
| Aave V3 CRV contract | [M] **9.231M CRV** in rank [M] **26** | Aave lending collateral/deposits | This is pooled user/protocol-contract exposure, not automatically Aave treasury ownership [2]. |
| Curve LLAMMA | [M] Rank [M] **19** holds CRV | crvUSD liquidation/AMM system | Lending health can create CRV-specific transfer flow; the contract was active on [M] **2026-08-11** [10]. |
| Curve CRV/ETH pool | [M] Rank [M] **93** direct inventory | ETH and LP positions | Pool balance moves can be swaps or LP changes, not one holder's sale [4]. |
| Uniswap V3 pool | [M] Rank [M] **94** direct inventory | Paired assets and LP NFTs | Contract inventory reflects market making; pool transfers need swap-event context [4]. |
| Arbitrum bridge | [M] **18.910M CRV** rank [M] **14** | Bridged CRV claims on Arbitrum | Ethereum escrow backs users elsewhere; it is not Arbitrum treasury ownership [2]. |
| Optimism gateway | [M] **6.415M CRV** rank [M] **42** | Bridged CRV claims on Optimism | Bridge inflow/outflow changes chain location, not necessarily net buying/selling [2][37]. |
| Polygon bridge | [M] **4.514M CRV** rank [M] **60** | Bridged CRV claims on Polygon | Same escrow-versus-beneficiary distinction [4]. |
| Centralized exchanges | [M] **513.443M** tagged top-[M] **100** balance | Many customer assets and venue liabilities | Cross-asset liquidation can create correlated CRV flow, but omnibus balances do not reveal which customer or proprietary desk acts [2][4]. |
| Wintermute | [P] Current CRV not proved | BTC, ETH, DOGE, DYDX, OP, AAVE, UNI, SOL; OTC and algorithmic trading | A cross-asset inventory shock is plausible at a market maker, but without CRV position proof it remains [P], not a mapped current holding [19]. |
| ParaFi | [P] Current CRV not proved | Public and private digital-asset strategies | Portfolio-level deleveraging is a possible third-degree channel; litigation relationship is not a current wallet map [27][31]. |
| Framework | [P] Current CRV not proved | Early-stage venture portfolio | Venture-fund stress does not mechanically imply liquid CRV sales without wallet/mandate evidence [22]. |
| Historical OTC buyers | [M] DWF, Cream, Justin Sun, Jun Du, DCFGod, Machi and others bought in [M] **2023** | Their respective crypto businesses/tokens | The old purchase links identify potential actors, but current balance and cross-asset liquidation capacity are [P] [26][24]. |

No verified identified holder in this dataset has a documented oil-selling operation. Therefore, the proposed "oil falls -> organization sells CRV" chain is [P] unsupported. The defensible third-degree links are: market-wide collateral stress -> fund/market-maker risk reduction -> exchange deposit -> CRV order-flow pressure; and CVX/wrapper economics -> gauge votes/locking demand -> future CRV emissions and liquidity-provider selling.

## Ninety-Day Flow Signals

| Rank | Full address | Label | Retrieved signal |
|---:|---|---|---|
| [M] 1 | `0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2` | Curve.fi; Voting Escrow; Vyper_contract | [M] ACTIVE; [M] 2026-08-11 IN [M] 473.636 CRV [35] |
| [M] 2 | `0x5a52E96BAcdaBb82fd05763E25335261B270Efcb` | Binance 28; Binance: Hot Wallet; HOT WALLET; Exchange; Binance | [M] ACTIVE; [M] 2026-06-11 IN [M] 67.022M, Binance internal [12] |
| [M] 17 | `0x841ed663F2636863D40be4EE76243377dff13a34` | Robinhood 5; Exchange; note_0 | [M] ACTIVE; [M] 2026-08-10 IN [M] 188,160.267 [5] |
| [M] 19 | `0xafca625321Df8D6A068bDD8F1585d489D2acF11b` | LLAMMA-crvUSDAMM | [M] ACTIVE; [M] 2026-08-11 IN [M] 355.920 [10] |
| [M] 25 | `0x3A3488940069c59a412F8DEF76772C402596D4c2` | Unidentified | [M] ACTIVE; [M] 2026-07-20 IN [M] 9.515M from Bitvavo [6] |
| [M] 30 | `0xf510Dc673c5E4A8c274A98c758FE33Fc4838Be79` | Unidentified | [M] ACTIVE; [M] 2026-07-27 OUT [M] 100.094 to Binance [36] |
| [M] 42 | `0x99C9fc46f92E8a1c0deC1b1747d010903E884bE1` | Optimism: Gateway; Layer 2; Optimism | [M] ACTIVE; [M] 2026-08-06 IN [M] 124.884 [37] |
| [M] 43 | `0xE4F02AcCC88A3000f11aFeC71C04896127a3aeB5` | Proxy_e4f0_aeb5; Smart Account by Safe | [M] ACTIVE; [M] 2026-08-10 OUT [M] 39,225.707 to GPv2 [38] |
| [M] 45 | `0x8370a7fc08190B3233a5694b042529E75F2252Eb` | Unidentified | [M] ACTIVE; [M] 2026-06-04 OUT [M] 31 to Coinbase [39] |
| [M] 51 | `0x6D6CC65E2060D0A280FCd47b6c22Ec5636797FEc` | ERC1967Proxy / Vault | [M] DORMANT-90D; last [M] 2025-11-20 IN [M] 4.933M [16] |
| [M] 52 | `0x667413B859CA5DF5Da0705c48DCa7632d44409D5` | Unidentified | [M] DORMANT-90D; last [M] 2026-03-26 IN [M] 1.200M from Coinbase [14] |
| [M] 53 | `0x8CB5416edBce99AA1cAf3e16b594F97272E7b500` | VestSplitter | [M] ACTIVE; [M] 2026-08-08 OUT [M] 592.707 [13] |
| [M] 55 | `0xC882b111A75C0c657fC507C04FbFcD2cC984F071` | Gate.io: Deposit Address | [M] ACTIVE; [M] 2026-07-18 IN [M] 4.854M, Gate internal [40] |
| [M] 71 | `0x9d38093CbCfAB5EbA3983b54b43292bc14e82e84` | Unidentified | [M] ACTIVE; [M] 2026-07-23 OUT [M] 110.000M to 0x8aeF392ed1D608045609aE5586a23fE8f609469c [7] |
| [M] 72 | `0x845030307099dd389Ffe72481D0639F2cf780624` | Unidentified | [M] ACTIVE; [M] 2026-05-24 IN [M] 812,439.837 from Binance [8] |
| [M] 73 | `0xf44a3Ff846057732AFc26ef9b25a0a747566c790` | Unidentified | [M] ACTIVE; [M] 2026-07-21 IN [M] 3,895.058 [11] |
| [M] 74 | `0xa3F74537F048B893D726C173CB322Fd21A28b18A` | WalletSimple / Bitstamp 59 | [M] DORMANT-90D; last [M] 2026-05-11 OUT [M] 988,535, Bitstamp internal [15] |
| [M] 75 | `0xedC6BacdC1e29D7c5FA6f6ECA6FDD447B9C487c9` | Bitvavo: Cold 1 | [M] DORMANT-90D; last [M] 2026-01-04 OUT [M] 40,000, Bitvavo internal [9] |

The observation is [M] **14 active** and [M] **4 dormant-90D** rows among the [M] **18** successfully retrieved feeds. The mechanism behind several large events is custody movement rather than liquidation: Binance and Gate examples are internally tagged, while the Bitvavo and Binance withdrawals point away from exchanges. The rank-[M] **71** [M] **110M** external transfer and rank-[M] **43** GPv2 routing are the two sampled events that most need downstream tracing before a mean-reversion entry [7][38].

Dormancy is deliberately not assigned to the [P] **82** unavailable feeds. Doing so would transform missing telemetry into a false sell-pressure conclusion.

## Trader Verdict: Wallets And Conditions To Watch

| Priority | Wallet/cluster | Why it matters | One-hour action rule |
|---:|---|---|---|
| [M] 2 | `0x5a52E96BAcdaBb82fd05763E25335261B270Efcb` | Binance 28; Binance: Hot Wallet; HOT WALLET; Exchange; Binance | [M] **172.044M CRV** in the largest tagged Binance wallet; [M] **67.022M** recent internal inflow [2][12] | Alert on *external* inflows, then require spot-volume confirmation; ignore clearly internal shuffles. |
| [M] 71 | `0x9d38093CbCfAB5EbA3983b54b43292bc14e82e84` | Unidentified | [M] **110.000M** external outflow on [M] **2026-07-23** [7] | Trace `0x8aeF392ed1D608045609aE5586a23fE8f609469c`; suspend fading if it reaches an exchange. |
| [M] 25 | `0x3A3488940069c59a412F8DEF76772C402596D4c2` | Unidentified | [M] **9.515M** withdrawal from Bitvavo on [M] **2026-07-20** [6] | Treat as possible accumulation/custody until a redeposit or sale path appears. |
| [M] 30 | `0xf510Dc673c5E4A8c274A98c758FE33Fc4838Be79` | Unidentified | Known [M] **2023** OTC buyer wallet; recent Binance deposit [26][36] | Watch deposit size relative to wallet balance and venue liquidity, not the historical label alone. |
| [M] 43 | `0xE4F02AcCC88A3000f11aFeC71C04896127a3aeB5` | Proxy_e4f0_aeb5; Smart Account by Safe | [M] **39,225.707 CRV** routed to GPv2 on [M] **2026-08-10** [38] | Check whether the route executed as a sale before entering against the move. |
| [M] 1 | `0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2` | Curve.fi; Voting Escrow; Vyper_contract | [M] **850.910M** locked underlying [2] | Do not treat routine deposits as sell pressure; watch wrapper discounts and large expiry/unlock clusters instead. |
| [M] 19 | `0xafca625321Df8D6A068bDD8F1585d489D2acF11b` | LLAMMA-crvUSDAMM | LLAMMA/crvUSD contract; active transfer feed [10] | Avoid blind mean reversion during CRV-collateral liquidation cascades. |
| [M] **8** | Binance/OKX/Kraken and other exchange clusters | [M] **21.315%** tagged top-[M] **100** custody | Trigger only on externally sourced deposits plus price/volume response; an address-to-address venue reshuffle is noise. |

### Practical decision rule

1. **Pre-trade filter:** reject the setup if a monitored external wallet has deposited a size that is large relative to current one-hour venue volume, if CRV-collateral liquidations are active, or if cvxCRV/yCRV discounts are widening sharply.
2. **Confirmation:** require the impulsive move to stop making new highs/lows and exchange volume to decelerate. A wallet transfer alone is not execution evidence.
3. **Risk:** the [M] **35.324%** escrow balance is structurally less liquid, but [M] **21.315%** in tagged exchange custody and [M] **22.466%** in top-[M] **10** addresses excluding escrow still support gap and continuation risk.
4. **Invalidation:** if the destination chain resolves to Binance, OKX, Coinbase, Kraken, a DEX aggregator, or a liquidation contract and selling continues, do not average into the move.
5. **Data discipline:** [P] unavailable wallet feeds must never be scored as dormant. Refresh labels, balances, and downstream hops before automating alerts.

For a small trade, concentration is less a reason to avoid CRV entirely than a reason to condition the edge. Mean reversion is most credible after internal exchange reshuffles, bridge moves, or absorbed withdrawals; it is least credible during external whale deposits, collateral liquidations, and wrapper-confidence shocks. This is market-structure analysis, not a guarantee or personalized financial advice.

## Synthesis

| Dimension | Direct whales/exchanges | veCRV aggregators | Pools/bridges | Historical institutions |
|---|---|---|---|---|
| Mechanism | Transferable CRV can reach order books quickly | Underlying CRV is locked; wrappers and votes transmit pressure indirectly | Inventory represents users, LPs, swaps, or bridged claims | Old purchases identify actors but not current exposure |
| Scope | [M] **21.315%** tagged exchange custody; additional unidentified whales | [M] **35.324%** inside core escrow; controller split [P] | Multiple top-[M] **100** addresses | [M] **72M** sold to [M] **15** entities in the documented [M] **2023** round |
| Main risk | External deposits and forced selling | Wrapper discounts, vote incentives, lock-demand changes | Misreading operational transfers as whale intent | Treating expired lockups and old buyers as current holders |
| Time horizon | Minutes to days | Gauge cycles and lock horizons | Transaction to bridge/settlement horizon | Event-driven only after a current wallet is re-established |
| Evidence quality | High for addresses/balances; lower for beneficial owner | High for contracts/mechanics; [P] current controller amounts | High for contract labels; lower for end-user intent | High for historical transaction, low for current status |

The non-obvious tension is that CRV is simultaneously more concentrated and less immediately sellable than the headline ranking implies. The largest address is the escrow, while much of the next layer is exchange custody, bridges, and DeFi contracts. That makes raw top-holder ratios poor short-horizon predictors but makes *classified flows* unusually valuable.

The second tension is governance versus liquidity. Convex and Yearn can concentrate voting influence while permanently locking underlying CRV; this can reduce spot float even as transferable wrapper discounts transmit stress. The small trader should therefore combine two maps: the direct Ethereum transfer graph for immediate order-flow risk, and the wrapper/vote graph for slower changes in emission incentives and confidence [28][17][21].

The holistic conclusion is operational: watch Binance clusters, rank [M] **71** and its destination, the identified OTC wallet at rank [M] **30**, GPv2 routes, LLAMMA liquidation flow, and cvxCRV/yCRV market discounts. Do not trade from an unlabeled balance, an internal exchange transfer, or a stale Curve Wars leaderboard alone.

## References

1. [
	Curve DAO Token (CRV) | ERC-20 | Address: 0xD533a949...bA034cd52 | Etherscan
](http://etherscan.io/token/0xD533a949740bb3306d119CC777fa900bA034cd52)
2. *eth.blockscout.com*. https://eth.blockscout.com/api/v2/tokens/0xD533a949740bb3306d119CC777fa900bA034cd52/holders
3. *eth.blockscout.com*. https://eth.blockscout.com/api/v2/tokens/0xD533a949740bb3306d119CC777fa900bA034cd52
4. *eth.blockscout.com*. https://eth.blockscout.com/api/v2/tokens/0xD533a949740bb3306d119CC777fa900bA034cd52/holders?value=5162563336938548014071400&address_hash=0xa9d1e08c7793af67e9d92fe308d5697fb81d3e43&items_count=50
5. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x841ed663F2636863D40be4EE76243377dff13a34/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
6. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x3A3488940069c59a412F8DEF76772C402596D4c2/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
7. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x9d38093CbCfAB5EbA3983b54b43292bc14e82e84/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
8. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x845030307099dd389Ffe72481D0639F2cf780624/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
9. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0xedC6BacdC1e29D7c5FA6f6ECA6FDD447B9C487c9/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
10. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0xafca625321Df8D6A068bDD8F1585d489D2acF11b/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
11. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0xf44a3Ff846057732AFc26ef9b25a0a747566c790/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
12. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x5a52E96BAcdaBb82fd05763E25335261B270Efcb/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
13. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x8CB5416edBce99AA1cAf3e16b594F97272E7b500/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
14. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x667413B859CA5DF5Da0705c48DCa7632d44409D5/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
15. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0xa3F74537F048B893D726C173CB322Fd21A28b18A/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
16. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x6D6CC65E2060D0A280FCd47b6c22Ec5636797FEc/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
17. *Convex*. http://convexfinance.com/
18. *CRV falls below $0.40 as tokens bought from founder sent temporarily to Binance*. https://www.theblock.co/post/250745/crv-fell-below-40-cents-as-otc-tokens-bought-from-founder-sent-to-binance
19. *Wintermute*. https://www.wintermute.com/
20. *CRV | Curve Knowledge Hub*. https://docs.curve.finance/user/curve-tokens/crv
21. *yCRV Overview | Yearn Docs*. https://docs.yearn.fi/getting-started/products/ylockers/ycrv/overview
22. *Framework Ventures*. https://framework.ventures/
23. *VeCRV top 10 | Dune*. https://dune.com/queries/470016
24. *Curve founder Michael Egorov sells more CRV to DCFGod and others*. https://www.theblock.co/post/242516/curve-founder-michael-egorov-sells-more-crv-to-dcfgod-and-others
25. *Treasury – Stake DAO Docs*. http://docs.stakedao.org/treasury
26. *Michael Egorov has so far sold 72 million CRV tokens in OTC deals | The Block*. https://www.theblock.co/news/business/2023-08-03-michael-egorov-has-so-far-sold-72-million-crv-tokens-in-otc-deals-243056
27. *ParaFi | Blockchain and Digital Asset Investment Firm*. https://parafi.com/
28. *Contract Addresses*. http://docs.convexfinance.com/convexfinance/faq/contract-addresses
29. *The distribution and exercise of tokenised voting rights*. https://www.sciencedirect.com/science/article/pii/S0160791X23000568
30. *Mitigating Voting Power Concentration in DAOs - arXiv*. https://arxiv.org/html/2510.05830v2
31. *PARAFI DIGITAL OPPORTUNITIES LP v. EGOROV (2025) | FindLaw*. http://caselaw.findlaw.com/court/ca-court-of-appeal/116853533.html
32. *Ethereum address details for 0xF147b8125d2ef93FB6965Db97D6746952a133934 | Blockscout*. https://eth.blockscout.com/address/0xF147b8125d2ef93FB6965Db97D6746952a133934
33. *Ethereum address details for 0x989AEb4d175e16225E39E87d0D97A3360524AD80 | Blockscout*. https://eth.blockscout.com/address/0x989AEb4d175e16225E39E87d0D97A3360524AD80
34. *Ethereum address details for 0x52f541764E6e90eeBc5c21Ff570De0e2D63766B6 | Blockscout*. https://eth.blockscout.com/address/0x52f541764E6e90eeBc5c21Ff570De0e2D63766B6
35. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x5f3b5DfEb7B28CDbD7FAba78963EE202a494e2A2/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
36. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0xf510Dc673c5E4A8c274A98c758FE33Fc4838Be79/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
37. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x99C9fc46f92E8a1c0deC1b1747d010903E884bE1/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
38. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0xE4F02AcCC88A3000f11aFeC71C04896127a3aeB5/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
39. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0x8370a7fc08190B3233a5694b042529E75F2252Eb/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
40. *Token Transfers*. https://eth.blockscout.com/api/v2/addresses/0xC882b111A75C0c657fC507C04FbFcD2cC984F071/token-transfers?type=ERC-20&token=0xD533a949740bb3306d119CC777fa900bA034cd52
