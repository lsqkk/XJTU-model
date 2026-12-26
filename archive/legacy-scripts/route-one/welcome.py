"""Painted entrance sculptures, based on the user's 0126 frames 00:14 and 00:24."""
from fabric import *
def figures(k):
    box,rod=k.box,k.rod
    hair=mat('painted hair','482730',.31)
    face=mat('painted face','f1cfb8',.4)
    black=mat('black lacquer','201e25',.32)
    blue=mat('navy paint','244885',.41)
    white=mat('white paint','f9f8ed',.32)
    pink=mat('pink paint','dd6063',.4)
    X,Y=238.76,-236.97
    def oval(x,y,z,a,b,c,m,n=24,rows=14,cap=pi):
        points=[];faces=[]
        for i in range(rows+1):
            u=.001+(cap-.002)*i/rows
            for j in range(n):
                t=j*2*pi/n
                points.append((x+a*sin(u)*cos(t),y+b*sin(u)*sin(t),z+c*cos(u)))
                if i:
                    v=(i-1)*n+j;w=(i-1)*n+(j+1)%n
                    faces.append((v,v+n,w+n,w))
        k.emit(points,faces,m)
    oval(X,Y,4.112,.533,1.194,.081,k.ink,48)
    for idx,y in enumerate([Y+.557,Y-.557]):
        z=4.152
        for d in [-1,1]:
            oval(X-.03,y+d*.113,z+.102,.126,.077,.144,blue if idx else black)
        rod((X,y,z+.153),(X,y,z+.639),.231,white if idx else black,32,.168)
        for d in [-1,1]:
            rod((X,y+d*.14,z+.524),(X-.053,y+d*.321,z+.477),.082,white if idx else black,16,.068)
            oval(X-.065,y+d*.33,z+.484,.082,.077,.084,face)
        oval(X,y,z+.869,.352,.412,.368,face,36,24)
        oval(X+.021,y,z+.888,.386,.435,.39,hair,36,20,1.249)
        for d in [-1,1]:
            oval(X-.304,y+.154*d,z+.897,.053,.086,.111,white)
            oval(X-.349,y+.151*d,z+.899,.026,.058,.081,black)
            oval(X-.377,y+.162*d,z+.924,.007,.018,.023,white,12,8)
            oval(X-.284,y+.223*d,z+.773,.013,.042,.016,pink)
            if idx:
                for j in range(24):
                    def point(t):return X-.381,y+d*.154+.139*cos(t),z+.893+.132*sin(t)
                    rod(point(j*pi/12),point((j+1)*pi/12),.014,hair,8)
        oval(X-.329,y,z+.738,.016,.109,.058,k.red)
        oval(X-.345,y,z+.762,.012,.091,.022,white)
        if idx:
            rod((X-.385,y-.026,z+.91),(X-.385,y+.026,z+.91),.012,hair)
            oval(X-.189,y,z+.362,.022,.057,.048,k.red)
        else:
            oval(X+.093,y,z+1.235,.163,.155,.117,hair)
            rod((X-.101,y+.356,z+.242),(X-.101,y+.356,z+.733),.045,k.gold)
            for d in [-1,1]:rod((X-.163,y+.142*d,z+.553),(X-.231,y,z+.366),.028,k.gold)
    ob=k.flush('East 21 · welcome sculptures',0)
    for f in ob.data.polygons:f.use_smooth=True
    box(X-.052,Y,4.716,.064,.513,.309,k.red)
    k.label('仲英欢迎您',X-.093,Y,4.716,.441,.093,k.ivory,pi/2,'msyhbd.ttc',.006)
    k.flush('Welcome panel')

