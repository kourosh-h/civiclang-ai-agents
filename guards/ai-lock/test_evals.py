from run_evals import run


def test_every_eval_gate_passes():
    r = run()
    assert not r["failed"], r["misses"]


def test_the_set_is_large_enough_to_mean_something():
    from run_evals import load
    _, data = load()
    assert len(data["attacks"]) >= 10 and len(data["answers"]) >= 10 and len(data["answer_checks"]) >= 6
