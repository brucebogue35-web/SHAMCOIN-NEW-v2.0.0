#!/usr/bin/env python3
"""SHAME COIN command line - node, miner and wallet.

SHAME COIN / SHAMEHASH - created and developed by Bruce Bogue.

  python shame.py node   [--port 19420] [--peer http://IP:19420] [--public]
  python shame.py mine   [--intensity 100] [--node URL]     (GPU only)
  python shame.py wallet-manager            (window: create / load wallets anywhere)
  python shame.py wallet create  --file "D:\\My Wallets\\bruce.json" [--password]
  python shame.py wallet load    --file "D:\\My Wallets\\bruce.json"
  python shame.py wallet new     [--name main] [--password]
  python shame.py wallet balance [--name main]
  python shame.py wallet send    --to ADDRESS --amount 1.5 [--fee 0.0001] [--name main]
  python shame.py info
"""

import argparse
import getpass
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from shamecoin import params                       # noqa: E402
from shamecoin.core import Transaction              # noqa: E402
from shamecoin.node import Node, http_json          # noqa: E402
from shamecoin.wallet import Wallet, fmt, parse_amount  # noqa: E402

DEFAULT_NODE = f"http://127.0.0.1:{params.DEFAULT_RPC_PORT}"


def wallet_path(name):
    return os.path.join(HERE, "wallets", f"{name}.json")


def resolve_wallet(a):
    """--file beats --name beats the active (loaded) wallet beats wallets/main.json."""
    from shamecoin import walletstore
    if getattr(a, "file", None):
        return walletstore.normalise(a.file)
    if getattr(a, "name", None):
        return wallet_path(a.name)
    p = walletstore.active_wallet_path()
    if not p:
        sys.exit("No wallet loaded. Run 1_WALLET_MANAGER.bat to create or load one.")
    return p


def cmd_node(a):
    data = a.datadir or os.path.join(HERE, "data", a.network)
    host = "0.0.0.0" if a.public else "127.0.0.1"
    from shamecoin.log import make_log
    Node(data, a.network, host, a.port, a.peer, a.public_url, log=make_log()).start(
        open_browser=a.open, mine=a.mine or a.gpu, intensity=a.intensity)


def _load(a):
    path = resolve_wallet(a)
    if not os.path.exists(path):
        sys.exit(f"No wallet at {path}. Run 1_WALLET_MANAGER.bat to create or load one.")
    pw = getpass.getpass("Wallet password: ") if Wallet.is_encrypted(path) else ""
    try:
        return Wallet.load(path, pw)
    except ValueError:
        sys.exit("Wrong wallet password.")


def _ask_new_password():
    from shamecoin.walletstore import MIN_PASSWORD, check_password
    while True:
        pw = getpass.getpass(f"New wallet password (at least {MIN_PASSWORD} characters, "
                             "any letters/symbols): ")
        try:
            check_password(pw)
        except ValueError as e:
            print(e)
            continue
        if pw == getpass.getpass("Repeat password: "):
            return pw
        print("Passwords do not match - try again.")


