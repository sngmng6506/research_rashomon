import numpy as np
# nlme Oats, block order I..VI, varieties Victory, Golden Rain, Marvellous,
# nitrogen levels 0,.2,.4,.6. Archived source blob 67347d9678e51fd89b890f0bbad02c3b6b5ee2f8.
y=np.array([
[111,130,157,174,117,114,161,141,105,140,118,156],
[61,91,97,100,70,108,126,149,96,124,121,144],
[68,64,112,86,60,102,89,96,89,129,132,124],
[74,89,81,122,64,103,132,133,70,89,104,117],
[62,90,100,116,80,82,94,126,63,70,109,99],
[53,74,118,113,89,82,86,104,97,99,119,121]],dtype=float).reshape(6,3,4)
def contrast(y):
    return np.mean(y.mean(axis=2)**2)-np.mean(y.mean(axis=1)**2)
def radius(y):
    return y.var(axis=0).mean()
d=contrast(y.mean(axis=0,keepdims=True)); delta=contrast(y)
j1=np.mean((y-y.mean(axis=1,keepdims=True))**2)
j2=np.mean((y-y.mean(axis=2,keepdims=True))**2)
centered=y-y.mean(axis=(1,2),keepdims=True)
assert np.isclose(delta,j1-j2)
assert np.isclose(contrast(centered),delta)
assert np.isclose(contrast(centered.mean(axis=0,keepdims=True)),d)
assert abs(delta-d)<=radius(centered)<=radius(y)
print('n',y.size,'d',d,'delta',delta,'J_variety',j1,'J_nitrogen',j2)
for name,v in [('raw',y),('oracle block-centered',centered)]:
    r=radius(v); print(name,'radius',r,'interval',d-r,d+r,'certified',abs(d)>r)
r=[]
for i in range(3):
    for j in range(4):
        v=y-y[:,i:i+1,j:j+1]
        assert np.isclose(contrast(v),delta)
        assert np.isclose(contrast(v.mean(axis=0,keepdims=True)),d)
        r.append(radius(v))
print('single-cell reference radii',r,'certified',sum(abs(d)>v for v in r))
