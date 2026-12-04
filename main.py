import json
import math
import os
import sys

# Ensemble of projection-model parameter sets fitted offline on the practice
# snapshots (leave-one-snapshot-out validated). Each member projects a game's
# 30-day cumulative visits from a spike-robust level and a shrunk log-slope,
# with growth decaying toward the platform drift at a staying-power rate.
CONFIGS = json.loads("""[{"wl": 0.6633902520632922, "w3": 0.10388745934421825, "w7": 0.23272228859248958, "slope": "slr", "shrinkk": 2.367290780381659, "gw": 0.7870078759002654, "gcap": 0.1603063148089609, "p0": 0.8980498069283922, "p1": 0.1589296470569775, "p2": 0.12359421918147799, "a": 2.4781818831547664, "b": 1.9897382427972472, "c": 2.319498857922703, "d": 4.290031108505289, "e": 3.7046860212147976, "spk0": 0.25174216488806356, "j": 2.3563806736870005, "j0": 1.9283333482504168, "f": -0.2924916799491797, "g": 0.11544556999810274, "h": -0.5215403549336455, "i": 0.052558872226090125, "k1": -1.048527478022415, "k2": 3.02667119806754, "k3": 0.4086014422688615, "k4": 0.6604396033106918, "edrift": 0.8742078728795264, "tscale": 0.8677251108156578, "minexp": 0.045463347616845534, "spike_exclude": true}, {"wl": 0.30438892189738037, "w3": 0.5677356157277467, "w7": 0.12787546237487302, "slope": "sl", "shrinkk": 5.5862403523451185, "gw": 0.6620105479319207, "gcap": 0.21762576390825317, "p0": 0.9204791208021857, "p1": 0.05907696776654943, "p2": -0.01694320409947829, "a": 3.124694214323243, "b": 1.1406947447938975, "c": -0.1725083892306778, "d": 0.5761133342674407, "e": 1.2146192256716222, "spk0": 0.41249111581414366, "j": 2.3725425060249092, "j0": 1.6092699812703573, "f": -0.9239930688590473, "g": -0.9207586308453735, "h": 0.5597262971538592, "i": -0.8292628191992535, "k1": 0.42299713554940244, "k2": 4.225357305326305, "k3": 1.5720589768427278, "k4": 0.2825743324052752, "edrift": 0.8811431665160911, "tscale": 0.5173782057989902, "minexp": 0.15867826383475778, "spike_exclude": true}, {"wl": 0.5369173563152725, "w3": 0.1901922984948711, "w7": 0.27289034518985644, "slope": "sl", "shrinkk": 11.700183917194458, "gw": 0.6534519028861934, "gcap": 0.3663425830751338, "p0": 0.9694605430309158, "p1": 0.08491571933272866, "p2": -0.010230867874780489, "a": 3.5418674285145015, "b": 0.6233824461585773, "c": 0.027899216397990312, "d": 3.5290380773303722, "e": 3.8537069065837337, "spk0": 0.21144931406328393, "j": 3.1974545675489088, "j0": 1.8693864138826077, "f": -1.2818565045991073, "g": -0.6299223223475712, "h": -0.24671769175542335, "i": -0.3265355549668414, "k1": 1.4042737405205648, "k2": 0.8358762983039234, "k3": 1.2349507746476336, "k4": -0.48159638313137165, "edrift": 0.902741204899459, "tscale": 1.3341955671815593, "minexp": 0.08760215445208441, "spike_exclude": true}, {"wl": 0.6816582251210053, "w3": 0.26352265007452436, "w7": 0.054819124804470376, "slope": "sl", "shrinkk": 10.104498826456725, "gw": 0.8397470285906607, "gcap": 0.3616140416729078, "p0": 0.8691649692049493, "p1": 0.0827197412236958, "p2": 0.11465550754906285, "a": 3.841584566592165, "b": 1.064927621488077, "c": -0.8816247004840632, "d": 1.0302053606826536, "e": 4.551574432834248, "spk0": 0.4663676884584995, "j": 0.789415336479609, "j0": 0.6518677464518849, "f": -1.2729029011184145, "g": -0.7025576319894622, "h": 0.5055183603603721, "i": -0.2967450926018974, "k1": 0.3671026294227775, "k2": 2.1437083928585094, "k3": 1.9944368067469411, "k4": 0.2730077016261201, "edrift": 0.8801114579871588, "tscale": 1.141629088458611, "minexp": 0.14139143607031981, "spike_exclude": true}, {"wl": 0.5175047385064099, "w3": 0.15740320530685367, "w7": 0.3250920561867364, "slope": "slr", "shrinkk": 1.754293686432801, "gw": 0.6392241897025079, "gcap": 0.153681673488946, "p0": 0.9297436496954313, "p1": 0.11992447779435918, "p2": 0.1081483722818166, "a": 3.8079279324035764, "b": -0.9371450676285973, "c": -0.5948576604336661, "d": 0.32861930299483766, "e": 0.3999125833611872, "spk0": 0.2684633529082777, "j": 0.979471771954679, "j0": 0.9468426594573404, "f": -0.7230668330287848, "g": 0.13667747699595556, "h": 0.43585434988142246, "i": 1.1951949285733883, "k1": 0.21113523141805235, "k2": 2.750577115161316, "k3": 0.490538468560493, "k4": 0.012888175014693193, "edrift": 0.903313371260267, "tscale": 0.9416064778846998, "minexp": 0.21586583452605648, "spike_exclude": true}, {"wl": 0.6864557944532129, "w3": 0.3929449931508865, "w7": 0.05, "slope": "sl", "shrinkk": 4.0698144139351955, "gw": 0.9541506557794042, "gcap": 0.19938571114033313, "p0": 0.9100684142835203, "p1": 0.1474385860214236, "p2": 0.0273432192370774, "a": 3.791179498151878, "b": 1.7441489800070809, "c": 0.17829524684472697, "d": 1.823103136662632, "e": 3.3059938428599582, "spk0": 0.3269047507253233, "j": 0.28843253646332956, "j0": 0.9040055581451361, "f": 0.24899497538925353, "g": 0.9286757956126581, "h": 0.8253060897280231, "i": 0.3864323031104413, "k1": 1.2295518079927614, "k2": 0.8503686876990701, "k3": -1.7879850040574365, "k4": -1.2767177925995643, "edrift": 0.8983873165168079, "tscale": 0.8587239317020388, "minexp": 0.04925771527349432, "spike_exclude": true}, {"wl": 0.35693118122606227, "w3": 0.42823331671223563, "w7": 0.2148355020617021, "slope": "slw", "shrinkk": 4.493695338405265, "gw": 0.8150360843840754, "gcap": 0.12885669366763933, "p0": 0.9307764885688489, "p1": 0.19137809451960955, "p2": 0.1954794962256154, "a": 4.166604699185785, "b": 1.9695061968401943, "c": 1.2318399922469263, "d": 4.109807223249147, "e": 3.10482208752082, "spk0": 0.20670643213235815, "j": 3.303505253063822, "j0": 1.6775290092240576, "f": -0.647205961759209, "g": 0.6867552501082681, "h": -0.9467647011348193, "i": 0.2951875744707526, "k1": 0.7670582097664336, "k2": 4.927707305770637, "k3": 0.11919514217627158, "k4": 0.21982436098524039, "edrift": 0.9042699904338701, "tscale": 1.4934327888892254, "minexp": 0.06602424863733844, "spike_exclude": true}, {"wl": 0.6043330667662047, "w3": 0.21988027931939683, "w7": 0.1757866539143985, "slope": "slw", "shrinkk": 4.080885315918259, "gw": 0.6822344281420061, "gcap": 0.21311573093203323, "p0": 0.9595739097232052, "p1": 0.11393203597427015, "p2": 0.19120638629291548, "a": 3.1874505924181653, "b": 1.6082981104452774, "c": 1.6786608849339206, "d": 0.02183063147187525, "e": 2.9923726200394545, "spk0": 0.26863496666699604, "j": 0.7447552008265492, "j0": 1.2089755904949975, "f": -1.0993829309478544, "g": -0.7031080401114607, "h": -0.34930533093380034, "i": -0.816075624275869, "k1": 1.0177170934407895, "k2": 4.913949276911132, "k3": -0.28443533139922916, "k4": -1.1034969865241444, "edrift": 0.9089771140037259, "tscale": 1.0254262731761068, "minexp": 0.2080364203853826, "spike_exclude": true}, {"wl": 0.5808579206546839, "w3": 0.3329116419256223, "w7": 0.08623043741969383, "slope": "slr", "shrinkk": 1.5309128724662848, "gw": 0.9266962081882167, "gcap": 0.37879904820334914, "p0": 0.8868509163977658, "p1": 0.035511902476808514, "p2": -0.011399784389627618, "a": 2.1287504546644325, "b": 1.6703777524392422, "c": 0.760665044004301, "d": 0.9477008308030639, "e": 4.408414138403881, "spk0": 0.30102058092267475, "j": 0.21795596847725163, "j0": 1.4712550166767007, "f": -1.1244456935403049, "g": 0.5903499651387727, "h": 1.4511034135019507, "i": -0.5959903840105137, "k1": 2.4263766976926853, "k2": 3.1638547776216446, "k3": 1.3642394815366465, "k4": -1.7139739778446188, "edrift": 0.8980260662853058, "tscale": 0.944373700488751, "minexp": 0.21916310074455544, "spike_exclude": true}, {"wl": 0.2983547789609043, "w3": 0.2608618033348731, "w7": 0.4407834177042227, "slope": "slw", "shrinkk": 4.087333401983135, "gw": 0.5706099868713779, "gcap": 0.18107651320926393, "p0": 0.9396876255261509, "p1": 0.16398643560865822, "p2": 0.17098858934646888, "a": 4.5433534407000415, "b": 0.47861277526440826, "c": -0.40888560091421355, "d": 5.160306372207938, "e": 2.994328354484481, "spk0": 0.4353994864129205, "j": 0.4705646378844248, "j0": 1.5374986516933793, "f": -1.0007598321330764, "g": -0.43087246432903437, "h": -0.27894084121712903, "i": 0.7228288368122893, "k1": 0.06142849719180621, "k2": 2.6532867716118584, "k3": 0.024920750443621742, "k4": 0.8780130844577871, "edrift": 0.8865068801000582, "tscale": 1.3111294899569264, "minexp": 0.12188591408473809, "spike_exclude": true}]""")
W = [1.0 / math.log2(i + 2) for i in range(10)]
EMPTY_DRIFT = 0.89
TSCALE = 1.0
MIN_EXP = 0.1


