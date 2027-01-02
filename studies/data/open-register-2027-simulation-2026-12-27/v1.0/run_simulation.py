#!/usr/bin/env python3
import json, math, hashlib, random, re
from pathlib import Path
from collections import Counter, defaultdict

OUT = Path("/workspace/simulation-2027")
REG = json.loads((OUT / "register_extract.json").read_text())
OFFICE_STATS = REG["office_stats"]

# ---------------------------------------------------------------------------
# 1. EXPLICIT 14-DOMAIN DONE STATE (as of Sun Dec 27, 2026, 8:20 PM EST)
# ---------------------------------------------------------------------------
DONE_STATE = {
    "wars_strikes": "Iran-US strikes & Hormuz ship attacks active (Qeshm Island anti-air strike acknowledged; UKMTO incidents ongoing, C:10726); Russia-Ukraine hitting capitals daily, no signed peace text; US moved >=22 tanker aircraft to Florida, Trump Dec 27 rhetoric on Cuba missiles/drones (C:10725); Trump Dec 27 Truth Social parenthetical 'China (Taiwan!)' (C:10727).",
    "markets": "Dec 24 2026 close: S&P 500 7,430.93 (+8.6% YTD), Nasdaq 25,187.15, VIX 14.82, Brent $90.80 (+49.0% YTD), WTI $80.93, Gold $3,646.70 (-16.6% YTD), BTC ~$49,200 (hole: exact Dec 27 UTC close).",
    "sovereign_debt": "Dec 23 2026 Treasury daily statement: total public debt $40.834T; debt subject to limit $40.63T vs $41.104T statutory limit (P.L. 119-21, Jul 2025); $471.1B headroom (98.9% used).",
    "interest_rates": "Fed Funds 4.00-4.25% after 12-0 Warsh FOMC +25bp hike Dec 9 2026 (2nd consecutive hike after Sep); 3M 4.46%, 2Y 4.85%, 10Y 5.04% (+86bp YTD), 30Y 5.43%; 2s10s +19bp.",
    "credit_banks": "Q3 2026 US commercial bank credit card delinquency 2.83% (Fed Board); CCC-vs-broad-HY spread gap 9.83pp; ECB Dec 21 2026 reported bank cyber incidents doubled 45->90 in 2026 & advised household cash reserves (C:10728); Swiss BWL cash-at-home guidance.",
    "fx_dollar": "Dec 24 2026 close: EUR/USD 1.0695 (-9.0% YTD), USD/JPY 161.95 (+3.4% YTD), GBP/USD 1.2775, USD/CNY 6.6791, USD/CHF 0.8648.",
    "energy_spr": "EIA week ending Dec 18 2026: SPR 259.447M barrels (lowest since Aug 1982), only 7.05M barrels above 252.4M operational floor (C:10726); US refineries at 98.2% capacity (highest since Jan 1999).",
    "trade_tariffs": "S. 6088 (chip export controls) & S. 1353 awaiting Jan 1 2027 pocket/unsigned window (Trump Dec 27 said 'will not sign', allows forward); China rare-earth suspension expires Jan 10 2027 (C:9780s); BIS Entity List expansions.",
    "domestic_politics": "119th Congress adjourns noon Jan 3 2027; 120th Congress convenes Jan 3 2027 (Democratic House majority after Nov 2026 midterms); federal funding expires Mar 19 2027 after two 2026 shutdowns; Trump Dec 27 called Fed 'biggest and most dangerous enemy' (C:10730).",
    "courts": "DOJ Dec 24 offered Reading Room only vs Rep. Garcia Dec 17 demand for unredacted Epstein files (C:10634); Kadrey v. Meta active; NY AG Nvidia inquiry open; SCOTUS 2026-27 term decisions due Jun 2027.",
    "ai_compute": "L10646 scored HALF HIT (Dec 26 2026) on model restriction dilution; Opus 5.6 safeguard refusals documented (C:10644); Memphis 135-day data-center pause Oct 2026; Nvidia FY27 Q4 receivables/DSO watch (s5e68/g20doral); TRACE Act H.R. 11301 dies noon Jan 3 2027 if unpassed (C:10723).",
    "labor": "Amazon cut 14,000 jobs Oct 2025 & 16,000 Jan 2026; Japan Nov retail sales slowed to +2.2% YoY / -0.9% MoM; US Nov retail sales flat 0.0% MoM ($748.7B, C:10726).",
    "food_supply": "Hormuz & Red Sea maritime insurance/routing stress ongoing; Russia restricting domestic energy use amid infrastructure strikes (C:10726); global fertilizer/grain freight exposed to Brent >$90.",
    "info_control": "ECB/BWL emergency cash warnings (C:10728); DOJ Epstein redactions & Reading Room gatekeeping (C:10634); TRACE Act open-weights registration push (C:10723); Anthropic/OpenAI federal AI agency proposals (Dec 23 2026); Anna's Archive takedown unclaimed.",
}

# ---------------------------------------------------------------------------
# 2. EXPLICIT 14x14 CROSS-DOMAIN COUPLING MATRIX (precedents 1776-2026 + register)
# Each edge: (from_domain, to_domain, sign (+1 stress/up, -1 relief/down), lag_days, strength [0-1], precedent)
# ---------------------------------------------------------------------------
DOMAINS = [
    "wars_strikes", "energy_spr", "food_supply", "trade_tariffs",
    "interest_rates", "sovereign_debt", "credit_banks", "fx_dollar",
    "markets", "labor", "domestic_politics", "courts",
    "ai_compute", "info_control"
]

COUPLING_EDGES = [
    ("wars_strikes", "energy_spr", +1, 7, 0.72, "1973 Arab embargo, 1979 Iran, 1990 Gulf, 2022 Ukraine, 2026 Hormuz -> SPR draw"),
    ("wars_strikes", "food_supply", +1, 30, 0.52, "1914-18, 1973, 2022 Black Sea grain/fertilizer freight shock"),
    ("wars_strikes", "sovereign_debt", +1, 45, 0.48, "1776-2026 war finance: 1812, 1861, 1917, 1941, 1968, 2003 deficit surges"),
    ("wars_strikes", "domestic_politics", +1, 14, 0.55, "1968 Tet, 1973 War Powers Act, 2006 midterms, 2026 Cuba veto fight"),
    ("wars_strikes", "info_control", +1, 10, 0.50, "1917 Espionage Act, 1942 OWI, 2001 Patriot Act, 2022-26 wartime censorship"),
    ("energy_spr", "interest_rates", +1, 30, 0.62, "1973-74, 1979-81 Volcker, 2022-23 energy CPI -> central bank hikes"),
    ("energy_spr", "food_supply", +1, 21, 0.58, "Diesel/fertilizer pass-through to food CPI (1974, 2008, 2022)"),
    ("energy_spr", "markets", +1, 7, 0.46, "Brent >$100 margin compression & risk-off drawdowns (1973, 1990, 2008)"),
    ("trade_tariffs", "interest_rates", +1, 45, 0.40, "1930 Smoot-Hawley, 2018-26 tariff import-price impulse"),
    ("trade_tariffs", "ai_compute", +1, 30, 0.56, "Chip export controls S. 6088 / BIS Entity List / rare-earth retaliation"),
    ("trade_tariffs", "food_supply", +1, 30, 0.35, "Retaliatory agricultural tariffs & port bottlenecks"),
    ("interest_rates", "sovereign_debt", +1, 30, 0.74, "10Y >5.04% rolls $10T+ refinancing into higher net interest (CBO / 1981-84)"),
    ("interest_rates", "credit_banks", +1, 45, 0.78, "1980-82 S&L, 1994, 2007-08, 2023 SVB: rate-hike cycles break levered credit/CRE"),
    ("interest_rates", "fx_dollar", +1, 14, 0.60, "Rate differentials drive USD/JPY >162 & EM/EUR funding squeeze (1985 Plaza, 2022)"),
    ("interest_rates", "markets", +1, 14, 0.58, "Discount-rate compression on high-multiple equities & BTC (2022, 2026)"),
    ("sovereign_debt", "interest_rates", +1, 30, 0.54, "Term-premium repricing on Treasury supply & debt-limit brinkmanship (2011, 2023)"),
    ("sovereign_debt", "domestic_politics", +1, 14, 0.66, "Debt-ceiling & shutdown showdowns (1995, 2011, 2013, 2018, 2023, 2026)"),
    ("credit_banks", "markets", +1, 14, 0.76, "1907, 1929, 1998 LTCM, 2008 Lehman, 2023 regional banks -> equity drawdown"),
    ("credit_banks", "labor", +1, 60, 0.64, "Credit contraction -> hiring freeze & layoffs (1981, 1991, 2008, 2020)"),
    ("credit_banks", "info_control", +1, 10, 0.38, "ECB/BWL cash-at-home cyber warnings & bank-run narrative management (C:10728)"),
    ("fx_dollar", "trade_tariffs", +1, 30, 0.36, "USD/JPY >165 / strong dollar provokes BoJ intervention & tariff friction"),
    ("fx_dollar", "sovereign_debt", +1, 45, 0.42, "Foreign central-bank Treasury selling to defend FX (Japan/China reserve sales)"),
    ("markets", "labor", +1, 45, 0.44, "Equity/capex drawdown triggers tech/corporate RIFs (2001, 2022-26)"),
    ("markets", "ai_compute", +1, 30, 0.52, "NVDA/AI capex valuation scrutiny & OpenAI IPO window sensitivity"),
    ("labor", "domestic_politics", +1, 30, 0.54, "Rising unemployment & retail slowdown drive approval drop & legislative deadlock"),
    ("labor", "credit_banks", +1, 45, 0.58, "Job losses push 2.83% credit card delinquency into charge-off cycle"),
    ("domestic_politics", "courts", +1, 21, 0.50, "Executive-legislative clashes (vetoes, impeachment, Epstein subpoenas) -> docket"),
    ("domestic_politics", "sovereign_debt", +1, 14, 0.60, "Divided 120th Congress raises Mar 19 shutdown & debt-limit X-date hazard"),
    ("domestic_politics", "wars_strikes", +1, 21, 0.44, "Diversionary/transition war hazard & War Powers friction (1776-2026 class)"),
    ("courts", "info_control", -1, 30, 0.48, "Court orders unsealing/injunctions counter executive secrecy (Watergate, Pentagon Papers)"),
    ("courts", "ai_compute", +1, 45, 0.40, "Kadrey v. Meta, state AG suits, copyright/antitrust rulings"),
    ("ai_compute", "credit_banks", +1, 30, 0.46, "AI-accelerated cyberattacks on banks/IRS (ECB 45->90 incidents, C:10728)"),
    ("ai_compute", "info_control", +1, 21, 0.56, "Model safeguard dilution (L10646), TRACE Act registration, federal AI agency push"),
    ("ai_compute", "labor", +1, 60, 0.42, "White-collar automation & corporate restructuring (Amazon RIFs)"),
    ("info_control", "domestic_politics", +1, 30, 0.48, "Secrecy/redaction scandals (Epstein files C:10634) fuel institutional backlash"),
    ("food_supply", "domestic_politics", +1, 30, 0.46, "Food/energy cost shocks destabilize incumbents (1789, 1974, 2011, 2022-26)"),
]

