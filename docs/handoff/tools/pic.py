import json,cairocffi as c
d=json.load(open('net.json'));Z=22;S=c.ImageSurface(c.FORMAT_RGB24,80*Z,int(__import__("place").B[__import__("os").environ.get("BD","D")][1])*Z);g=c.Context(S);g.scale(Z,Z);g.set_source_rgb(.08,.06,.12);g.paint()
R=[list(map(int,l.split())) for l in open('out.txt')]
def tr(l,col):
    g.set_source_rgb(*col);g.set_line_width(.12)
    for a in R:
        k=a[3];t=[a[4+3*i:7+3*i] for i in range(k)]
        for p,q in zip(t,t[1:]):
            if p[0]==q[0]==l and abs(p[1]-q[1])<2 and abs(p[2]-q[2])<2:g.move_to(p[1]*.1,p[2]*.1);g.line_to(q[1]*.1,q[2]*.1)
        g.stroke()
tr(1,(.25,.5,1))
for p in d['pads']:
    g.set_source_rgba(.85,.65,.25,.9 if p[4] else .4);g.rectangle(p[0]-p[2]/2,p[1]-p[3]/2,p[2],p[3]);g.fill()
tr(0,(1,.3,.3));g.set_source_rgb(.8,.8,.8)
for a in R:
    o=4+3*a[3]
    for i in range(a[o]):g.arc(a[o+1+2*i]*.1,a[o+2+2*i]*.1,.225,0,7);g.fill()
S.write_to_png('route.png')
