"""Seasonal silhouettes. All decorations are non-interactive MDX effects."""
from math import cos,sin,pi,tau


def build(p):
    cone,ball,box,face,glow=p.cone,p.ball,p.box,p.face,p.glow
    # Group into copses to keep the number of handles down.
    for x,y,r in [(-116,-44,67),(80,-60,83),(0,70,95)]:
        cone(x,y,-14,r*1.35,r*.9,28,4,7)
        cone(x,y,12,r*.92,r*.29,19,5,7)
        cone(x,y,12,10,7,52,13,6)
        for k in range(3):
            z=36+k*r*.67
            w=r*(1-.18*k)
            def branch(j,f,h):
                a=(j+.55*k)*pi/7
                return (x+f*w*cos(a),y+f*w*sin(a),z+h*r)
            for j in range(14):
                def edge(i):return branch(i,.77 if i%2 else 1,.23 if i%2 else 0)
                def snow(i):return branch(i,.64 if i%2 else .91,.45 if i%2 else .21)
                face([0,1,1,2][j%4],edge(j),edge(j+1),snow(j+1),snow(j))
                face([4,5,4,4,5][j%5],snow(j),snow(j+1),branch(0,0,1.42))
    for x,y,r in [(8,-86,43),(-58,-86,25),(134,78,42)]:
        cone(x,y,-12,r,r*.75,r*1.35,0,6)
        cone(x,y,r*1.35-13,r*.8,r*.45,12,4,6)
    p.save('Grove')

    for side,c,g in [('West',6,8),('East',10,12)]:
        east=c==10
        dark=11 if east else 13
        glass=12 if east else 9
        # A bell tower in the west, a faceted lantern with four spires in the east.
        cone(0,0,-12,102,92,42,[0,dark],8)
        cone(0,0,30,94,83,13,4)
        cone(0,0,43,78,63,131,[dark,0] if east else [13,7,13],8)
        for i in range(8):
            a=(i+.5)*pi/4
            x,y=64*cos(a),64*sin(a)
            cone(x,y,68,11,8,66,glass,5)
            cone(x,y,132,9,.5,20,glass,5)
            if i>=4:glow(x,y-12,112,63)
        cone(0,0,164,92,75,18,[g,c],8)
        cone(0,0,182,87,71,13,4)
        if east:
            for i in range(4):
                x,y=58*cos(i*pi/2),58*sin(i*pi/2)
                cone(x,y,180,22,17,57,[10,11,12],5)
                cone(x,y,237,17,.2,65,[4,10,12],5)
            cone(0,0,181,31,43,68,[12,10,4],6)
            cone(0,0,249,43,.5,116,[12,4,10],6)
            glow(0,-29,264,111)
        else:
            for x in (-43,43):
                for y in (-40,40):box(x,y,190,14,14,81,13)
            cone(0,0,198,39,34,10,8)
            cone(0,0,208,33,17,48,[8,9,8],8)
            ball(0,0,194,10,9)
            glow(0,-19,220,91)
            cone(0,0,261,97,8,78,[6,7],8)
            cone(0,0,283,77,5,65,4,8)
            ball(0,0,353,14,g)
            glow(0,0,354,55)
        glow(0,-75,4,142,True)
        p.save(side+'Spire')

        # Open-front market booth. Alternate strips of snow and canvas.
        box(0,0,-8,221,133,19,0)
        box(0,49,10,186,14,98,dark)
        for x in (-91,91):
            box(x,0,6,12,122,103,dark)
            box(x,-57,0,17,17,12,4)
            cone(x,-62,66,10,9,22,glass)
            glow(x,-69,76,55)
        box(0,-36,10,176,43,34,c)
        box(0,-36,44,190,48,7,g)
        for j,x in enumerate(range(-64,65,32)):
            k=len(p.verts)
            p.gift(x,-37,25 if j%2 else 20,[g,c,1][j%3],5)
            p.verts[k:]=[(a,b,z+53) for a,b,z in p.verts[k:]]
        for j in range(9):
            x=-108+j*24
            q=c if j%2==0 else 4
            face(q,(x,-73,105),(x+24,-73,105),(x+24,44,153),(x,44,153))
            box(x+12,-72,92,24,4,13,q)
            ball(x+12,-74,90,6,g)
            if j%2==0:glow(x+12,-74,91,21)
        box(0,51,142,221,31,13,4)
        p.wreath(0,-61,24,c,g)
        glow(0,-95,5,125,True)
        p.save(side+'Market')

        # Rails run parallel to a lane. Carved ice replaces timber on the east.
        for y in (-113,0,113):
            cone(0,y,-9,16,12,82,dark,6)
            cone(0,y,64,18,14,10,g,6)
            if east:
                cone(0,y,74,14,1,47,[12,4,10],5)
            else:
                cone(0,y,74,18,8,14,4,6)
                ball(0,y,91,9,6)
            glow(0,y,85,40)
        for z in (21,51):box(0,0,z,11,222,10,dark)
        box(0,0,61,13,224,6,4)
        for i in range(-4,5):
            if not i:continue
            y=i*23
            ball(0,y,65,8,g if i%2 else c)
            if not i%2:glow(0,y,70,28)
        p.save(side+'Rail')

        # Low pile beneath the arc of the king's defensive ring.
        for x,y,r in [(-78,0,44),(0,22,56),(59,-15,37),(90,13,26),(-27,-17,28)]:
            if east:
                cone(x,y,-7,r*.55,r*.49,r*1.5,[11,12,10],5)
                cone(x,y,r*1.5-7,r*.49,.3,r*1.5,[10,4,12],5)
            else:p.gift(x,y,r,c if x<0 else g,5 if x<0 else 7)
        glow(0,0,7,137,True)
        p.save(side+'Cache')
