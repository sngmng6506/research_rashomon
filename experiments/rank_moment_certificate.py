from itertools import product

# Cell order (++,+-,-+,--), two equiprobable contexts.
checks = 0
strict_gain = 0
certified = 0
for f in product(range(-1, 2), repeat=8):
    p, q = f[:4], f[4:]
    s = [a+b for a,b in zip(p,q)]
    r = [a-b for a,b in zip(p,q)]
    d = (s[0]-s[3])*(s[1]-s[2])  # all quantities scaled by 16
    delta = 2*((p[0]-p[3])*(p[1]-p[2]) + (q[0]-q[3])*(q[1]-q[2]))
    radius = (abs(r[0])+abs(r[3]))*(abs(r[1])+abs(r[2]))
    energy = sum(x*x for x in r)
    assert abs(delta-d) <= radius <= energy
    checks += 2
    if abs(d) > radius:
        assert d*delta > 0
        checks += 1
        certified += 1
        strict_gain += abs(d) <= energy
# Sharpness under moment-only constraints: any cell SD vector in grid,
# both endpoints attained by shared signed context, arbitrary cell means.
for sig in product(range(4), repeat=4):
    mu = (3,1,-1,-3)
    radius = (sig[0]+sig[3])*(sig[1]+sig[2])
    for k in (-1,1):
        r = (sig[0], k*sig[1], -k*sig[2], -sig[3])
        p = [a+b for a,b in zip(mu,r)]
        q = [a-b for a,b in zip(mu,r)]
        delta4 = ((p[0]-p[3])*(p[1]-p[2]) + (q[0]-q[3])*(q[1]-q[2]))//2
        assert delta4 == 12 + k*radius
        checks += 1
print(f'cases=6561 certified={certified} strict_gain={strict_gain} checks={checks}')