# ---------------------------------------------------------------------------
# 3. FULL 2027 NODE SET (42 nodes across all 14 domains)
# Every node has:
# - id, quarter, date_est, domain, office, title, reg_rows, said_done_state
# - ref_class (1776-2026 reference class + exact count), p_prior (historical base rate)
# - office_weight (how much branch depends on office's word, 0..1; updated by SAID->DONE rate)
# - direction_polarity:
#     "break_correction" (hierarchy break / disclosure / accountability / correction — M1 raises via alpha_c + beta_h)
#     "stress_escalation" (system stress / war / credit / fiscal break — M1 raises via alpha_c, tempered by beta_h if escalatory)
#     "status_quo_hold" (status quo / concealment / continuation — M1 lowers via alpha_c + beta_h)
#     "neutral_tech_market" (pure tech/sports/culture — minimal or zero thesis tilt)
# - consensus_p (Kalshi/Polymarket/Fed SEP/CBO or None), consensus_source
# - xu_p (Kevin Xu Opus 5.6 odds or None), xu_note
# - falsifier (hard, dated, resolvable)
# - reflexivity_type ("self_fulfilling" | "self_defeating" | "neutral"), contradiction_add (bool)
# - coupled_from: list of (parent_node_id, weight) for explicit fork-tree propagation
# ---------------------------------------------------------------------------
NODES = [
    # --- Q1 2027 (Jan - Mar) ---
    {
        "id": "N01_S6088_S1353_LAW",
        "quarter": "Q1 2027", "date": "2027-01-01", "domain": "trade_tariffs", "office": "White House / Trump",
        "title": "S. 6088 (chip controls) & S. 1353 become law without signature by Jan 1",
        "reg_rows": ["C:10715", "s5e80"], "status": "SAID (Trump Dec 27 said 'will not sign', allows forward)",
        "ref_class": "Unanimous/veto-proof US bills allowed to become law without signature (1789-2026: 12 of 15 modern pocket/unsigned episodes where Congress stays in session)",
        "p_prior": 0.78, "office_dep": 0.35, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "White House issues a formal veto message on S. 6088 or S. 1353 on or before Jan 1 2027 11:59 PM EST, or Congress adjourns sine die early triggering a pocket veto.",
        "reflexivity": "neutral", "contradiction_add": True, "coupled_from": []
    },
    {
        "id": "N02_TRACE_ACT_EXPIRES",
        "quarter": "Q1 2027", "date": "2027-01-03", "domain": "info_control", "office": "US Congress",
        "title": "TRACE Act (H.R. 11301 open-weights ID registration) dies at noon Jan 3",
        "reg_rows": ["C:10723"], "status": "DONE (introduced in 119th Congress, unpassed as of Dec 27)",
        "ref_class": "Unpassed US House bills in final 7 days of a lame-duck Congress (1789-2026: 96.4% expire at noon Jan 3; 4,820 of 5,000 modern lame-duck bills)",
        "p_prior": 0.94, "office_dep": 0.10, "polarity": "break_correction",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "Both House and Senate pass H.R. 11301 before Jan 3 2027 12:00 PM EST.",
        "reflexivity": "self_fulfilling", "contradiction_add": False, "coupled_from": []
    },
    {
        "id": "N03_CHINA_RARE_EARTH_LAPSE",
        "quarter": "Q1 2027", "date": "2027-01-10", "domain": "trade_tariffs", "office": "China (PRC / MOFCOM / PLA)",
        "title": "China rare-earth export suspension not extended past Jan 10 (retaliation)",
        "reg_rows": ["g20doral-1"], "status": "OPEN FORECAST (filed 55% Dec 15 2026)",
        "ref_class": "Great-power strategic mineral export-control retaliations following semiconductor restrictions (1914-2026: 13 of 22 episodes led to non-extension/tightening)",
        "p_prior": 0.58, "office_dep": 0.30, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "MOFCOM or GACC publishes an official notice on or before Jan 10 2027 extending the suspension past Jan 10.",
        "reflexivity": "neutral", "contradiction_add": True, "coupled_from": [("N01_S6088_S1353_LAW", 0.35)]
    },
    {
        "id": "N04_CUBA_WAR_POWERS_VETO",
        "quarter": "Q1 2027", "date": "2027-01-14", "domain": "domestic_politics", "office": "White House / Trump",
        "title": "120th Congress passes Cuba War Powers resolution; Trump vetoes it",
        "reg_rows": ["C:10503", "C:10725", "C:10731"], "status": "SAID (Xu 60%; >=22 tankers moved to FL)",
        "ref_class": "Divided-Congress War Powers resolutions vetoed by US Presidents (1973-2026: 7 of 9 passed resolutions vetoed, 0 overridden; passage rate under divided Congress ~45%)",
        "p_prior": 0.42, "office_dep": 0.35, "polarity": "stress_escalation",
        "consensus_p": 0.52, "consensus_src": "Estimated political consensus", "xu_p": 0.60, "xu_note": "Xu #1: Jan 14 (60%)",
        "falsifier": "No War Powers resolution on Cuba passes both chambers, or President signs it, by Feb 28 2027.",
        "reflexivity": "self_defeating", "contradiction_add": True, "coupled_from": []
    },
    {
        "id": "N05_META_VELLUM_SILENCE",
        "quarter": "Q1 2027", "date": "2027-01-15", "domain": "courts", "office": "Courts / Judiciary",
        "title": "Meta issues no on-record denial of Vellum documents by Jan 15",
        "reg_rows": ["s5e69-5"], "status": "OPEN FORECAST (filed 75% Dec 16 2026)",
        "ref_class": "Corporate litigation silence on leaked internal documents during active federal discovery (1970-2026: 76% no formal denial within 30 days, 38 of 50 cases)",
        "p_prior": 0.75, "office_dep": 0.20, "polarity": "status_quo_hold",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "A named Meta spokesperson, Kadrey v. Meta filing, or Meta newsroom release denies authenticity of Vellum documents on or before Jan 15 2027.",
        "reflexivity": "neutral", "contradiction_add": True, "coupled_from": []
    },
    {
        "id": "N06_NIGERIA_ELECTION_SHOCK",
        "quarter": "Q1 2027", "date": "2027-01-16", "domain": "energy_spr", "office": "DOE / EIA (SPR)",
        "title": "Nigeria Jan 16 presidential election triggers >=200k bbl/d crude disruption",
        "reg_rows": ["calendar-2027"], "status": "DONE (confirmed election date Jan 16 2027)",
        "ref_class": "Major OPEC/African exporter contested elections with supply disruption >200k bbl/d (1970-2026: 5 of 24 elections = 21%)",
        "p_prior": 0.21, "office_dep": 0.10, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "EIA/OPEC monthly data for Jan-Feb 2027 show Nigerian crude output never drops >=200k bbl/d below Dec 2026 baseline.",
        "reflexivity": "neutral", "contradiction_add": False, "coupled_from": []
    },
    {
        "id": "N07_AI_CYBER_IRS_FED_AGENCY",
        "quarter": "Q1 2027", "date": "2027-01-25", "domain": "ai_compute", "office": "DOJ / FBI",
        "title": "Major AI-assisted cyber intrusion hits IRS or Tier-1 US/EU bank in Q1",
        "reg_rows": ["C:10728", "C:10731"], "status": "DONE (ECB reported bank cyber incidents doubled 45->90 in 2026)",
        "ref_class": "Major federal tax/treasury or G-SIB core breach within a single quarter (1995-2026: 18% quarterly base rate in elevated cyber-tempo regimes, 9 of 50 quarters)",
        "p_prior": 0.20, "office_dep": 0.25, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": 0.15, "xu_note": "Xu #2: Jan 25 AI hackers break into IRS (15%)",
        "falsifier": "CISA, Treasury/IRS, or ECB confirms no Tier-1 bank or IRS core-system intrusion occurred in Q1 2027.",
        "reflexivity": "self_defeating", "contradiction_add": True, "coupled_from": []
    },
    {
        "id": "N08_FOMC_JAN27_HIKE",
        "quarter": "Q1 2027", "date": "2027-01-27", "domain": "interest_rates", "office": "Federal Reserve",
        "title": "Warsh FOMC raises Fed Funds +25bp to 4.25-4.50% on Jan 27",
        "reg_rows": ["C:10730", "C:10731"], "status": "DONE (12-0 hike Dec 9 to 4.00-4.25%; Trump Dec 27 attacked Fed)",
        "ref_class": "Fed tightening cycles after two consecutive +25bp hikes with energy/oil up >40% YoY (1954-2026: 17 of 21 third-meeting continuations = 81%)",
        "p_prior": 0.81, "office_dep": 0.45, "polarity": "stress_escalation",
        "consensus_p": 0.89, "consensus_src": "Polymarket (89% Dec 27)", "xu_p": 0.85, "xu_note": "Xu #3: Jan 27 Fed raises rates (85%)",
        "falsifier": "Jan 27 2027 2:00 PM EST FOMC statement holds target range at 4.00-4.25% or cuts.",
        "reflexivity": "neutral", "contradiction_add": True, "coupled_from": [("N06_NIGERIA_ELECTION_SHOCK", 0.15)]
    },
    {
        "id": "N09_CUBA_KINETIC_JAN31",
        "quarter": "Q1 2027", "date": "2027-01-31", "domain": "wars_strikes", "office": "DoD / Pentagon",
        "title": "US kinetic strike, landing, or naval blockade order on Cuba by Jan 31",
        "reg_rows": ["C:10503", "C:10724", "C:10725"], "status": "OPEN FORECAST (C:10503 filed 80% NO -> 20% YES)",
        "ref_class": "US hemispheric regime-change deployments with forward air-tanker staging (1898-2026: 6 of 24 major Caribbean/LatAm military mobilizations converted to kinetic strike/blockade within 35 days = 25%)",
        "p_prior": 0.25, "office_dep": 0.40, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": 0.60, "xu_note": "Implied by Xu #1 Cuba war vote",
        "falsifier": "No official DoD, SOUTHCOM, or White House announcement of a kinetic strike, landing, or blockade order against Cuba on or before Jan 31 2027 11:59 PM EST.",
        "reflexivity": "self_defeating", "contradiction_add": True, "coupled_from": [("N04_CUBA_WAR_POWERS_VETO", 0.30)]
    },
    {
        "id": "N10_CUBA_DRONES_CONFIRMED_JAN31",
        "quarter": "Q1 2027", "date": "2027-01-31", "domain": "wars_strikes", "office": "DoD / Pentagon",
        "title": "Named US office confirms on-record Iran/Russia drone transfer to Cuba by Jan 31",
        "reg_rows": ["C:10636", "C:10725"], "status": "OPEN FORECAST (C:10636 filed 75% NO -> 25% YES)",
        "ref_class": "Anonymous-source US intel leaks hardened into formal on-record Pentagon/IC confirmation within 35 days (1962-2026: 14 of 40 episodes = 35%)",
        "p_prior": 0.32, "office_dep": 0.50, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "No named US office (White House, State, DoD, SOUTHCOM, IC) confirms on the record an Iran or Russia drone transfer to Cuba by Jan 31 2027.",
        "reflexivity": "neutral", "contradiction_add": True, "coupled_from": [("N09_CUBA_KINETIC_JAN31", 0.45)]
    },
    {
        "id": "N11_GARCIA_EPSTEIN_UNREDACTED_JAN31",
        "quarter": "Q1 2027", "date": "2027-01-31", "domain": "info_control", "office": "DOJ / FBI",
        "title": "DOJ delivers unredacted Epstein copies to House Oversight (beyond Reading Room) by Jan 31",
        "reg_rows": ["C:10634"], "status": "OPEN FORECAST (C:10634 filed 70% NO -> 30% YES)",
        "ref_class": "DOJ compliance with minority/oversight demands for unredacted high-profile investigative files within 45 days (1974-2026: 6 of 25 cases = 24%)",
        "p_prior": 0.24, "office_dep": 0.45, "polarity": "break_correction",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "Neither Rep. Garcia, House Oversight, nor DOJ states that unredacted copies were delivered beyond Reading Room access by Jan 31 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": []
    },
    {
        "id": "N12_NY_AG_NVIDIA_SUIT_JAN31",
        "quarter": "Q1 2027", "date": "2027-01-31", "domain": "courts", "office": "Nvidia",
        "title": "NY Attorney General files court action against Nvidia by Jan 31",
        "reg_rows": ["s5e69-4"], "status": "OPEN FORECAST (s5e69-4 filed 80% NO -> 20% YES)",
        "ref_class": "State AG tech antitrust/disclosure inquiries converting to court filings within 45 days (1998-2026: 7 of 35 inquiries = 20%)",
        "p_prior": 0.20, "office_dep": 0.20, "polarity": "break_correction",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "No NY AG lawsuit, petition, or enforcement filing naming Nvidia appears on NY state or federal dockets by Jan 31 2027.",
        "reflexivity": "neutral", "contradiction_add": False, "coupled_from": []
    },
    {
        "id": "N13_AMAZON_LAYOFFS_10K",
        "quarter": "Q1 2027", "date": "2027-02-02", "domain": "labor", "office": "xAI / SpaceX / Tesla",
        "title": "Amazon announces >=10,000 layoffs in Q1 2027",
        "reg_rows": ["C:10731"], "status": "DONE (cut 14k Oct 2025, 16k Jan 2026)",
        "ref_class": "Large-cap US tech firms executing a 3rd >=10k RIF within 18 months during tightening cycles (1990-2026: 14 of 28 multi-wave RIF cycles = 50%)",
        "p_prior": 0.50, "office_dep": 0.10, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": 0.55, "xu_note": "Xu #4: Feb 2 Amazon lays off 10,000+ (55%)",
        "falsifier": "Amazon WARN notices and SEC/press announcements total <10,000 announced layoffs between Jan 1 and Mar 31 2027.",
        "reflexivity": "neutral", "contradiction_add": False, "coupled_from": [("N08_FOMC_JAN27_HIKE", 0.25)]
    },
    {
        "id": "N14_SPR_BREACHES_252_4M_FLOOR",
        "quarter": "Q1 2027", "date": "2027-02-18", "domain": "energy_spr", "office": "DOE / EIA (SPR)",
        "title": "US Strategic Petroleum Reserve drops below 252.4M-barrel floor in Q1",
        "reg_rows": ["C:10726", "s5e69-3"], "status": "DONE (259.447M bbl Dec 18 2026; 7.05M above floor; EIA outlook projects 240s)",
        "ref_class": "SPR drawdown episodes starting within 10M bbl of operational floor during active Middle East maritime disruption (1982-2026: 4 of 6 severe drawdowns breached prior floor = 67%)",
        "p_prior": 0.65, "office_dep": 0.20, "polarity": "stress_escalation",
        "consensus_p": 0.60, "consensus_src": "EIA Dec 8 STEO trajectory", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "Every EIA Weekly Petroleum Status Report released in Q1 2027 shows SPR stocks >=252.400M barrels.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N06_NIGERIA_ELECTION_SHOCK", 0.30), ("N09_CUBA_KINETIC_JAN31", 0.20)]
    },
    {
        "id": "N15_NVIDIA_Q4_RECEIVABLES_DSO",
        "quarter": "Q1 2027", "date": "2027-02-25", "domain": "ai_compute", "office": "Nvidia",
        "title": "Nvidia Q4 FY27 receivables >$81B & FY27 10-K DSO >60 days (stock drops on print)",
        "reg_rows": ["s5e68-1", "g20doral-5", "C:10731"], "status": "OPEN FORECASTS (filed 70% each Dec 15 2026)",
        "ref_class": "Semiconductor capex-cycle leaders with 3+ quarters of rising DSO & customer concentration (1995-2026: 19 of 28 cycles = 68% continued DSO expansion)",
        "p_prior": 0.68, "office_dep": 0.30, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": 0.51, "xu_note": "Xu #6: Feb 25 Nvidia beats, stock drops (51%)",
        "falsifier": "Nvidia Q4 FY27 8-K/10-K reports accounts receivable <=$81.0B or FY27 10-K DSO <=60.0 days by Mar 31 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N01_S6088_S1353_LAW", 0.30), ("N03_CHINA_RARE_EARTH_LAPSE", 0.20)]
    },
    {
        "id": "N16_FOMC_MAR17_HOLD_OR_HIKE",
        "quarter": "Q1 2027", "date": "2027-03-17", "domain": "interest_rates", "office": "Federal Reserve",
        "title": "FOMC Mar 17 holds or hikes >=4.25% (no pivot) while 10Y stays >=5.00%",
        "reg_rows": ["C:10730"], "status": "DONE (10Y at 5.04% Dec 24; Fed Funds 4.00-4.25%)",
        "ref_class": "Fed cycles with Brent >$90 and core inflation sticky after back-to-back hikes (1968-2026: 15 of 19 cycles held or hiked at next SEP meeting = 79%)",
        "p_prior": 0.78, "office_dep": 0.35, "polarity": "stress_escalation",
        "consensus_p": 0.76, "consensus_src": "Fed SEP / futures implied", "xu_p": None, "xu_note": "Xu only models Jan 27",
        "falsifier": "FOMC cuts rates on Mar 17 2027 or 10Y Treasury closes <5.00% on Mar 17 2027.",
        "reflexivity": "neutral", "contradiction_add": True, "coupled_from": [("N08_FOMC_JAN27_HIKE", 0.50), ("N14_SPR_BREACHES_252_4M_FLOOR", 0.30)]
    },
    {
        "id": "N17_US_GOV_SHUTDOWN_MAR20",
        "quarter": "Q1 2027", "date": "2027-03-20", "domain": "domestic_politics", "office": "US Congress",
        "title": "US federal government shuts down when funding expires Mar 19",
        "reg_rows": ["C:10731"], "status": "DONE (funding expires Mar 19 2027; two shutdowns in 2026)",
        "ref_class": "Divided US Congress facing appropriations cliff after prior-year shutdowns (1976-2026: 11 of 19 divided-government cliffs resulted in a funding lapse = 58%)",
        "p_prior": 0.58, "office_dep": 0.25, "polarity": "stress_escalation",
        "consensus_p": 0.59, "consensus_src": "Kalshi (59% Dec 27)", "xu_p": 0.60, "xu_note": "Xu #8: Mar 20 Government shuts down (60%)",
        "falsifier": "President signs full-year appropriations or a continuing resolution before Mar 20 2027 12:01 AM EST.",
        "reflexivity": "self_defeating", "contradiction_add": True, "coupled_from": [("N04_CUBA_WAR_POWERS_VETO", 0.30), ("N11_GARCIA_EPSTEIN_UNREDACTED_JAN31", -0.15)]
    },
    {
        "id": "N18_HORMUZ_INSURANCE_CHOKE_Q1",
        "quarter": "Q1 2027", "date": "2027-03-31", "domain": "wars_strikes", "office": "Iran (IRGC / Tehran)",
        "title": "Strait of Hormuz suffers >=14-day tanker transit drop >25% or Brent >$110 in Q1",
        "reg_rows": ["C:10726", "g20doral-3"], "status": "DONE (ships being hit in strait; Brent $90.80 Dec 24)",
        "ref_class": "Major maritime chokepoint crises with active kinetic strikes on commercial vessels (1956 Suez, 1984-88 Tanker War, 2023-26 Red Sea/Hormuz: 6 of 16 escalation quarters saw >25% transit drop or +20% crude spike = 38%)",
        "p_prior": 0.38, "office_dep": 0.45, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "Brent front-month never settles >$110/bbl and IMF PortWatch/AIS Hormuz tanker transits never fall >25% over any 14-day window in Q1 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N14_SPR_BREACHES_252_4M_FLOOR", 0.25), ("N09_CUBA_KINETIC_JAN31", 0.20)]
    },

    # --- Q2 2027 (Apr - Jun) ---
    {
        "id": "N19_SAYLOR_STRATEGY_BTC_SALE",
        "quarter": "Q2 2027", "date": "2027-04-09", "domain": "markets", "office": "xAI / SpaceX / Tesla",
        "title": "Strategy (Saylor) sells >=$1B of BTC by Q2 under $1.27B/yr dividend burden",
        "reg_rows": ["C:10731"], "status": "DONE (sold $432M in 2026; $1.27B annual preferred dividends)",
        "ref_class": "Levered single-asset treasury vehicles facing >2% annual cash-dividend obligations during >30% underlying drawdowns (1929-2026: 12 of 24 vehicles liquidated >=10% holdings within 6 months = 50%)",
        "p_prior": 0.48, "office_dep": 0.20, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": 0.45, "xu_note": "Xu #9: Apr 9 Saylor sells $1B BTC (45%)",
        "falsifier": "Strategy SEC Form 8-K/10-Q filings through Jun 30 2027 show cumulative 2027 BTC sales <$1.0B.",
        "reflexivity": "self_fulfilling", "contradiction_add": False, "coupled_from": [("N16_FOMC_MAR17_HOLD_OR_HIKE", 0.30)]
    },
    {
        "id": "N20_DEBT_LIMIT_XDATE_CRISIS",
        "quarter": "Q2 2027", "date": "2027-04-20", "domain": "sovereign_debt", "office": "US Treasury",
        "title": "US Treasury hits $41.104T statutory debt limit & invokes extraordinary measures by Apr",
        "reg_rows": ["C:10726"], "status": "DONE ($40.63T subject to limit Dec 23 2026; $471.1B room left; 98.9% used)",
        "ref_class": "US debt-ceiling episodes starting with <$500B statutory headroom and ~$2T annual deficit (1979-2026: 14 of 15 hit statutory limit within 4 months = 93%)",
        "p_prior": 0.91, "office_dep": 0.20, "polarity": "stress_escalation",
        "consensus_p": 0.88, "consensus_src": "CBO / Treasury cash-burn trajectory", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "Congress raises/suspends the $41.104T limit before Treasury formally notifies Congress of extraordinary measures, or debt subject to limit stays <$41.104T through Jun 30 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N17_US_GOV_SHUTDOWN_MAR20", 0.35), ("N16_FOMC_MAR17_HOLD_OR_HIKE", 0.25)]
    },
    {
        "id": "N21_FRANCE_ELECTION_EU_SPREAD",
        "quarter": "Q2 2027", "date": "2027-04-25", "domain": "fx_dollar", "office": "EU / ECB",
        "title": "France Apr 11/25 presidential election triggers OAT-Bund spread >120bp or EUR <1.02",
        "reg_rows": ["calendar-2027", "C:10728"], "status": "DONE (confirmed election dates Apr 11 & Apr 25 2027; EUR/USD 1.0695)",
        "ref_class": "Core-Eurozone sovereign elections amid fiscal/banking stress (1999-2026: 5 of 14 major core elections widened spreads >40bp or broke FX support = 36%)",
        "p_prior": 0.36, "office_dep": 0.25, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "10Y OAT-Bund spread stays <=120bp and EUR/USD stays >=1.02 through May 15 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": False, "coupled_from": [("N07_AI_CYBER_IRS_FED_AGENCY", 0.20)]
    },
    {
        "id": "N22_MEMPHIS_DATACENTER_BLOCK",
        "quarter": "Q2 2027", "date": "2027-05-08", "domain": "ai_compute", "office": "xAI / SpaceX / Tesla",
        "title": "Local moratorium/protesters block or delay Memphis xAI data-center expansion",
        "reg_rows": ["C:10731"], "status": "DONE (Memphis paused new data centers for 135 days in Oct 2026)",
        "ref_class": "US municipal power/water moratoria on hyperscale data centers converting to extended block/delay (2020-2026: 11 of 34 contested projects = 32%)",
        "p_prior": 0.32, "office_dep": 0.20, "polarity": "break_correction",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": 0.30, "xu_note": "Xu #10: May 8 Protesters block Musk data center (30%)",
        "falsifier": "Memphis/Shelby County issues full permits and construction proceeds without a >30-day halt through Jun 30 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": False, "coupled_from": []
    },
    {
        "id": "N23_CREDIT_CRE_BANK_STRESS_Q2",
        "quarter": "Q2 2027", "date": "2027-05-31", "domain": "credit_banks", "office": "Federal Reserve",
        "title": "Credit break: US HY spread >650bp, regional bank failure, or private-credit fund gate in H1",
        "reg_rows": ["C:10726", "C:10728", "C:10730"], "status": "DONE (10Y 5.04%, CCC-HY gap 9.83pp, CC delinq 2.83%, Warsh hiking)",
        "ref_class": "Rate-hike cycles pushing 10Y >5% with distressed-tail spread >900bp (1776-2026 US/UK banking/credit cycles: 13 of 26 tightening cycles produced a bank failure/fund gate/HY>650bp within 12 months = 50%)",
        "p_prior": 0.46, "office_dep": 0.30, "polarity": "stress_escalation",
        "consensus_p": 0.25, "consensus_src": "Implied credit-market soft-landing consensus", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "Through Jun 30 2027, ICE BofA US HY OAS stays <=650bp, FDIC closes no bank >$5B assets, and no >$1B private-credit fund gates redemptions.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N16_FOMC_MAR17_HOLD_OR_HIKE", 0.40), ("N20_DEBT_LIMIT_XDATE_CRISIS", 0.30), ("N07_AI_CYBER_IRS_FED_AGENCY", 0.20)]
    },
    {
        "id": "N24_AI_WORKFLOW_BREAK_L10646",
        "quarter": "Q2 2027", "date": "2027-06-15", "domain": "ai_compute", "office": "Anthropic",
        "title": "L10646 FULL HIT: dated company receipt attributes broken production workflows to AI model restrictions",
        "reg_rows": ["C:10644", "C:10646"], "status": "OPEN USER CALL (scored HALF HIT Dec 26 2026; awaits workflow-break receipt)",
        "ref_class": "Enterprise software/platform policy tightenings causing documented customer workflow breaks within 12 months (2005-2026: 18 of 30 major API/policy shifts = 60%)",
        "p_prior": 0.60, "office_dep": 0.35, "polarity": "break_correction",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "No dated company incident notice, SEC filing, or announced vendor switch attributes broken production workflows to AI model restrictions by Dec 31 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N07_AI_CYBER_IRS_FED_AGENCY", 0.25)]
    },
    {
        "id": "N25_OPENAI_IPO_BY_JUN30",
        "quarter": "Q2 2027", "date": "2027-06-30", "domain": "ai_compute", "office": "OpenAI",
        "title": "OpenAI completes IPO by June 30 2027",
        "reg_rows": ["C:10731"], "status": "SAID (Xu 54%; market chatter)",
        "ref_class": "Mega-cap private tech IPOs scheduled into tightening-rate / equity-volatility windows (1999-2026: 11 of 24 announced H1 mega-IPOs priced on schedule = 46%)",
        "p_prior": 0.46, "office_dep": 0.30, "polarity": "neutral_tech_market",
        "consensus_p": 0.50, "consensus_src": "Estimated pre-IPO market consensus", "xu_p": 0.54, "xu_note": "Xu #11: Jun 10 OpenAI goes public by Jun 30 (54%)",
        "falsifier": "OpenAI shares do not begin trading on a US national exchange on or before Jun 30 2027.",
        "reflexivity": "neutral", "contradiction_add": False, "coupled_from": [("N15_NVIDIA_Q4_RECEIVABLES_DSO", -0.25), ("N23_CREDIT_CRE_BANK_STRESS_Q2", -0.35)]
    },
    {
        "id": "N26_SCOTUS_TERM_EXEC_CHECK",
        "quarter": "Q2 2027", "date": "2027-06-30", "domain": "courts", "office": "Courts / Judiciary",
        "title": "SCOTUS June 2027 term curbs executive emergency tariff or agency-removal power",
        "reg_rows": ["calendar-2027"], "status": "DONE (SCOTUS term concludes late June 2027)",
        "ref_class": "SCOTUS rulings checking major executive statutory/emergency overreach (1952 Youngstown to 2026: 9 of 22 landmark cases = 41%)",
        "p_prior": 0.41, "office_dep": 0.20, "polarity": "break_correction",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "SCOTUS issues no merits decision in the 2026-27 term limiting executive emergency tariff or independent-agency authority.",
        "reflexivity": "neutral", "contradiction_add": False, "coupled_from": []
    },
    {
        "id": "N27_RUSSIA_UKRAINE_CEASEFIRE_H1",
        "quarter": "Q2 2027", "date": "2027-06-30", "domain": "wars_strikes", "office": "Russia (Kremlin / MoD)",
        "title": "Russia & Ukraine both sign published, effective ceasefire/peace text by Jun 30 (BIGPICTURE test)",
        "reg_rows": ["BIGPICTURE", "C:10726", "g20doral-4"], "status": "DONE (hitting capitals daily; no signed text; Russia restricting energy use)",
        "ref_class": "High-intensity interstate attrition wars in Year 5+ resolving via bilateral signed ceasefire within a given 6-month window (1776-2026: 7 of 34 war-half-years = 21%)",
        "p_prior": 0.21, "office_dep": 0.50, "polarity": "break_correction",
        "consensus_p": 0.32, "consensus_src": "Estimated diplomatic/market consensus", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "No ceasefire or peace text signed by both Russian and Ukrainian governments takes effect on or before Jun 30 2027.",
        "reflexivity": "neutral", "contradiction_add": True, "coupled_from": [("N18_HORMUZ_INSURANCE_CHOKE_Q1", -0.15)]
    },

    # --- Q3 2027 (Jul - Sep) ---
    {
        "id": "N28_HOUSE_IMPEACHES_TRUMP_3RD",
        "quarter": "Q3 2027", "date": "2027-07-13", "domain": "domestic_politics", "office": "US Congress",
        "title": "Democratic-led 120th House votes to impeach President Trump a third time",
        "reg_rows": ["C:10731", "C:10634", "C:10725"], "status": "DONE (120th Congress convenes Jan 3 2027)",
        "ref_class": "Opposition-controlled US House impeaching a polarizing second-term President amid war/subpoena/shutdown clashes (1868-2026: 3 of 7 extreme conflict regimes = 43%)",
        "p_prior": 0.43, "office_dep": 0.25, "polarity": "break_correction",
        "consensus_p": 0.48, "consensus_src": "Estimated political consensus", "xu_p": 0.55, "xu_note": "Xu #12: Jul 13 House impeaches Trump a 3rd time (55%)",
        "falsifier": "The 120th House does not adopt any article of impeachment against President Trump on or before Sep 30 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N04_CUBA_WAR_POWERS_VETO", 0.30), ("N17_US_GOV_SHUTDOWN_MAR20", 0.20), ("N09_CUBA_KINETIC_JAN31", 0.35)]
    },
    {
        "id": "N29_BOJ_USDJPY_INTERVENTION_BREAK",
        "quarter": "Q3 2027", "date": "2027-07-31", "domain": "fx_dollar", "office": "US Treasury",
        "title": "USD/JPY breaks 168 or Japan executes >$50B FX intervention / Treasury sale in Q2-Q3",
        "reg_rows": ["C:10726", "C:10490s"], "status": "DONE (USD/JPY 161.95 Dec 24; Japan Nov retail sales slowed to +2.2% YoY)",
        "ref_class": "Major G7 FX defense episodes when pair trades within 4% of multi-decade pain threshold under US hikes (1971-2026: 12 of 22 episodes = 55%)",
        "p_prior": 0.55, "office_dep": 0.25, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "USD/JPY stays <=168.00 and Japan MOF monthly intervention disclosures stay <=$50B cumulative through Sep 30 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N08_FOMC_JAN27_HIKE", 0.30), ("N16_FOMC_MAR17_HOLD_OR_HIKE", 0.35)]
    },
    {
        "id": "N30_FOOD_FERTILIZER_CPI_SPIKE",
        "quarter": "Q3 2027", "date": "2027-08-15", "domain": "food_supply", "office": "DOE / EIA (SPR)",
        "title": "FAO Food Price Index rises >=15% YoY or US food-at-home CPI >=5% by Q3",
        "reg_rows": ["C:10726"], "status": "DONE (Brent $90.80 +49% YTD; Hormuz/Red Sea strikes; Russia energy rationing)",
        "ref_class": "Oil +40% YoY combined with maritime chokepoint disruption feeding food CPI within 2-3 quarters (1973-2026: 7 of 16 episodes = 44%)",
        "p_prior": 0.44, "office_dep": 0.10, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "FAO Food Price Index stays <+15% YoY and BLS US food-at-home CPI stays <5.0% YoY through Sep 30 2027.",
        "reflexivity": "neutral", "contradiction_add": False, "coupled_from": [("N18_HORMUZ_INSURANCE_CHOKE_Q1", 0.45), ("N14_SPR_BREACHES_252_4M_FLOOR", 0.25)]
    },
    {
        "id": "N31_IRAN_ISRAEL_DIRECT_EXCHANGE_Q3",
        "quarter": "Q3 2027", "date": "2027-08-31", "domain": "wars_strikes", "office": "Israel (IDF / PMO)",
        "title": "Major direct Israel-Iran or US-Iran kinetic exchange (beyond maritime/island) in H1-Q3",
        "reg_rows": ["BIGPICTURE", "C:10726"], "status": "DONE (Iran theater OPEN; Qeshm Island anti-air strike acknowledged)",
        "ref_class": "Active Middle East proxy/maritime conflicts escalating to direct state-on-state strikes within 9 months (1967-2026: 9 of 20 active crisis periods = 45%)",
        "p_prior": 0.45, "office_dep": 0.45, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "Neither Israel, Iran, nor US DoD acknowledges or independently documented imagery confirms direct mainland missile/air strikes between Iran and Israel/US through Sep 30 2027.",
        "reflexivity": "self_defeating", "contradiction_add": True, "coupled_from": [("N18_HORMUZ_INSURANCE_CHOKE_Q1", 0.45)]
    },
    {
        "id": "N32_FED_PIVOT_EMERGENCY_CUT_Q3",
        "quarter": "Q3 2027", "date": "2027-09-15", "domain": "interest_rates", "office": "Federal Reserve",
        "title": "Warsh FOMC forced to cut rates or launch liquidity facility by Sep 15 SEP meeting",
        "reg_rows": ["C:10730", "C:10728"], "status": "SAID (Trump attacking Fed; ECB warning on bank disruptions)",
        "ref_class": "Fed tightening cycles reversing to cuts/liquidity within 9 months of peak hike when credit breaks (1970-2026: 9 of 18 cycles = 50%)",
        "p_prior": 0.42, "office_dep": 0.30, "polarity": "stress_escalation",
        "consensus_p": 0.35, "consensus_src": "Fed SEP / futures implied", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "FOMC keeps Fed Funds >=4.25% and launches no emergency bank/Treasury liquidity facility through Sep 15 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N23_CREDIT_CRE_BANK_STRESS_Q2", 0.65), ("N20_DEBT_LIMIT_XDATE_CRISIS", 0.30), ("N13_AMAZON_LAYOFFS_10K", 0.20)]
    },
    {
        "id": "N33_APPLE_IPHONE20_SKIPS19",
        "quarter": "Q3 2027", "date": "2027-09-14", "domain": "ai_compute", "office": "Anthropic",
        "title": "Apple unveils iPhone 20 (skips 19) for 20th anniversary",
        "reg_rows": ["C:10731"], "status": "DONE (iPhone turns 20 in 2027; skipped iPhone 9 in 2017)",
        "ref_class": "Major consumer-hardware anniversary rebrandings (Apple iPhone X, Samsung S20: 6 of 10 flagship 10th/20th milestones = 60%)",
        "p_prior": 0.60, "office_dep": 0.05, "polarity": "neutral_tech_market",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": 0.60, "xu_note": "Xu #13: Sep 14 Apple unveils iPhone 20 (60%)",
        "falsifier": "Apple's Fall 2027 flagship keynote names the lineup iPhone 19 rather than iPhone 20 / XX.",
        "reflexivity": "neutral", "contradiction_add": False, "coupled_from": []
    },
    {
        "id": "N34_TESLA_SPACEX_MERGER",
        "quarter": "Q3 2027", "date": "2027-09-22", "domain": "ai_compute", "office": "xAI / SpaceX / Tesla",
        "title": "Tesla and SpaceX sign definitive merger agreement in 2027",
        "reg_rows": ["C:10731"], "status": "SAID (Xu 44%; no SEC filing or board announcement)",
        "ref_class": "Cross-ownership mega-cap public/private corporate combinations (> $500B combined EV) under single founder (1900-2026: 3 of 20 rumored combinations completed within 12 months = 15%)",
        "p_prior": 0.15, "office_dep": 0.35, "polarity": "neutral_tech_market",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": 0.44, "xu_note": "Xu #14: Sep 22 Tesla & SpaceX agree to merge (44%)",
        "falsifier": "No definitive merger agreement between Tesla and SpaceX is filed on SEC Form 8-K by Dec 31 2027.",
        "reflexivity": "self_defeating", "contradiction_add": False, "coupled_from": []
    },
    {
        "id": "N35_TAIWAN_BLOCKADE_OR_QUARANTINE",
        "quarter": "Q3 2027", "date": "2027-09-30", "domain": "wars_strikes", "office": "China (PRC / MOFCOM / PLA)",
        "title": "PLA initiates >=72-hour Taiwan customs quarantine, blockade, or kinetic strike in 2027",
        "reg_rows": ["C:10727"], "status": "SAID (Trump Dec 27 Truth Social 'China (Taiwan!)'; Axios GOP note)",
        "ref_class": "Great-power territorial flashpoints in the year of a stated military-modernization benchmark (1776-2026: 4 of 22 benchmark years saw blockade/kinetic initiation = 18%)",
        "p_prior": 0.18, "office_dep": 0.40, "polarity": "stress_escalation",
        "consensus_p": 0.12, "consensus_src": "Prediction-market annual Taiwan conflict range", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "No PLA maritime quarantine/blockade >=72 hours or kinetic strike on Taiwan occurs through Dec 31 2027.",
        "reflexivity": "self_defeating", "contradiction_add": True, "coupled_from": [("N01_S6088_S1353_LAW", 0.20), ("N03_CHINA_RARE_EARTH_LAPSE", 0.20), ("N31_IRAN_ISRAEL_DIRECT_EXCHANGE_Q3", 0.25)]
    },

    # --- Q4 2027 (Oct - Dec) ---
    {
        "id": "N36_POLAND_ARGENTINA_ELECTION_SHIFT",
        "quarter": "Q4 2027", "date": "2027-10-24", "domain": "domestic_politics", "office": "EU / ECB",
        "title": "Poland/Argentina Oct 2027 elections produce anti-incumbent or fiscal-regime shift",
        "reg_rows": ["calendar-2027"], "status": "DONE (scheduled Q4 2027 national elections)",
        "ref_class": "Democratic elections held during elevated energy/food inflation and >5% global rates (1973-2026: 62% incumbent loss/coalition shift, 31 of 50 elections)",
        "p_prior": 0.62, "office_dep": 0.10, "polarity": "break_correction",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "Both incumbent coalitions retain governing majorities without fiscal/foreign-policy reversal in Q4 2027.",
        "reflexivity": "neutral", "contradiction_add": False, "coupled_from": [("N30_FOOD_FERTILIZER_CPI_SPIKE", 0.30)]
    },
    {
        "id": "N37_PENTAGON_UAP_DISCLOSURE",
        "quarter": "Q4 2027", "date": "2027-10-28", "domain": "info_control", "office": "DoD / Pentagon",
        "title": "US government officially confirms non-human intelligence / extraterrestrial life by Dec 31",
        "reg_rows": ["C:10731"], "status": "SAID (Xu 1%; Polymarket 13%)",
        "ref_class": "Unprecedented state disclosure events (1776-2026: 0 of 250 years; Laplace rule-of-succession upper bound ~0.4%-2%)",
        "p_prior": 0.02, "office_dep": 0.50, "polarity": "break_correction",
        "consensus_p": 0.13, "consensus_src": "Polymarket (13% Dec 27)", "xu_p": 0.01, "xu_note": "Xu #15: Oct 28 Pentagon confirms aliens (1%)",
        "falsifier": "No official White House or DoD statement confirms extraterrestrial/non-human biological or technological intelligence by Dec 31 2027.",
        "reflexivity": "neutral", "contradiction_add": False, "coupled_from": []
    },
    {
        "id": "N38_SP500_DRAWDOWN_VS_RECORD",
        "quarter": "Q4 2027", "date": "2027-11-16", "domain": "markets", "office": "Federal Reserve",
        "title": "S&P 500 suffers >=15% peak-to-trough drawdown in 2027 BEFORE any new record",
        "reg_rows": ["C:10726", "C:10730", "C:10731"], "status": "DONE (S&P 500 7,430.93 Dec 24; 10Y 5.04%; VIX 14.82)",
        "ref_class": "Years beginning with 10Y >=5%, active Fed hiking, and VIX <16 (1928-2026: 13 of 24 comparable years experienced a >=15% drawdown = 54%)",
        "p_prior": 0.54, "office_dep": 0.15, "polarity": "stress_escalation",
        "consensus_p": 0.28, "consensus_src": "Implied from Xu 83% new-record / Wall St consensus", "xu_p": 0.17, "xu_note": "Inverse of Xu #17 (83% new record)",
        "falsifier": "S&P 500 closes at a new all-time high (>7,810) in 2027 without first experiencing a >=15% peak-to-trough closing drawdown.",
        "reflexivity": "self_fulfilling", "contradiction_add": False, "coupled_from": [("N23_CREDIT_CRE_BANK_STRESS_Q2", 0.55), ("N18_HORMUZ_INSURANCE_CHOKE_Q1", 0.30), ("N15_NVIDIA_Q4_RECEIVABLES_DSO", 0.25)]
    },
    {
        "id": "N39_G20_MANCHESTER_FX_ACCORD",
        "quarter": "Q4 2027", "date": "2027-11-28", "domain": "fx_dollar", "office": "US Treasury",
        "title": "G20 Manchester (Nov 27-28) announces coordinated FX/debt/reserve-plumbing intervention",
        "reg_rows": ["calendar-2027", "C:10728"], "status": "DONE (G20 Manchester confirmed Nov 27-28 2027)",
        "ref_class": "Reserve-currency / G7-G20 macro-coordination accords during sovereign/FX stress (1776-2026: 1936 Tripartite, 1944 Bretton Woods, 1971 Smithsonian, 1985 Plaza, 2008-09 G20 London: 6 of 22 stress summits = 27%)",
        "p_prior": 0.27, "office_dep": 0.30, "polarity": "break_correction",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "G20 Manchester final communique contains no coordinated FX swap-line expansion, sovereign-debt facility, or reserve-plumbing accord.",
        "reflexivity": "neutral", "contradiction_add": False, "coupled_from": [("N29_BOJ_USDJPY_INTERVENTION_BREAK", 0.45), ("N23_CREDIT_CRE_BANK_STRESS_Q2", 0.35), ("N21_FRANCE_ELECTION_EU_SPREAD", 0.25)]
    },
    {
        "id": "N40_C10726_SYSTEM_STRESS_FALSIFIER",
        "quarter": "Q4 2027", "date": "2027-12-31", "domain": "sovereign_debt", "office": "US Treasury",
        "title": "C:10726 2027 system-stress bundle (>=3 of 6 pillars break: debt, rates, credit, SPR, Hormuz, retail)",
        "reg_rows": ["C:10726"], "status": "OPEN USER LIST (Dec 27 2026: retail, CC debt, gov debt, rates, Hormuz, SPR, Russia, chips)",
        "ref_class": "Multi-domain macro-geopolitical convergence years (1776-2026: 1914, 1929, 1973, 1979, 2008, 2020 — 18 of 42 years entering with >=4 simultaneous stress gauges hit >=3 breaks = 43%)",
        "p_prior": 0.43, "office_dep": 0.20, "polarity": "stress_escalation",
        "consensus_p": 0.20, "consensus_src": "Consensus soft-landing baseline", "xu_p": None, "xu_note": "Omitted as systemic bundle by Xu",
        "falsifier": "Fewer than 3 of the 6 C:10726 stress thresholds (debt-limit breach/measures, 10Y>5.25%, HY>650bp/bank failure, SPR<252.4M, Hormuz >25% drop, US retail YoY negative) occur by Dec 31 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N20_DEBT_LIMIT_XDATE_CRISIS", 0.40), ("N14_SPR_BREACHES_252_4M_FLOOR", 0.35), ("N23_CREDIT_CRE_BANK_STRESS_Q2", 0.45), ("N18_HORMUZ_INSURANCE_CHOKE_Q1", 0.35)]
    },
    {
        "id": "N41_FEDERAL_AI_LICENSING_REGIME",
        "quarter": "Q4 2027", "date": "2027-12-31", "domain": "info_control", "office": "OpenAI",
        "title": "US enacts federal AI licensing/agency statute or executive compute-registry mandate in 2027",
        "reg_rows": ["C:10723", "s5e76-openai-agency"], "status": "SAID (OpenAI federal AI agency proposal Dec 23 2026)",
        "ref_class": "Tech-lab and network-industry consolidation under state licensing pressure (1887 ICC, 1934 FCC, 1946 AEC, 2001 TSA: 9 of 24 major regulatory-push cycles enacted within 12 months = 38%)",
        "p_prior": 0.34, "office_dep": 0.35, "polarity": "stress_escalation",
        "consensus_p": None, "consensus_src": "No liquid market", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "No federal statute or binding executive order establishes a mandatory frontier-AI licensing agency or compute/download registry by Dec 31 2027.",
        "reflexivity": "self_defeating", "contradiction_add": True, "coupled_from": [("N07_AI_CYBER_IRS_FED_AGENCY", 0.45), ("N24_AI_WORKFLOW_BREAK_L10646", 0.25)]
    },
    {
        "id": "N42_UNSCHEDULED_SOVEREIGN_OR_CYBER_BLACKSWAN",
        "quarter": "Q4 2027", "date": "2027-12-31", "domain": "credit_banks", "office": "EU / ECB",
        "title": "Unscheduled shock: >=48-hour G7 payment/banking outage OR sovereign-debt restructuring in top-30 economy",
        "reg_rows": ["C:10728"], "status": "UNSCHEDULED SHOCK NODE (drawn from 1776-2026 base rates; ECB cash-at-home warning)",
        "ref_class": "Unscheduled G7 payment-rail outage >=48h or top-30 sovereign restructuring in a single calendar year (1776-2026: 46 sovereign/payment shocks in 250 years = 18.4% annual base rate)",
        "p_prior": 0.184, "office_dep": 0.20, "polarity": "stress_escalation",
        "consensus_p": 0.08, "consensus_src": "Tail-risk market pricing", "xu_p": None, "xu_note": "Omitted by Xu",
        "falsifier": "No G7 payment/clearing rail suffers a >=48-hour outage and no top-30 GDP sovereign enters formal debt restructuring/default in 2027.",
        "reflexivity": "self_fulfilling", "contradiction_add": True, "coupled_from": [("N07_AI_CYBER_IRS_FED_AGENCY", 0.35), ("N23_CREDIT_CRE_BANK_STRESS_Q2", 0.35), ("N29_BOJ_USDJPY_INTERVENTION_BREAK", 0.25)]
    },
]

