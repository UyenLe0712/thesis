import math,random
rng=random.Random(2812)
def dot(u,v):return sum(a*b for a,b in zip(u,v))
def dist(n):
    x=[rng.random() for _ in range(n)];return [v/sum(x) for v in x]
def run(a,b,m,F,U,t):
    return [(1-t)*dot(x,v)+t*w*dot(y,v) for x,y,w,v in zip(a,b,m,F)]
err=[0.]*4
for _ in range(1000):
    n=rng.randint(2,8);s=rng.randint(2,6);z=rng.randint(2,34)
    m=[rng.random() for _ in range(n)]
    A=[[w*t for t in dist(z)] for w in m];P=[dist(z) for _ in range(s)];W=[dist(s) for _ in range(n)]
    D=[[dot(w,col) for col in zip(*P)] for w in W];C=[dot(m,col)/sum(m) for col in zip(*D)];B=[C]*n
    F=[[rng.uniform(-2,2) for i in range(z)] for j in range(n)]; U=[rng.uniform(-1,1) for _ in m]
    def update(X):return [[.6*a+.4*w*t for a,t in zip(row,x)] for row,x,w in zip(A,X,m)]
    a,b=update(D),update(B)
    err[0]=max(err[0],max(abs(sum(x)-w) for x,w in zip(a,m)))
    err[1]=max(err[1],max(abs(sum(x)-sum(y)) for x,y in zip(zip(*a),zip(*b))))
    center=[dot(m,[u*f for u,f in zip(U,col)])/sum(m) for col in zip(*F)]
    rhs=sum(w*dot(y,[u*f-c for f,c in zip(v,center)]) for w,y,u,v in zip(m,D,U,F))
    def val(X,t):return math.tanh(dot(U,run(A,X,m,F,U,t)))
    g=(1-val(B,0)**2)*rhs
    eps=1e-5;fd=(val(D,eps)-val(D,-eps)-val(B,eps)+val(B,-eps))/(2*eps)
    err[2]=max(err[2],abs(fd-g))
    err[3]=max(err[3],abs(dot(U,run(A,D,m,F,U,.4))-dot(U,run(A,B,m,F,U,.4))-.4*rhs))
print('row, column, gradient, pre-activation',err);assert max(err)<1e-7
