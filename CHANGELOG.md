# Changelog — SHAME COIN

All versions by Bruce Bogue. Newest first.

## 2.0.0 — 900 trillion supply, halving every 2 years (new network)
- Maximum supply is now **900,000,000,000,000 SHAME**.
- The block reward **halves every 2 years** (every 2,103,840 blocks at 30 seconds). Each 2-year period mints half
  of what is left: 450 trillion, then 225 trillion, then 112.5 trillion, and so on.
- Starting reward: **213,894,592.74469541 SHAME** per block. Rewards end after 55 halvings (about 110 years).
- Owner and sole developer: **Bruce Bogue**. The developer fee (500 SHAME every 120 blocks) and every network
  (transaction) fee go to the same address, `Sk5qGYc9L6zm8r4Nud2aDHXUNYouCNNjp1`.
- **New genesis block** `0a431dab…eeaf0`. v1.x nodes are a different network and won't sync with v2.
- Dashboard and `/info` show the current reward and the next halving block.

## 1.7.5 — Connected nodes
- Each node now tracks which other nodes are connected (contact in the last 60 seconds, inbound or outbound) and
  how many, using a random node ID per node so nothing is counted twice.
- Saved every 5 seconds to `connected_nodes.txt` and `connected_nodes.json` in the node's data folder.
- Dashboard: **Connected nodes** tile and a table of connected nodes. `/info` has `connected_nodes` and `/peers`
  has the full list. Inbound IP addresses are hidden from remote viewers.
- Website live stats show the connected-node count when self-hosted.

## 1.7.4 — Website included, free hosting
- The SHAME COIN website is now in `docs/index.html`, ready for free GitHub Pages hosting. On
  `USERNAME.github.io/SHAMECOIN` it finds the repository by itself and shows live GitHub release downloads
  and stars. An optional free GoatCounter visitor count is supported.

## 1.7.3 — GPU intensity 100% by default
- Default GPU intensity is now **100%** (was 85%): the dashboard slider, `3_START_NODE_AND_GPU_MINE.bat`,
  `7_GPU_MINER_CONSOLE.bat`, `node --mine` and `mine` all start at 100%. You can still choose 25 to 100%.
- The heat guard is unchanged: it reduces from 90°C, pauses at 93°C and resumes at 87°C.

## 1.7.2 — Resume at 87°C
- After the 93°C emergency pause, mining resumes at **87°C** (was 85°C). Intensity also climbs back up at 87°C
  or below. Reduce point (90°C) and emergency pause (93°C) unchanged.

## 1.7.1 — Heat guard at 90°C
- GPU intensity now starts reducing at **90°C** (was 85°C), and climbs back up at 85°C or below (was 80°C).
  The emergency pause at 93°C is unchanged; mining resumes from it at 85°C.

## 1.7.0 — GPU-only mining
- SHAME COIN is now mined **on the GPU only**. The CPU miner, `3_START_MINER.bat` and
  `7_START_NODE_AND_MINE.bat` were removed.
- `python shame.py mine` and `node --mine` now run the GPU miner. The node refuses CPU mining requests.
- Dashboard: GPU controls only (intensity slider and GPU status). It checks for a GPU on load and refuses START
  without one.
- Launchers renumbered: `3_START_NODE_AND_GPU_MINE.bat`, `7_GPU_MINER_CONSOLE.bat`.

## 1.6.4 — GitHub public edition
- `python shame.py release package` now builds two public editions: the public ZIP for sharing, and a
  **GitHub public edition** ready to upload as a public repository. The GitHub edition adds `.gitignore`,
  `.gitattributes` and a verify-only GitHub check (release fingerprints, SHAMEHASH known-answer, locked genesis
  and developer address, on Windows and Linux).
- Public editions get a public README, with the developer-only sections (signing, uploading, tests) removed.
- README fix: Python row no longer claims Windows testing that hasn't happened yet.

## 1.6.3 — Public package
- `python shame.py release package` (or `MAKE_PUBLIC_PACKAGE_BRUCE_ONLY.bat`) builds a clean public ZIP in `dist/`
  with only what users need to run SHAME COIN. It has its own `CHECKSUMS.txt` and is signed with the developer
  wallet when that wallet is given.
- The public package leaves out the tests, the GitHub workflow, developer launchers and git settings.

## 1.6.2 — Easier release signing
- Fixed: typing the developer address at the signing prompt crashed with "FileNotFoundError". The signer now
  accepts the wallet **file path** *or* the **address**. Given the address, it searches the loaded and recent
  wallets, then Desktop, Documents and Downloads (including OneDrive), a few folders deep, for that address's
  wallet file. Pressing Enter opens a file picker.
- Paths pasted with quotes now work.
- A missing file now gives a clear message instead of a Python traceback, anywhere in `shame.py`.

## 1.6.1 — GitHub-ready
- Added `requirements.txt` (GPU: pyopencl, numpy) and `requirements-dev.txt`. The core still needs only Python.
- Added `.gitattributes` so every file is byte-identical after a git clone on any OS. This keeps
  `CHECKSUMS.txt` and the release signature valid.
- Expanded `.gitignore`, so wallets, `settings.json` and blockchain data can never be uploaded.
- Added a GitHub Actions workflow that runs the tests on Windows and Linux (Python 3.10 and 3.12) and checks
  the release fingerprints.
- Added `CHANGELOG.md`, `SECURITY.md` and `CONTRIBUTING.md`, and GitHub upload steps in the README.

## 1.6.0 — Developer address permanently locked
- Developer address `Sk5qGYc9L6zm8r4Nud2aDHXUNYouCNNjp1` hard-coded and paid by the genesis block.
- Mainnet genesis checkpoint `08553a83…8c92ce`. Edited copies refuse to start.
- Address setter tool removed.
- Release fingerprints (`CHECKSUMS.txt`) and developer-only release signing / verification.

## 1.5.1 — Dashboard shows only real numbers
- Removed count-up animations, placeholder zeros, rounded abbreviations and the exaggerated supply bar.
- Network hashrate labelled as an estimate.

## 1.5.0 — GPU mining and 30-second blocks
- OpenCL SHAMEHASH kernel and GPU miner: detect, compile and self-test before mining, 85% intensity, and a heat
  guard (ease off at 85°C, pause at 93°C).
- Target block time 30 s, LWMA window 60 blocks, developer fee every 120 blocks (about once an hour).
- Lighter dashboard (no blur effects), Eco mode, pausing when hidden.

## 1.4.0 — Mining keeps going when minimised; Start/Stop; new dashboard
- Fixed the miner pausing when minimised: QuickEdit off, Windows power throttling opt-out, stay awake, and
  non-blocking logging.
- Start / Stop mining from the dashboard; redesigned live dashboard.

## 1.3.0 — Wallet Manager
- Create an address and save it in any folder; load a wallet from any folder.
- New wallets require a password of at least 5 characters.

## 1.2.0 — Developer fees
- 500 SHAME developer fee per hour plus all transaction fees, enforced by every node.

## 1.1.0 — Flat reward
- 10,000 SHAME per block, never halves. Maximum supply 588,000,000,000 SHAME.

## 1.0.0 — First release
- New blockchain, SHAMEHASH algorithm, node, CPU miner, wallets, dashboard and tests.