def median(xs):
    if not xs:
        return 0.0
    s = sorted(xs)
    n = len(s)
    if n % 2:
        return s[n // 2]
    return 0.5 * (s[n // 2 - 1] + s[n // 2])


def pct_rank(values):
    order = sorted(range(len(values)), key=lambda i: (values[i], i))
    out = [0.5] * len(values)
    n = len(values)
    for rank, i in enumerate(order):
        out[i] = rank / (n - 1) if n > 1 else 0.5
    return out


def slope_log(d, wexp=1.0):
    n = len(d)
    if n < 2:
        return 0.0
    ys = [math.log(x + 1.0) for x in d]
    ws = [wexp ** i for i in range(n)]
    sw = sum(ws)
    mx = sum(w * i for i, w in enumerate(ws)) / sw
    my = sum(w * y for w, y in zip(ws, ys)) / sw
    den = sum(w * (i - mx) ** 2 for i, w in enumerate(ws))
    if den <= 0:
        return 0.0
    return sum(w * (i - mx) * (ys[i] - my) for i, w in enumerate(ws)) / den


def analyze(games):
    ratios = []
    for g in games:
        try:
            visits = float(g.get("visits") or 0)
            d = [float(x) for x in (g.get("daily_visits") or [])]
        except (TypeError, ValueError):
            continue
        if visits >= 25000 and len(d) >= 14:
            a = sum(d[:7])
            b = sum(d[-7:])
            if a > 0:
                ratios.append(b / a)
    drift = median(ratios) if ratios else 1.0
    gp = max(-0.06, min(0.06, drift ** (1.0 / 7.0) - 1.0)) if drift > 0 else 0.0

    elig = []
    for g in games:
        try:
            visits = float(g.get("visits") or 0)
        except (TypeError, ValueError):
            continue
        if visits < 25000 and g.get("id") is not None:
            elig.append(g)
    favs = []
    sess = []
    for g in elig:
        try:
            visits = float(g.get("visits") or 0)
            favs.append(float(g.get("favorites") or 0) / max(1.0, visits))
            sess.append(float(g.get("avg_session_min") or 0))
        except (TypeError, ValueError):
            favs.append(0.0)
            sess.append(0.0)
    pf = pct_rank(favs)
    ps = pct_rank(sess)

    rows = []
    for idx, g in enumerate(elig):
        try:
            d = [float(x) for x in (g.get("daily_visits") or [])]
            visits = float(g.get("visits") or 0)
        except (TypeError, ValueError):
            continue
        dsr = g.get("days_since_release")
        if isinstance(dsr, (int, float)) and 1 <= int(dsr) < len(d):
            active = d[len(d) - int(dsr):]
        else:
            active = d[:]
        if not active or sum(active) <= 0:
            continue
        n = len(active)
        age = float(dsr) if isinstance(dsr, (int, float)) and dsr else 14.0
        jump = 1.0
        spike_start = None
        for i in range(4, n):
            prior = median(active[max(0, i - 7):i])
            if prior > 0 and active[i] / prior > jump:
                jump = active[i] / prior
                spike_start = i
        is_spike = jump > 4.0 and age > 5
        if is_spike:
            continue
        clean = active[:]
        cn = len(clean)
        last = clean[-1]
        l3 = sum(clean[-3:]) / min(3, cn)
        l7 = sum(clean[-7:]) / min(7, cn)
        roll = [median(clean[max(0, i - 2):i + 1]) for i in range(cn)]
        slopes = {
            "sl": slope_log(clean),
            "slr": slope_log(roll),
            "sl7": slope_log(clean[-7:]),
            "slw": slope_log(clean, 1.25),
        }
        peak = max(active[-7:])
        s7 = sum(active[-7:])
        spike_share = peak / s7 if s7 else 0.0
        drop = max(0.0, 0.5 - active[-1] / peak) if peak else 0.0
        ups = sum(1 for i in range(1, cn) if clean[i] >= clean[i - 1]) / max(1, cn - 1)
        staying = 0.6 * pf[idx] + 0.4 * ps[idx]
        need = max(1.0, (100000.0 - visits) / 30.0)
        peakratio = last / max(l7, 1.0)

        p_sum = 0.0
        for cfg in CONFIGS:
            level = cfg["wl"] * last + cfg["w3"] * l3 + cfg["w7"] * l7
            sl = slopes[cfg["slope"]]
            shrink = cn / (cn + cfg["shrinkk"])
            g_ind = math.exp(max(-0.35, min(cfg["gcap"], sl))) - 1.0
            g0 = shrink * (cfg["gw"] * g_ind + (1.0 - cfg["gw"]) * gp) + (1.0 - shrink) * gp
            g0 = max(-0.1, min(cfg["gcap"], g0))
            persist = max(0.5, min(0.995, cfg["p0"] + cfg["p1"] * staying + cfg["p2"] * (drift - 1.0)))
            total = visits
            lvl = level
            gg = g0
            for _ in range(30):
                lvl *= 1.0 + gg
                total += lvl
                gg = gp + (gg - gp) * persist
            margin = total / 100000.0
            logit = (
                cfg["a"] * math.log(max(margin, 1e-5))
                + cfg["b"] * (staying - 0.5)
                + cfg["c"] * (ups - 0.5)
                - cfg["d"] * max(0.0, spike_share - cfg["spk0"])
                - cfg["e"] * drop
                - cfg["j"] * max(0.0, math.log(max(jump, 1.0)) - cfg["j0"])
                + cfg["f"] * (1.0 if age <= 5 else 0.0)
                + cfg["g"] * math.log(max(level / need, 1e-4))
                + cfg["h"] * sess[idx] / 30.0
                + cfg["i"] * favs[idx] * 10.0
                + cfg["k1"] * sl * 10.0 * staying
                + cfg["k2"] * min(sl, 0.0) * 10.0
                + cfg["k3"] * (peakratio - 1.0)
                + cfg["k4"] * sl * 10.0
            )
            p_sum += 1.0 / (1.0 + math.exp(-max(-15.0, min(15.0, logit))))
        rows.append((p_sum / len(CONFIGS), str(g.get("id"))))
    rows.sort(key=lambda x: (-x[0], x[1]))
    return rows, drift


def choose(cands, drift):
    if not cands or drift < EMPTY_DRIFT:
        return []
    ps = [c[0] for c in cands]
    that = sum(ps)
    tcap = max(1, min(10, int(round(that * TSCALE))))
    best_k = 0
    best = -1.0
    num = 0.0
    for k in range(1, 11):
        if k > len(cands):
            break
        num += ps[k - 1] * W[k - 1]
        den = sum(W[:max(k, tcap)])
        val = num / den if den > 0 else 0.0
        if val > best:
            best = val
            best_k = k
    if best < MIN_EXP:
        return []
    out = []
    seen = set()
    for _, gid in cands[:best_k]:
        if gid not in seen:
            seen.add(gid)
            out.append(gid)
    return out[:10]


def run_one(path, outpath):
    with open(path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    games = data.get("games", []) if isinstance(data, dict) else []
    cands, drift = analyze(games)
    picks = choose(cands, drift)
    parent = os.path.dirname(outpath)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(outpath, "w", encoding="utf-8") as f:
        f.write(json.dumps({"ranked": picks}, separators=(",", ":")) + "\n")


def main():
    indir = "/input"
    outdir = "/output"
    if len(sys.argv) >= 3:
        indir, outdir = sys.argv[1], sys.argv[2]
    try:
        names = sorted(os.listdir(indir))
    except OSError:
        return
    for name in names:
        if name.endswith(".in"):
            run_one(os.path.join(indir, name), os.path.join(outdir, name[:-3] + ".out"))


if __name__ == "__main__":
    main()