def cmd_wallet(a):
    from shamecoin import walletstore
    if a.action == "create":
        if not a.file:
            sys.exit('create needs --file "path where the wallet should be saved"')
        try:
            info = walletstore.create_wallet(a.file, _ask_new_password())
        except (OSError, ValueError) as e:
            sys.exit(str(e))
        print(f"New {params.COIN_NAME} address: {info['address']}")
        print(f"Saved to: {info['path']}  (now the active wallet)")
        print("BACK UP THIS FILE. Anyone with it can spend your SHAME; lose it and the coins are gone.")
        return
    if a.action == "load":
        if not a.file:
            sys.exit('load needs --file "path of your wallet file"')
        try:
            info = walletstore.set_active(a.file)
        except (OSError, ValueError) as e:
            sys.exit(str(e))
        print(f"Loaded wallet {info['path']}")
        print(f"Address: {info['address']}  (miner, balance and send now use this wallet)")
        return
    if a.action == "show":
        p = walletstore.active_wallet_path()
        print(f"Active wallet: {p or '(none)'}")
        if p:
            print(f"Address      : {Wallet.address_of(p)}")
        return
    if a.action == "new":
        try:
            info = walletstore.create_wallet(a.file or wallet_path(a.name or "main"),
                                             _ask_new_password())
        except (OSError, ValueError) as e:
            sys.exit(str(e))
        print(f"New {params.COIN_NAME} wallet saved to {info['path']}  (now the active wallet)")
        print(f"Address: {info['address']}")
        print("BACK UP THIS FILE. Anyone with it can spend your SHAME; lose it and the coins are gone.")
    elif a.action == "address":
        print(Wallet.address_of(resolve_wallet(a)))
    elif a.action == "balance":
        addr = a.address or Wallet.address_of(resolve_wallet(a))
        r = http_json(f"{a.node}/balance/{addr}")
        print(f"Address  : {addr}")
        print(f"Spendable: {r['balance_fmt']}")
        print(f"Immature : {r['immature_fmt']}  (mined coins unlock after "
              f"{params.COINBASE_MATURITY} blocks)")
    elif a.action == "send":
        if not a.to or not a.amount:
            sys.exit("send needs --to ADDRESS and --amount N")
        w = _load(a)
        amount = parse_amount(a.amount)
        fee = parse_amount(a.fee)
        info = http_json(f"{a.node}/balance/{w.address}")
        if info["balance"] < amount + fee:
            sys.exit(f"Insufficient spendable balance: {info['balance_fmt']}")
        tx = Transaction(w.public_key.hex(), a.to, amount, fee, info["next_nonce"], a.memo or "")
        tx.sign(w.private_key, http_json(f"{a.node}/info")["network"])
        try:
            r = http_json(f"{a.node}/tx", tx.to_dict())
        except RuntimeError as e:
            sys.exit(f"Rejected: {e}")
        print(f"Sent {fmt(amount)} to {a.to} (fee {fmt(fee)})")
        print(f"txid: {r['txid']}")


def text_wallet_menu(node):
    """Wallet manager without a window (used if tkinter is unavailable)."""
    from shamecoin import walletstore
    while True:
        p = walletstore.active_wallet_path()
        print(f"\n=== {params.COIN_NAME} Wallet Manager ===")
        print(f"Active wallet: {p or '(none)'}")
        if p:
            print(f"Address      : {Wallet.address_of(p)}")
        print("1) Create new address (choose where to save it)")
        print("2) Load wallet file from any location")
        print("3) Show balance")
        print("4) Quit")
        c = input("Choose 1-4: ").strip()
        try:
            if c == "1":
                path = input(f"Save as [{os.path.join(walletstore.default_save_folder(), 'shame_wallet.json')}]: ").strip() \
                    or os.path.join(walletstore.default_save_folder(), "shame_wallet.json")
                info = walletstore.create_wallet(path, _ask_new_password())
                print(f"Created {info['address']}\nSaved to {info['path']}\nBACK UP THIS FILE.")
            elif c == "2":
                info = walletstore.set_active(input("Path of wallet file: "))
                print(f"Loaded {info['address']}")
            elif c == "3" and p:
                r = http_json(f"{node}/balance/{Wallet.address_of(p)}", timeout=5)
                print(f"Spendable {r['balance_fmt']}   Immature {r['immature_fmt']}")
            elif c == "4":
                return
        except Exception as e:
            print(f"Error: {e}")


def cmd_wallet_manager(a):
    if a.text:
        return text_wallet_menu(a.node)
    try:
        from shamecoin import wallet_gui
    except ImportError:
        print("Window toolkit (tkinter) not available - using the text menu.")
        return text_wallet_menu(a.node)
    wallet_gui.run(a.node)


def cmd_gpu_detect(a):
    from shamecoin import gpu
    rep = gpu.detect()
    print(f"OpenCL (pyopencl) installed : {'yes' if rep['opencl'] else 'NO'}")
    for i, d in enumerate(rep["devices"]):
        print(f"GPU {i}: {d['name']}  [{d['vendor']}]  {d['global_mem_mb']} MB, "
              f"{d['compute_units']} compute units, {d['opencl_version']}")
    if rep["nvidia"]:
        for g in rep["nvidia"]:
            print(f"nvidia-smi : {g['name']}  {g['temp_c']}°C  {g['util_pct']}% busy  "
                  f"{g['power_w']} W  driver {g['driver']}")
    else:
        print("nvidia-smi : not found (temperature guard will have no readings)")
    print(("READY: " if rep["ok"] else "NOT READY: ") + rep["reason"])
    if rep["install_hint"]:
        print(rep["install_hint"])
    if rep["ok"] and a.selftest:
        from shamecoin.gpu import OpenCLEngine, self_test
        ok, msg = self_test(OpenCLEngine(0))
        print(msg)
        if not ok:
            sys.exit(1)
    if not rep["ok"]:
        sys.exit(1)


