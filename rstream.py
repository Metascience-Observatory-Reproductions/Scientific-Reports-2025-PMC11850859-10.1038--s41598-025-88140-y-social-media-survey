"""R's default random stream in plain NumPy: set.seed(seed) with the Mersenne-Twister uniform
generator and "Inversion" normals, so that rnorm(n, mean, sd) = mean + sd * rnorm_std(n).

Not a general library: only what replay.py needs. Verified against R 4.3.3
(`Rscript replay.R` regenerates the same values with R's own runif, sample and rnorm).

R's set.seed(): the seed is scrambled with 50 steps of the LCG s = 69069 * s + 1 (mod 2^32),
then 625 more steps fill the generator's state (word 0 is the position, words 1-624 the
Mersenne-Twister state, with the position forced to 624). Each uniform is one 32-bit output
times 2^-32. Each normal by inversion takes two uniforms: u = int(2^27 * u1) + u2, and the normal
is qnorm(u / 2^27) (Wichura's algorithm AS 241).
"""

import numpy as np

BIG = 134217728  # 2^27

_A = (3.3871328727963666080, 133.14166789178437745, 1971.5909503065514427, 13731.693765509461125,
      45921.953931549871457, 67265.770927008700853, 33430.575583588128105, 2509.0809287301226727)
_B = (1.0, 42.313330701600911252, 687.18700749205790830, 5394.1960214247511077,
      21213.794301586595867, 39307.895800092710610, 28729.085735721942674, 5226.4952788528545610)
_C = (1.42343711074968357734, 4.63033784615654529590, 5.76949722146069140550, 3.64784832476320460504,
      1.27045825245236838258, 0.241780725177450611770, 0.0227238449892691845833, 7.74545014278341407640e-4)
_D = (1.0, 2.05319162663775882187, 1.67638483018380384940, 0.689767334985100004550,
      0.148103976427480074590, 0.0151986665636164571966, 5.47593808499534494600e-4, 1.05075007164441684324e-9)
_E = (6.65790464350110377720, 5.46378491116411436990, 1.78482653991729133580, 0.296560571828504891230,
      0.0265321895265761230930, 0.00124266094738807843860, 2.71155556874348757815e-5, 2.01033439929228813265e-7)
_F = (1.0, 0.599832206555887937690, 0.136929880922735805310, 0.0148753612908506148525,
      7.86869131145613259100e-4, 1.84631831751005468180e-5, 1.42151175831644588870e-7, 2.04426310338993978564e-15)


def _poly(coef, r):
    v = coef[7]
    for c in coef[6::-1]:
        v = v * r + c
    return v


def qnorm(p):
    """Standard normal quantile (R's qnorm, AS 241), vectorised."""
    p = np.asarray(p, dtype=float)
    q = p - 0.5
    out = np.empty_like(p)
    mid = np.abs(q) <= 0.425
    r = 0.180625 - q[mid] * q[mid]
    out[mid] = q[mid] * _poly(_A, r) / _poly(_B, r)
    t = ~mid
    pt = np.where(q[t] < 0, p[t], 1.0 - p[t])
    r = np.sqrt(-np.log(pt))
    val = np.empty_like(r)
    near = r <= 5.0
    r1 = r[near] - 1.6
    val[near] = _poly(_C, r1) / _poly(_D, r1)
    r2 = r[~near] - 5.0
    val[~near] = _poly(_E, r2) / _poly(_F, r2)
    out[t] = np.where(q[t] < 0, -val, val)
    return out


def set_seed(seed):
    """Return a RandomState whose raw 32-bit outputs are R's Mersenne-Twister stream after set.seed(seed)."""
    s = np.uint32(seed)
    with np.errstate(over="ignore"):
        for _ in range(50):
            s = np.uint32(69069) * s + np.uint32(1)
        words = np.empty(625, dtype=np.uint32)
        for j in range(625):
            s = np.uint32(69069) * s + np.uint32(1)
            words[j] = s
    rs = np.random.RandomState()
    rs.set_state(("MT19937", words[1:], 624, 0, 0.0))
    return rs


def runif(rs, n):
    """n uniforms: 32-bit outputs times 2^-32, nudged away from 0 and 1 as R does."""
    u = rs.randint(0, 2**32, size=n, dtype=np.uint32).astype(np.float64) * 2.3283064365386963e-10
    i32 = 2.328306437080797e-10
    u = np.where(u <= 0.0, 0.5 * i32, u)
    return np.where(1.0 - u <= 0.0, 1.0 - 0.5 * i32, u)


def rnorm_std(rs, n):
    """n standard normals by inversion, two uniforms each (R's default normal.kind)."""
    u = runif(rs, 2 * n)
    u1, u2 = u[0::2], u[1::2]
    return qnorm((np.floor(BIG * u1) + u2) / BIG)


def sample_index(u, k):
    """R's sample(x, size, replace = TRUE) (R >= 3.6, sample.kind = "Rejection") for k equally likely
    items, one uniform per draw. R draws `bits = ceil(log2(k))` random bits from each uniform
    (floor(65536 u), low bits kept) and redraws when the value is >= k; for k a power of two there is
    never a redraw, so draw i uses exactly uniform i. Returns 0-based indices."""
    bits = int(np.ceil(np.log2(k)))
    if 2 ** bits != k:
        raise ValueError("rejection redraws would shift the stream; only powers of two are handled")
    return np.floor(np.asarray(u) * 65536).astype(np.int64) & (k - 1)


def sample_prob(u, prob):
    """R's sample(x, size, replace = TRUE, prob = prob) for a few categories (ProbSampleReplace): items are
    ordered by decreasing probability, and uniform u picks the first item whose cumulative probability is
    >= u. One uniform per draw. Returns 0-based indices into the original order."""
    prob = np.asarray(prob, dtype=float)
    prob = prob / prob.sum()
    order = np.argsort(-prob, kind="stable")
    cum = np.cumsum(prob[order])
    pos = np.minimum(np.searchsorted(cum, np.asarray(u), side="left"), len(prob) - 1)
    return order[pos]


def eigen_loadings(cor, anchors):
    """V %*% diag(sqrt(eigenvalues)) for a correlation matrix, columns in decreasing eigenvalue order
    (R's eigen(symmetric = TRUE)). Eigenvectors are only defined up to sign, and LAPACK's choice depends on
    the version, so each column is fixed by `anchors`: a list of (row, sign) pairs, the sign its loading
    on that row must have."""
    ev, vec = np.linalg.eigh(np.asarray(cor, dtype=float))
    ev, vec = ev[::-1], vec[:, ::-1].copy()
    for k, (row, sign) in enumerate(anchors):
        if np.sign(vec[row, k]) != sign:
            vec[:, k] = -vec[:, k]
    return vec * np.sqrt(ev)
