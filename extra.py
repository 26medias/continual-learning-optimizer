"""Follow-up methods share the exact pretraining checkpoints and data streams."""

from language import np, json, torch, OUT, CACHE, SEEDS, book, pair, Writer, adapt
from report import report


def run():
    torch.set_num_threads(4)
    torch.backends.cuda.matmul.allow_tf32 = False
    books = [book(i, "cuda") for i in [1342, 5097]]
    methods = ["two", "three", "two-mix05"] + [
        "replay-" + str(x) for x in [0.5, 1, 2, 3, 5, 7.5, 10, 15, 30]
    ]
    for seed in SEEDS:
        for direct in [0, 1]:
            net = Writer().cuda()
            _, new, old, ta, tb = pair(seed, direct, books)
            base = torch.load(
                CACHE / f"model-{seed}-{direct}.pt", map_location="cuda", weights_only=True
            )
            ref = json.loads((OUT / f"run-{seed}-{direct}.json").read_text())["plain"]["scores"][
                "0"
            ]
            results = {}
            for method in np.random.default_rng(seed * 131 + direct).permutation(methods):
                net.load_state_dict(base)
                trial = adapt(net, str(method), new, old, ta, tb)
                np.testing.assert_allclose(trial["scores"][0], ref, atol=2e-6)
                results[str(method)] = trial
            (OUT / f"extra-{seed}-{direct}.json").write_text(
                json.dumps(results, allow_nan=False, separators=(",", ":")) + "\n"
            )
            print(seed, direct, flush=True)
    report(True)


if __name__ == "__main__":
    run()