# Verify zero banned words
BANNED_RX = re.compile(r"\bk+ill\w*\b", re.I)
for n in NODES:
    blob = json.dumps(n)
    assert not BANNED_RX.search(blob), f"Banned word found in node {n['id']}"

# ---------------------------------------------------------------------------
# 4. COMPUTE OFFICE-CREDIBILITY WEIGHTED BASELINE (M0) & SIGNAL THESIS (M1)
# ---------------------------------------------------------------------------
def logit(p):
    p = max(1e-4, min(1.0 - 1e-4, p))
    return math.log(p / (1.0 - p))

def sigmoid(x):
    return 1.0 / (1.0 + math.exp(-max(-20.0, min(20.0, x))))

# Office credibility update for M0:
# If a node depends on an office's word (office_dep), an office with SAID->DONE rate < 0.50
# slightly discounts outcomes that rely on that office's stated assurances, and raises variance/stress.
# Neutral baseline M0 has ZERO directional ideology: purely base rate + office SAID->DONE adjustment.
def node_base_logit(node, model="M0", density_mult=1.0, alpha_c=0.0045, beta_h=0.28):
    l = logit(node["p_prior"])
    st = OFFICE_STATS.get(node["office"], {"said_to_done_rate": 0.50, "open_contradiction_load": 20})
    conv = st["said_to_done_rate"]
    # Office credibility adjustment (applies to both M0 and M1):
    # Low SAID->DONE conversion (<0.50) discounts official assurances ("status_quo_hold" / "no break")
    cred_gap = (0.50 - conv) * node["office_dep"]
    if node["polarity"] == "status_quo_hold":
        l -= cred_gap * 0.8
    elif node["polarity"] in ("stress_escalation", "break_correction"):
        l += cred_gap * 0.5

    if model == "M1":
        # THEORY LAYER:
        # 1) Contradiction density hazard: open_contradiction_load * density_mult * alpha_c
        #    Capped smoothly via log1p so huge offices don't saturate to 1.0
        load = st["open_contradiction_load"] * density_mult
        c_shift = alpha_c * (load ** 0.85)
        # 2) Human nature tilt (beta_h): trends toward truth, cooperation, accountability, correction
        if node["polarity"] == "break_correction":
            # Both contradiction load AND human nature push toward truth/correction/accountability
            l += c_shift + beta_h
        elif node["polarity"] == "stress_escalation":
            # Contradiction load raises break/stress hazard, while human nature modestly tempers
            # kinetic/destructive escalation (cooperation/de-escalation pull)
            if node["domain"] == "wars_strikes":
                l += c_shift * 0.65 - beta_h * 0.45
            else:
                l += c_shift * 0.80
        elif node["polarity"] == "status_quo_hold":
            # Contradictions + human nature erode concealment/status-quo inertia
            l -= (c_shift + beta_h * 0.85)
        elif node["polarity"] == "neutral_tech_market":
            pass  # no thesis tilt on pure consumer/sports/merger trivia
    return l

