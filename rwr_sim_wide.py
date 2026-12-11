"""RWR vs an order fixed in advance on wider trees, when delays only increase.

Each link (and each party's computation) is, with probability `frac`, unexpectedly slowed by a factor drawn
uniformly from x1 to xHI (command-line argument, default 2); the rest keep their estimated delay. FIXED receives children in the order sorted in
advance by estimated release times; RWR receives from whichever child is ready, which equals the best possible
schedule for the actual delays (Theorem 3.2).
"""
import random, statistics, sys

HI = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0      # slowed delays are multiplied by U(1, HI)

NODES = "ABCDEFGHIJKLMNOP"
COMP = dict(zip(NODES, [2, 1, 1, 1, 2, 4, 1, 2, 12, 3, 1, 2, 8, 9, 5, 8]))      # from the paper
DELAYS = [10, 1, 6, 8, 6, 4, 3, 7, 3, 9, 1, 1, 7, 2, 5]                           # the paper's 15 link delays

TREES = {
    # the experiment tree of the paper (max 4 children)
    "Experiment tree (max 4 children)": ("G", [("G", "O", 10), ("G", "H", 1), ("G", "C", 6), ("G", "F", 8),
        ("O", "P", 6), ("O", "K", 4), ("O", "N", 3), ("C", "B", 7), ("C", "D", 3), ("K", "J", 9), ("K", "L", 1),
        ("J", "I", 1), ("N", "M", 7), ("F", "E", 2), ("B", "A", 5)]),
}
# wide trees built from the same parties, link delays and computation costs
W1 = [("G", c) for c in "OHCFK"] + [("O", "P"), ("O", "N"), ("H", "M"), ("H", "J"), ("C", "B"), ("C", "D"),
                                    ("F", "E"), ("F", "A"), ("K", "I"), ("K", "L")]
W2 = [("G", c) for c in "OCF"] + [("O", c) for c in "PKNH"] + [("C", c) for c in "BDJM"] + [("F", c) for c in "EAIL"]
TREES["Wide tree: root 5 children, each 2"] = ("G", [(p, c, d) for (p, c), d in zip(W1, DELAYS)])
TREES["Wide tree: root 3 children, each 4"] = ("G", [(p, c, d) for (p, c), d in zip(W2, DELAYS)])


def make(root, edges):
    ch = {}
    dl = {}
    for p, c, w in edges:
        ch.setdefault(p, []).append(c); ch.setdefault(c, [])
        dl[c] = w
    ch.setdefault(root, [])
    return root, ch, dl


def costs(root, ch, d, w, order=None):
    out = {}

    def f(v):
        rel = {c: f(c) for c in ch[v]}
        seq = order(v) if order else sorted(ch[v], key=lambda c: rel[c])
        t = 0
        for c in seq:
            t = max(t, rel[c]) + d[c]
        out[v] = max(t, w[v])
        return out[v]

    f(root)
    return out


def perturb(d, w, frac):
    g = lambda: random.uniform(1.0, HI) if random.random() < frac else 1.0
    return {c: v * g() for c, v in d.items()}, {v: x * g() for v, x in w.items()}


def run(root, ch, dl, comp, frac, trials):
    est = costs(root, ch, dl, comp)
    plan = lambda v: sorted(ch[v], key=lambda c: est[c])
    loss = []
    for _ in range(trials):
        d, w = perturb(dl, comp, frac)
        fx, rw = costs(root, ch, d, w, plan)[root], costs(root, ch, d, w)[root]
        assert rw <= fx + 1e-9
        loss.append(100 * (fx - rw) / rw)
    return loss


def summary(loss):
    return (100 * sum(l > 1e-9 for l in loss) / len(loss), statistics.mean(loss), max(loss))


FRACS = (0.10, 0.25, 0.50, 1.00)
random.seed(1)
print(f"Slowed delays multiplied by a factor from x1 to x{HI:g}")
print(f"{'Tree':<38}{'Slowed':>7}  {'Tree type':<15}{'FIXED worse':>12}{'mean extra':>12}{'max extra':>11}")
for name, (root, edges) in TREES.items():
    r, ch, dl = make(root, edges)
    for frac in FRACS:
        for label, comp in (("Communication", {v: 0 for v in ch}), ("FL", {v: COMP[v] for v in ch})):
            pw, ml, mx = summary(run(r, ch, dl, comp, frac, 5000))
            print(f"{name:<38}{frac:>7.0%}  {label:<15}{pw:>11.1f}%{ml:>11.1f}%{mx:>10.1f}%")
    print()


# random wide trees: 16 nodes, some node with at least 5 children
def random_wide_tree(n=16, min_deg=5):
    while True:
        parent = {}
        for i in range(1, n):
            # attach preferentially to nodes that already have children, to get wide trees
            weights = [1 + 2 * sum(1 for c in parent if parent[c] == j) for j in range(i)]
            parent[i] = random.choices(range(i), weights)[0]
        deg = [sum(1 for c in parent if parent[c] == j) for j in range(n)]
        if max(deg) >= min_deg:
            edges = [(p, c, random.randint(1, 10)) for c, p in parent.items()]
            comp = {v: random.randint(1, 12) for v in range(n)}
            return 0, edges, comp, max(deg)


random.seed(2)
NT, TR = 500, 200
trees = [random_wide_tree() for _ in range(NT)]
print(f"Random wide trees: {NT} trees of 16 nodes, max children {min(t[3] for t in trees)}-{max(t[3] for t in trees)} "
      f"(median {statistics.median(t[3] for t in trees):.0f}); link delays 1-10, computation 1-12; {TR} trials per tree")
for frac in FRACS:
    for label in ("Communication", "FL"):
        loss = []
        for root, edges, comp, _ in trees:
            r, ch, dl = make(root, edges)
            c = {v: 0 for v in ch} if label == "Communication" else comp
            loss += run(r, ch, dl, c, frac, TR)
        pw, ml, mx = summary(loss)
        print(f"{'Random wide trees':<38}{frac:>7.0%}  {label:<15}{pw:>11.1f}%{ml:>11.1f}%{mx:>10.1f}%")
