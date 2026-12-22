"""Pure CRDT properties, with no network."""
import itertools, random
from pycrdt import Doc, Text

def replica(state=None):
    d = Doc(); t = d.get("quill", type=Text)
    if state:
        d.apply_update(state)
    return d, t

def concurrent_updates():
    base, t = replica(); t += "hello world"
    state = base.get_update(); updates = []
    for op in (lambda t: t.insert(5, " brave"), lambda t: t.insert(5, " new"),
               lambda t: t.__delitem__(slice(0, 5)), lambda t: t.__delitem__(slice(3, 8))):
        d, x = replica(state); before = d.get_state(); op(x); updates.append(d.get_update(before))
    return state, updates

def test_any_delivery_order_converges():
    state, ups = concurrent_updates(); results = set()
    for order in itertools.permutations(ups):
        d, t = replica(state)
        for u in order:
            d.apply_update(u)
        results.add(str(t))
    assert len(results) == 1
    merged = results.pop()
    assert " brave" in merged and " new" in merged

def test_duplicates_are_idempotent():
    state, ups = concurrent_updates()
    a, ta = replica(state); b, tb = replica(state)
    for u in ups:
        a.apply_update(u)
    noisy = ups * 3; random.Random(1).shuffle(noisy)
    for u in noisy:
        b.apply_update(u)
    assert str(ta) == str(tb)