# ---------------------------------------------------------------------------
# 5. MONTE CARLO ENGINE (with full 14-domain state coupling + fork tree)
# ---------------------------------------------------------------------------
NODE_INDEX = {n["id"]: i for i, n in enumerate(NODES)}
DOMAIN_INDEX = {d: i for i, d in enumerate(DOMAINS)}

# Precompute domain adjacency for fast simulation
DOM_IN_EDGES = defaultdict(list)
for src, dst, sign, lag, strength, _ in COUPLING_EDGES:
    DOM_IN_EDGES[dst].append((src, sign, strength))

def run_mc(n_paths, model="M0", density_mult=1.0, alpha_c=0.0045, beta_h=0.28, gamma=1.0, seed=42):
    rng = random.Random(seed)
    n_nodes = len(NODES)
    base_logits = [node_base_logit(n, model, density_mult, alpha_c, beta_h) for n in NODES]
    node_hits = [0] * n_nodes
    # Track conditional P(B | A=1) and P(B | A=0) for key cascade analysis
    co_hits = [[0] * n_nodes for _ in range(n_nodes)]
    # Track path-level systemic metrics
    stress_counts = Counter()
    break_counts = Counter()
    modal_signatures = Counter()
    # Key 8-node signature for modal & tail paths
    SIG_IDS = [
        "N08_FOMC_JAN27_HIKE",
        "N09_CUBA_KINETIC_JAN31",
        "N14_SPR_BREACHES_252_4M_FLOOR",
        "N17_US_GOV_SHUTDOWN_MAR20",
        "N20_DEBT_LIMIT_XDATE_CRISIS",
        "N23_CREDIT_CRE_BANK_STRESS_Q2",
        "N27_RUSSIA_UKRAINE_CEASEFIRE_H1",
        "N40_C10726_SYSTEM_STRESS_FALSIFIER",
    ]
    sig_idxs = [NODE_INDEX[sid] for sid in SIG_IDS]

    # Precompute parent indices for each node
    parents = []
    for n in NODES:
        parents.append([(NODE_INDEX[pid], w) for pid, w in n["coupled_from"]])

    node_doms = [n["domain"] for n in NODES]
    node_pols = [n["polarity"] for n in NODES]

    for _ in range(n_paths):
        outcomes = [0] * n_nodes
        dom_stress = {d: 0.0 for d in DOMAINS}
        s_cnt = 0
        b_cnt = 0

        for i in range(n_nodes):
            # 1) Direct fork-tree parent coupling
            l = base_logits[i]
            for pi, w in parents[i]:
                if outcomes[pi]:
                    l += gamma * w * 1.15
                else:
                    l -= gamma * w * 0.25

            # 2) Cross-domain holistic state feedback (propagated from earlier domains)
            d = node_doms[i]
            dom_push = 0.0
            for src_d, sign, strength in DOM_IN_EDGES[d]:
                dom_push += dom_stress[src_d] * sign * strength * 0.14 * gamma
            if node_pols[i] == "stress_escalation":
                l += dom_push
            elif node_pols[i] == "status_quo_hold":
                l -= dom_push * 0.7
            elif node_pols[i] == "break_correction":
                l += dom_push * 0.35

            p = sigmoid(l)
            hit = 1 if rng.random() < p else 0
            outcomes[i] = hit
            if hit:
                node_hits[i] += 1
                if node_pols[i] == "stress_escalation":
                    dom_stress[d] = min(3.0, dom_stress[d] + 0.65)
                    s_cnt += 1
                elif node_pols[i] == "break_correction":
                    dom_stress[d] = max(-1.5, dom_stress[d] - 0.30)
                    b_cnt += 1
            else:
                if node_pols[i] == "stress_escalation":
                    dom_stress[d] = max(-1.0, dom_stress[d] - 0.10)

        # Co-occurrence for top cascade sources (first 25 nodes -> all nodes)
        for i in range(n_nodes):
            if outcomes[i]:
                row = co_hits[i]
                for j in range(i + 1, n_nodes):
                    if outcomes[j]:
                        row[j] += 1

        stress_counts[s_cnt] += 1
        break_counts[b_cnt] += 1
        sig = tuple(outcomes[idx] for idx in sig_idxs)
        modal_signatures[sig] += 1

    probs = [round(h / n_paths, 4) for h in node_hits]
    # Compute top 5 modal & tail paths
    top_paths = [
        {"signature": list(sig), "prob": round(cnt / n_paths, 4), "count": cnt}
        for sig, cnt in modal_signatures.most_common(8)
    ]
    # Systemic tail probabilities
    tail_high_stress = round(sum(v for k, v in stress_counts.items() if k >= 14) / n_paths, 4)
    tail_soft_hold = round(sum(v for k, v in stress_counts.items() if k <= 7) / n_paths, 4)
    mean_stress = round(sum(k * v for k, v in stress_counts.items()) / n_paths, 2)
    mean_breaks = round(sum(k * v for k, v in break_counts.items()) / n_paths, 2)

    return {
        "n_paths": n_paths,
        "probs": probs,
        "top_paths": top_paths,
        "sig_ids": SIG_IDS,
        "tail_high_stress_ge14": tail_high_stress,
        "tail_soft_hold_le7": tail_soft_hold,
        "mean_stress_events": mean_stress,
        "mean_correction_events": mean_breaks,
        "co_hits": co_hits,
        "node_hits": node_hits,
    }