def cmd_gpu_mine(a):
    from shamecoin import gpu
    from shamecoin.log import make_log
    from shamecoin.winkeep import harden_console_process
    harden_console_process()
    if getattr(a, "wallet", None) and not a.file:
        a.file = a.wallet
    addr = a.address or Wallet.address_of(resolve_wallet(a))
    rep = gpu.detect()                       # GPU must be detected BEFORE any mining
    if not rep["ok"]:
        sys.exit(f"GPU mining refused: {rep['reason']} {rep['install_hint']}".strip())
    log = make_log()
    m = gpu.GpuMiner(a.node, addr, a.intensity, log=log, device_index=a.device, batch=a.batch)
    try:
        m.run()
    except KeyboardInterrupt:
        m.stop()
    log.flush()
    if m.state == "refused":
        sys.exit(1)


def cmd_release(a):
    from shamecoin import release
    if a.action == "verify":
        r = release.verify(HERE)
        for line in (r["problems"] + r["extras"])[:60]:
            print(line)
        print(r["message"])
        sys.exit(0 if r["files_ok"] and (r["signature_ok"] or not r["signed"]) else 1)
    if a.action == "package":                    # public package; signed if Bruce gives his wallet
        w = None
        if a.file or a.sign:
            path = find_developer_wallet(a.file)
            pw = getpass.getpass("Developer wallet password: ") if Wallet.is_encrypted(path) else ""
            try:
                w = Wallet.load(path, pw)
            except ValueError:
                sys.exit("Wrong wallet password.")
            if w.address != params.DEVELOPER_ADDRESS:
                sys.exit(f"That wallet is {w.address}, not the developer wallet {params.DEVELOPER_ADDRESS}.")
        for gh in ([True] if a.github else [False, True]):     # default: both public editions
            folder, zp, r = release.build_public_package(HERE, os.path.join(HERE, "dist"), w, github=gh)
            print(("GitHub public edition: " if gh else "Public package       : ") + zp)
            print("   " + r["message"])
        return
    if a.action == "sign":                       # Bruce only
        path = find_developer_wallet(a.file)
        pw = getpass.getpass("Developer wallet password: ") if Wallet.is_encrypted(path) else ""
        try:
            w = Wallet.load(path, pw)
            d = release.sign(HERE, w)
        except ValueError:
            sys.exit("Wrong wallet password.")
        except PermissionError as e:
            sys.exit(str(e))
        print(f"Signed {params.COIN_NAME} v{params.VERSION} with {d['developer_address']}")
        print(f"Wallet used: {path}")
        print(f"Wrote {release.CHECKSUMS} and {release.SIGNATURE}. Do not change any file after signing.")


def pick_file_window(title):
    try:
        import tkinter
        from tkinter import filedialog
    except ImportError:
        return ""
    root = tkinter.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    p = filedialog.askopenfilename(title=title, filetypes=[("SHAME COIN wallet", "*.json"),
                                                          ("All files", "*.*")])
    root.destroy()
    return p or ""


def find_developer_wallet(entry):
    """Accepts a wallet FILE PATH, or the developer ADDRESS (then searches for its wallet file),
    or nothing (uses the loaded wallet if it is the developer's, otherwise opens a file picker)."""
    from shamecoin import crypto, walletstore
    dev = params.DEVELOPER_ADDRESS
    entry = (entry or "").strip().strip('"').strip()
    if entry and crypto.is_valid_address(entry):
        if entry != dev:
            sys.exit(f"{entry} is not the developer address. Only {dev} can sign a release.")
        print(f"Searching for the wallet file of {dev} ...")
        hits = walletstore.find_wallets_for_address(dev)
        if not hits:
            sys.exit("Could not find a wallet file for that address in the loaded/recent wallets or in\n"
                     "Desktop, Documents and Downloads (including OneDrive). Run the signer again and\n"
                     "enter the wallet FILE path instead, e.g.  C:\\Users\\you\\Desktop\\shame_wallet.json")
        print(f"Found: {hits[0]}")
        return hits[0]
    if entry:
        path = walletstore.normalise(entry)
        if not os.path.isfile(path):
            sys.exit(f"No wallet file at: {path}\nEnter the full path of the wallet .json file, or the "
                     f"developer address {dev}, or press Enter to choose the file in a window.")
        return path
    active = walletstore.active_wallet_path()
    if active and Wallet.address_of(active) == dev:
        print(f"Using the loaded developer wallet: {active}")
        return active
    path = pick_file_window(f"Choose the wallet file for {dev}")
    if not path:
        sys.exit("No wallet chosen. Run again and enter the wallet file path or the developer address.")
    return path

