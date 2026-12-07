#!/usr/bin/env python3
"""kernel_direct.py NAME EXPORT BUDGET_SECONDS OUT_JSON

A measurement, not a verdict. Starts ONE checker directly on one export and reports how it ended.

Lean's judge (`lake comparator --paranoid`) runs the five checkers a release bundles one after another and then
Lean's own kernel, in one process, and has no option that leaves any of them out. On a large export that does not
fit one hosted job. This script starts one of them the way the judge does, with nothing else after it: the same
program, the same arguments, the same sandbox. All three are read from the release's own source
(Lake/CLI/Check.lean of Lean 4.36.0: `bundledKernels`, `runExternalKernel`, `runBuiltinKernel`,
`buildSandboxArgs`), and the workflow's control shows that, started so, each accepts a good export and none
accepts a false one.

NAME is one of the judge's own names for a checker: "Lean paranoid", "lean4lean", "nanoda", "con-leche",
"con-ron", "Lean default". The environment gives AXIOMS (a JSON list, for the configuration file that the judge
writes for every checker and hands to nanoda) and optionally EXPECT (`accept`: exit code 0; `reject`: the checker
ended by itself with another code). With EXPECT the script exits 1 when the expectation is not met; without it,
it exits 0 whatever the checker found.

As the judge does, it reads the checker's exit code and nothing the checker prints: 0 is "accepts", anything else
is "rejected". Where setup.sh made a control group (PG_CGROUP), the checker runs inside it."""
import hashlib, json, os, shutil, signal, subprocess, sys, tempfile, time

# name: (program in the release's bin directory, the arguments before the last). The last argument is the export,
# or for a name that holds "noda" the configuration file. `bundledKernels` and `runBuiltinKernel`.
KERNELS = {
    "Lean paranoid": ("leanchecker-paranoid", ["--silent", "--from-export"]),
    "lean4lean": ("lean4lean", ["--import"]),
    "nanoda": ("nanoda_bin", []),
    "con-leche": ("con-leche", []),
    "con-ron": ("con-ron", []),
    "Lean default": ("leanchecker", ["--silent", "--from-export"]),
}
CGROUP = os.environ.get("PG_CGROUP", "")


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""): h.update(block)
    return h.hexdigest()


def group_number(name, word):
    try:
        for line in open(os.path.join(CGROUP, name)):
            if word is None: return int(line.strip())
            if line.split()[0] == word: return int(line.split()[1])
    except (OSError, ValueError, IndexError): pass
    return None


def command(name, export, config, prefix, bwrap):
    """The whole command line, as `sandboxSpawnArgs` builds it for `runExternalKernel`: `env -i bwrap ...`."""
    program, args = KERNELS[name]; exe = os.path.join(prefix, "bin", program)
    last = config if "noda" in name else export
    return ["env", "-i", bwrap, "--ro-bind", "/", "/", "--tmpfs", "/home", "--tmpfs", "/root", "--tmpfs", "/run/user", "--tmpfs", "/tmp", "--dir", "/tmp/home",
            "--dev", "/dev", "--proc", "/proc", "--clearenv", "--tmpfs", "/run", "--tmpfs", "/var",
            "--ro-bind", config, config, "--ro-bind", export, export, "--ro-bind", exe, exe, "--ro-bind", prefix, prefix,
            "--setenv", "LEAN_ABORT_ON_PANIC", "1", "--setenv", "HOME", "/tmp/home", "--unshare-all", "--die-with-parent", "--new-session",
            "--chdir", tempfile.gettempdir(), "--", exe] + args + [last]