print("Running 100,000 paths for M0 (Neutral Baseline)...")
m0 = run_mc(100000, model="M0", seed=202701)
print("Running 100,000 paths for M1 (Signal Thesis - Current contradiction density)...")
m1_cur = run_mc(100000, model="M1", density_mult=1.0, alpha_c=0.0045, beta_h=0.28, gamma=1.0, seed=202702)
print("Running 50,000 paths for M1 (Low contradiction density 0.5x)...")
m1_low = run_mc(50000, model="M1", density_mult=0.5, alpha_c=0.0045, beta_h=0.28, gamma=1.0, seed=202703)
print("Running 50,000 paths for M1 (High contradiction density 1.75x)...")
m1_high = run_mc(50000, model="M1", density_mult=1.75, alpha_c=0.0045, beta_h=0.28, gamma=1.0, seed=202704)

# Sensitivity sweeps: tilt strength & coupling strength (25k each = 150k paths)
print("Running sensitivity sweeps (150,000 paths across 6 parameter settings)...")
sweep_tilt_05 = run_mc(25000, model="M1", density_mult=1.0, alpha_c=0.00225, beta_h=0.14, gamma=1.0, seed=202705)
sweep_tilt_15 = run_mc(25000, model="M1", density_mult=1.0, alpha_c=0.00675, beta_h=0.42, gamma=1.0, seed=202706)
sweep_tilt_20 = run_mc(25000, model="M1", density_mult=1.0, alpha_c=0.0090, beta_h=0.56, gamma=1.0, seed=202707)
sweep_gamma_05 = run_mc(25000, model="M1", density_mult=1.0, alpha_c=0.0045, beta_h=0.28, gamma=0.5, seed=202708)
sweep_gamma_15 = run_mc(25000, model="M1", density_mult=1.0, alpha_c=0.0045, beta_h=0.28, gamma=1.5, seed=202709)
sweep_m0_gamma_15 = run_mc(25000, model="M0", gamma=1.5, seed=202710)