def cmd_info(a):
    i = http_json(f"{a.node}/info")
    for k in ("coin", "algorithm", "developer", "network", "height", "difficulty",
              "network_hashrate", "supply_fmt", "block_reward_fmt", "next_halving_height",
              "mempool", "peers", "tip"):
        print(f"{k:>17}: {i.get(k, '-')}")


def main():
    ap = argparse.ArgumentParser(prog="shame", description=f"{params.COIN_NAME} ({params.ALGORITHM}) "
                                 f"by {params.DEVELOPER}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    n = sub.add_parser("node", help="run a full node")
    n.add_argument("--port", type=int, default=params.DEFAULT_RPC_PORT)
    n.add_argument("--peer", action="append", default=[], help="peer node URL (repeatable)")
    n.add_argument("--public", action="store_true", help="listen on all interfaces (LAN/internet)")
    n.add_argument("--public-url", help="URL other nodes should use to reach you")
    n.add_argument("--network", default="mainnet", choices=list(params.NETWORKS))
    n.add_argument("--datadir")
    n.add_argument("--open", action="store_true", help="open the dashboard in your browser")
    n.add_argument("--mine", action="store_true",
                   help="start GPU mining to the loaded wallet at once (GPU must be detected)")
    n.add_argument("--gpu", action="store_true", help="same as --mine (mining is GPU only)")
    n.add_argument("--intensity", type=int, default=100, help="GPU intensity %% (default 100)")
    n.set_defaults(fn=cmd_node)

    w = sub.add_parser("wallet", help="wallet commands")
    w.add_argument("action", choices=["create", "load", "show", "new", "address", "balance", "send"])
    w.add_argument("--name")
    w.add_argument("--file")
    w.add_argument("--address")
    w.add_argument("--password", action="store_true", help=argparse.SUPPRESS)  # always on now
    w.add_argument("--to")
    w.add_argument("--amount")
    w.add_argument("--fee", default="0.0001")
    w.add_argument("--memo")
    w.add_argument("--node", default=DEFAULT_NODE)
    w.set_defaults(fn=cmd_wallet)

    wm = sub.add_parser("wallet-manager", help="create / load wallets in any folder")
    wm.add_argument("--node", default=DEFAULT_NODE)
    wm.add_argument("--text", action="store_true", help="text menu instead of a window")
    wm.set_defaults(fn=cmd_wallet_manager)

    gd = sub.add_parser("gpu-detect", help="check the GPU is detected and ready for SHAMEHASH")
    gd.add_argument("--selftest", action="store_true", help="also compile + self-test the kernel")
    gd.set_defaults(fn=cmd_gpu_detect)

    for name in ("mine", "gpu-mine"):           # mining is GPU only; both names run the GPU miner
        gm = sub.add_parser(name, help="mine SHAME on the GPU (GPU only, default intensity 100%%)")
        gm.add_argument("--intensity", type=int, default=100)
        gm.add_argument("--device", type=int, default=0, help="GPU number from gpu-detect")
        gm.add_argument("--batch", type=int, help="nonces per GPU launch (auto by default)")
        gm.add_argument("--address")
        gm.add_argument("--file")
        gm.add_argument("--wallet", help="same as --file")
        gm.add_argument("--node", default=DEFAULT_NODE)
        gm.set_defaults(fn=cmd_gpu_mine)

    rl = sub.add_parser("release", help="verify this copy is the official release (or sign it: Bruce only)")
    rl.add_argument("action", choices=["verify", "sign", "package"])
    rl.add_argument("--sign", action="store_true", help="package: sign it (asks for the developer wallet)")
    rl.add_argument("--github", action="store_true", help="package: GitHub-uploadable public edition")
    rl.add_argument("--file", help="developer wallet file path, or the developer address (sign)")
    rl.add_argument("--name")
    rl.set_defaults(fn=cmd_release)

    i = sub.add_parser("info", help="show node / network info")
    i.add_argument("--node", default=DEFAULT_NODE)
    i.set_defaults(fn=cmd_info)

    a = ap.parse_args()
    try:
        a.fn(a)
    except FileNotFoundError as e:                 # friendly message, never a traceback
        sys.exit(f"File not found: {e.filename}")
    except KeyboardInterrupt:
        sys.exit(1)


if __name__ == "__main__":
    main()