def main():
    if len(sys.argv) != 5 or sys.argv[1] not in KERNELS: sys.exit(__doc__)
    name, export, budget, out = sys.argv[1], os.path.realpath(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    axioms = json.loads(os.environ["AXIOMS"]); expect = os.environ.get("EXPECT", "")
    assert expect in ("", "accept", "reject") and isinstance(axioms, list) and all(isinstance(a, str) for a in axioms)
    assert os.path.isfile(export), "no such export: " + export
    prefix = os.path.dirname(os.path.dirname(os.path.realpath(shutil.which("lake")))); bwrap = shutil.which("bwrap")
    assert bwrap and os.path.isfile(os.path.join(prefix, "bin", KERNELS[name][0])), "bwrap or the checker's program is not on this machine"
    # The configuration file, key for key as `runExternalKernel` writes it.
    fd, config = tempfile.mkstemp(prefix="pg-kernel-", suffix=".json")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump({"use_stdin": False, "export_file_path": export, "permitted_axioms": axioms, "unpermitted_axiom_hard_error": False,
                   "num_threads": 4, "nat_extension": True, "string_extension": True}, f, separators=(",", ":"))
    cmd = command(name, export, config, prefix, bwrap)
    if CGROUP: cmd = ["bash", "-c", 'echo $$ | sudo -n tee "$0/cgroup.procs" > /dev/null && exec "$@"', CGROUP] + cmd
    killed_before = group_number("memory.events", "oom_kill"); t0 = time.time(); stopped = False
    p = subprocess.Popen(cmd, cwd=tempfile.gettempdir(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    # While the checker runs, the control group's memory is read twice a second: the largest reading is this run's
    # own peak (the group's own `memory.peak` is of everything that ever ran in it on this machine).
    # Where the group may swap (the swap measurement lets it), the swap it holds is read too: what a checker needs
    # is the two together. With PROGRESS set, a line a minute goes to the log, so a job that is cut off leaves figures.
    most = None; most_swap = None; most_both = None; said = t0; mib = lambda n: "?" if n is None else str(n >> 20)
    while True:
        try: o, e = p.communicate(timeout=0.5); rc = p.returncode; break
        except subprocess.TimeoutExpired:
            now = group_number("memory.current", None); swap = group_number("memory.swap.current", None)
            if now is not None:
                most = now if most is None else max(most, now)
                both = now + (swap or 0); most_both = both if most_both is None else max(most_both, both)
            if swap is not None: most_swap = swap if most_swap is None else max(most_swap, swap)
            if os.environ.get("PROGRESS") and time.time() - said >= 60:
                said = time.time()
                print("at %6.0f s: memory %s MiB, swap %s MiB; the most of the two together so far %s MiB" % (said - t0, mib(now), mib(swap), mib(most_both)), flush=True)
            if time.time() - t0 < budget: continue
            stopped = True
            try: os.killpg(p.pid, signal.SIGKILL)
            except (ProcessLookupError, PermissionError): pass
            o, e = p.communicate(); rc = None; break
    seconds = round(time.time() - t0, 1); os.unlink(config)
    killed_after = group_number("memory.events", "oom_kill")
    text = lambda b: (b or b"").decode("utf-8", "replace")
    report = {"kind": "a measurement, not a verdict", "checker": name, "started": "directly, with the judge's command and sandbox",
              "arguments": [KERNELS[name][0]] + KERNELS[name][1] + ["<configuration file>" if "noda" in name else "<export>"],
              "exit_code": rc, "outcome": "stopped at the budget" if stopped else "accepts" if rc == 0 else "rejected",
              "stopped_at_budget": stopped, "seconds": seconds, "budget_seconds": budget,
              "export_bytes": os.path.getsize(export), "export_sha256": sha_file(export),
              # The largest of the readings of the control group's memory taken while this checker ran.
              "memory_seen_bytes": most,
              # The largest readings of the swap the group held, and of memory and swap together (None: not readable).
              "swap_seen_bytes": most_swap, "memory_and_swap_seen_bytes": most_both,
              "swap_max": (open(os.path.join(CGROUP, "memory.swap.max")).read().strip() if CGROUP and os.path.exists(os.path.join(CGROUP, "memory.swap.max")) else None),
              # The control group's own peak, which is of everything that ever ran in it on this machine.
              "memory_peak_bytes": group_number("memory.peak", None) if CGROUP else None, "memory_max": (open(os.path.join(CGROUP, "memory.max")).read().strip() if CGROUP else None),
              "oom_kill": None if killed_before is None or killed_after is None else killed_after - killed_before,
              "stdout_bytes": len(o or b""), "stderr_bytes": len(e or b""), "stdout_tail": text(o)[-1500:], "stderr_tail": text(e)[-1500:]}
    json.dump(report, open(out, "w", encoding="utf-8"), indent=1)
    print(json.dumps(report, indent=1))
    met = {"": True, "accept": rc == 0, "reject": rc not in (0, None) and not report["oom_kill"]}[expect]
    if not met: print("EXPECTATION NOT MET: wanted %s" % expect)
    sys.exit(0 if met else 1)


if __name__ == "__main__":
    main()