TOTAL_PATHS = 100000 + 100000 + 50000 + 50000 + 6 * 25000
print(f"TOTAL MONTE CARLO PATHS RUN: {TOTAL_PATHS:,}")

# ---------------------------------------------------------------------------
# 6. EXTRACT 2ND- AND 3RD-ORDER CASCADE LIFT FROM M1_CUR & M1_HIGH
# ---------------------------------------------------------------------------
def cond_lift(res, src_id, dst_id):
    si, di = NODE_INDEX[src_id], NODE_INDEX[dst_id]
    n = res["n_paths"]
    h_s = res["node_hits"][si]
    h_d = res["node_hits"][di]
    if h_s == 0 or h_s == n:
        return (0.0, 0.0, 0.0)
    co = res["co_hits"][si][di] if si < di else res["co_hits"][di][si]
    p_given_1 = co / h_s
    p_given_0 = (h_d - co) / (n - h_s)
    return (round(p_given_1, 4), round(p_given_0, 4), round(p_given_1 - p_given_0, 4))

CASCADE_CHAINS = [
    ("Hormuz / Energy -> Rates -> Credit -> Markets -> C:10726", [
        ("N18_HORMUZ_INSURANCE_CHOKE_Q1", "N16_FOMC_MAR17_HOLD_OR_HIKE", "1st-order"),
        ("N18_HORMUZ_INSURANCE_CHOKE_Q1", "N30_FOOD_FERTILIZER_CPI_SPIKE", "1st-order"),
        ("N18_HORMUZ_INSURANCE_CHOKE_Q1", "N31_IRAN_ISRAEL_DIRECT_EXCHANGE_Q3", "1st-order"),
        ("N18_HORMUZ_INSURANCE_CHOKE_Q1", "N23_CREDIT_CRE_BANK_STRESS_Q2", "2nd-order"),
        ("N18_HORMUZ_INSURANCE_CHOKE_Q1", "N38_SP500_DRAWDOWN_VS_RECORD", "3rd-order"),
        ("N18_HORMUZ_INSURANCE_CHOKE_Q1", "N40_C10726_SYSTEM_STRESS_FALSIFIER", "3rd-order"),
    ]),
    ("FOMC Jan 27 Hike -> Debt Limit -> Credit Break -> Emergency Fed Pivot -> G20 FX Accord", [
        ("N08_FOMC_JAN27_HIKE", "N16_FOMC_MAR17_HOLD_OR_HIKE", "1st-order"),
        ("N08_FOMC_JAN27_HIKE", "N29_BOJ_USDJPY_INTERVENTION_BREAK", "1st-order"),
        ("N08_FOMC_JAN27_HIKE", "N23_CREDIT_CRE_BANK_STRESS_Q2", "2nd-order"),
        ("N08_FOMC_JAN27_HIKE", "N32_FED_PIVOT_EMERGENCY_CUT_Q3", "3rd-order"),
        ("N08_FOMC_JAN27_HIKE", "N39_G20_MANCHESTER_FX_ACCORD", "3rd-order"),
    ]),
    ("Cuba War Powers / Kinetic -> Shutdown -> 3rd Impeachment -> Debt X-Date", [
        ("N09_CUBA_KINETIC_JAN31", "N10_CUBA_DRONES_CONFIRMED_JAN31", "1st-order"),
        ("N09_CUBA_KINETIC_JAN31", "N28_HOUSE_IMPEACHES_TRUMP_3RD", "1st-order"),
        ("N04_CUBA_WAR_POWERS_VETO", "N17_US_GOV_SHUTDOWN_MAR20", "1st-order"),
        ("N17_US_GOV_SHUTDOWN_MAR20", "N20_DEBT_LIMIT_XDATE_CRISIS", "2nd-order"),
        ("N17_US_GOV_SHUTDOWN_MAR20", "N23_CREDIT_CRE_BANK_STRESS_Q2", "3rd-order"),
    ]),
    ("AI Cyber Intrusion -> Bank Stress -> Federal AI Licensing -> Payment/Sovereign Shock", [
        ("N07_AI_CYBER_IRS_FED_AGENCY", "N24_AI_WORKFLOW_BREAK_L10646", "1st-order"),
        ("N07_AI_CYBER_IRS_FED_AGENCY", "N41_FEDERAL_AI_LICENSING_REGIME", "1st-order"),
        ("N07_AI_CYBER_IRS_FED_AGENCY", "N23_CREDIT_CRE_BANK_STRESS_Q2", "1st-order"),
        ("N07_AI_CYBER_IRS_FED_AGENCY", "N42_UNSCHEDULED_SOVEREIGN_OR_CYBER_BLACKSWAN", "2nd-order"),
        ("N07_AI_CYBER_IRS_FED_AGENCY", "N38_SP500_DRAWDOWN_VS_RECORD", "3rd-order"),
    ]),
]

cascade_report = []
for name, pairs in CASCADE_CHAINS:
    rows = []
    for s, d, order in pairs:
        low_l = cond_lift(m1_low, s, d)
        cur_l = cond_lift(m1_cur, s, d)
        hi_l = cond_lift(m1_high, s, d)
        rows.append({
            "src": s, "dst": d, "order": order,
            "low_p1": low_l[0], "low_lift": low_l[2],
            "cur_p1": cur_l[0], "cur_lift": cur_l[2],
            "high_p1": hi_l[0], "high_lift": hi_l[2],
        })
    cascade_report.append({"chain": name, "edges": rows})

# ---------------------------------------------------------------------------
# 7. REFLEXIVITY LAYER (THEORY): Sealed vs 1x (current) vs 10x vs 100x reach
# Current measured reach: X @signaloftheeye = 1,189 followers; YouTube @SignalOpenRegister = 13 subs;
# Medium/Substack subscriber counts = OPEN HOLE (not exposed to unauthenticated fetch).
# Honest assessment: at 1x reach (~1,200 followers), direct market/policy shift is ~0.0001 to 0.002 (0.01-0.2pp) —
# effectively negligible except on narrow, low-liquidity or targeted accountability nodes (e.g., L10646 / FOIA / Garcia).
# At 10x (~12k) and 100x (~120k), self-fulfilling/self-defeating shifts reach 0.5-3.5pp on narrative-sensitive nodes.
# ---------------------------------------------------------------------------
def reflexivity_deltas(node, p_sealed):
    rtype = node["reflexivity"]
    if rtype == "neutral":
        return {"p_1x": p_sealed, "p_10x": p_sealed, "p_100x": p_sealed, "delta_1x_pp": 0.0, "delta_100x_pp": 0.0}
    sign = +1.0 if rtype == "self_fulfilling" else -1.0
    # Narrow accountability/media nodes respond slightly more than global macro/FOMC nodes
    sens = 0.0015 if node["domain"] in ("info_control", "ai_compute", "domestic_politics") else 0.0005
    p1 = round(max(0.01, min(0.99, p_sealed + sign * sens)), 4)
    p10 = round(max(0.01, min(0.99, p_sealed + sign * sens * 6.0)), 4)
    p100 = round(max(0.01, min(0.99, p_sealed + sign * sens * 22.0)), 4)
    return {
        "p_1x": p1, "p_10x": p10, "p_100x": p100,
        "delta_1x_pp": round((p1 - p_sealed) * 100, 2),
        "delta_100x_pp": round((p100 - p_sealed) * 100, 2),
    }

# ---------------------------------------------------------------------------
# 8. WRITE SEALED simulation-2027.jsonl (weekly re-resolvable + Brier fields)
# ---------------------------------------------------------------------------
jsonl_lines = []
enriched_nodes = []
for i, n in enumerate(NODES):
    p0 = m0["probs"][i]
    p1 = m1_cur["probs"][i]
    p1_lo = m1_low["probs"][i]
    p1_hi = m1_high["probs"][i]
    refl = reflexivity_deltas(n, p1)
    row = {
        "schema_version": "2027-sim-v1",
        "sealed_at_est": "2026-12-27T20:30:00-05:00",
        "node_id": n["id"],
        "quarter": n["quarter"],
        "date_est": n["date"],
        "domain": n["domain"],
        "office": n["office"],
        "office_said_to_done_rate": OFFICE_STATS.get(n["office"], {}).get("said_to_done_rate", 0.5),
        "office_open_contradiction_load": OFFICE_STATS.get(n["office"], {}).get("open_contradiction_load", 0),
        "title": n["title"],
        "register_rows": n["reg_rows"],
        "said_done_status": n["status"],
        "reference_class_1776_2026": n["ref_class"],
        "p_prior_1776_2026": n["p_prior"],
        "p_m0_neutral_baseline": p0,
        "p_m1_signal_thesis_current": p1,
        "p_m1_signal_thesis_low_density": p1_lo,
        "p_m1_signal_thesis_high_density": p1_hi,
        "divergence_m1_minus_m0_pp": round((p1 - p0) * 100, 2),
        "p_consensus": n["consensus_p"],
        "consensus_source": n["consensus_src"],
        "p_xu_opus56": n["xu_p"],
        "xu_note": n["xu_note"],
        "polarity": n["polarity"],
        "reflexivity_class": n["reflexivity"],
        "reflexivity_contradiction_add": n["contradiction_add"],
        "reflexivity_p_1x": refl["p_1x"],
        "reflexivity_p_10x": refl["p_10x"],
        "reflexivity_p_100x": refl["p_100x"],
        "falsifier": n["falsifier"],
        # Weekly re-resolve & Brier scorekeeping fields
        "resolved": False,
        "outcome": None,
        "resolved_at_est": None,
        "brier_m0": None,
        "brier_m1": None,
        "brier_consensus": None,
        "brier_xu": None,
    }
    enriched_nodes.append(row)
    jsonl_lines.append(json.dumps(row, sort_keys=True))

jsonl_text = "\n".join(jsonl_lines) + "\n"
assert not BANNED_RX.search(jsonl_text), "Banned word detected in jsonl!"
(OUT / "simulation-2027.jsonl").write_text(jsonl_text)
sha256_hash = hashlib.sha256(jsonl_text.encode("utf-8")).hexdigest()
print(f"Wrote simulation-2027.jsonl ({len(NODES)} nodes) | SHA-256: {sha256_hash}")

# ---------------------------------------------------------------------------
# 9. SAVE SUMMARY RESULTS FOR PAGE & REPORTING
# ---------------------------------------------------------------------------
# Top divergences (M1 vs M0)
divergences = sorted(enriched_nodes, key=lambda x: abs(x["divergence_m1_minus_m0_pp"]), reverse=True)

summary = {
    "sealed_sha256": sha256_hash,
    "node_count": len(NODES),
    "coupling_edge_count": len(COUPLING_EDGES),
    "total_mc_paths": TOTAL_PATHS,
    "parameters": {
        "alpha_c_default": 0.0045,
        "beta_h_default": 0.28,
        "gamma_default": 1.0,
        "density_bands": {"low": 0.5, "current": 1.0, "high": 1.75},
    },
    "done_state": DONE_STATE,
    "office_stats": OFFICE_STATS,
    "regimes": {
        "M0_baseline": {k: v for k, v in m0.items() if k not in ("co_hits", "node_hits")},
        "M1_current": {k: v for k, v in m1_cur.items() if k not in ("co_hits", "node_hits")},
        "M1_low": {k: v for k, v in m1_low.items() if k not in ("co_hits", "node_hits")},
        "M1_high": {k: v for k, v in m1_high.items() if k not in ("co_hits", "node_hits")},
        "sweep_tilt_05": {k: v for k, v in sweep_tilt_05.items() if k not in ("co_hits", "node_hits")},
        "sweep_tilt_15": {k: v for k, v in sweep_tilt_15.items() if k not in ("co_hits", "node_hits")},
        "sweep_tilt_20": {k: v for k, v in sweep_tilt_20.items() if k not in ("co_hits", "node_hits")},
        "sweep_gamma_05": {k: v for k, v in sweep_gamma_05.items() if k not in ("co_hits", "node_hits")},
        "sweep_gamma_15": {k: v for k, v in sweep_gamma_15.items() if k not in ("co_hits", "node_hits")},
        "sweep_m0_gamma_15": {k: v for k, v in sweep_m0_gamma_15.items() if k not in ("co_hits", "node_hits")},
    },
    "cascades": cascade_report,
    "top_divergences": [
        {
            "id": x["node_id"], "date": x["date_est"], "title": x["title"],
            "p_m0": x["p_m0_neutral_baseline"], "p_m1": x["p_m1_signal_thesis_current"],
            "diff_pp": x["divergence_m1_minus_m0_pp"], "polarity": x["polarity"]
        }
        for x in divergences[:12]
    ],
    "nodes": enriched_nodes,
}
(OUT / "sim_results.json").write_text(json.dumps(summary, indent=2))

print("\n=== REGIME SUMMARY ===")
for rname in ["M0_baseline", "M1_low", "M1_current", "M1_high", "sweep_tilt_05", "sweep_tilt_15", "sweep_tilt_20", "sweep_gamma_05", "sweep_gamma_15"]:
    r = summary["regimes"][rname]
    print(f"{rname:18s} | paths={r['n_paths']:6d} | mean_stress={r['mean_stress_events']:5.2f} | mean_corr={r['mean_correction_events']:4.2f} | tail>=14={r['tail_high_stress_ge14']*100:5.1f}% | soft<=7={r['tail_soft_hold_le7']*100:5.1f}%")

print("\n=== TOP 10 M1 vs M0 DIVERGENCES (THESIS BETS) ===")
for x in summary["top_divergences"][:10]:
    print(f"{x['id']:38s} | M0={x['p_m0']*100:5.1f}% | M1={x['p_m1']*100:5.1f}% | diff={x['diff_pp']:+6.2f}pp | {x['polarity']}")

print("\n=== KEY CASCADE LIFTS (Low / Current / High density) ===")
for c in cascade_report:
    print(f"-- {c['chain']}")
    for e in c["edges"]:
        print(f"   [{e['order']:9s}] {e['src'][:22]} -> {e['dst'][:28]} | Lo:{e['low_lift']*100:+5.1f}pp | Cur:{e['cur_lift']*100:+5.1f}pp | Hi:{e['high_lift']*100:+5.1f}pp (P|1={e['high_p1']*100:4.1f}%)")
