from shots import *
import math
frames=[(39,.82),(40,.025),(40,.17),(40,.33),(40,.47),(40,.94),(41,.18),(42,.34),(43,.3),(44,.44),(45,.5),(46,.2)]
tiles=[]
for i,f in frames:
 a=c.resize(shot(i,f),(366,206),interpolation=3)
 c.putText(a,str((i,f)),(8,25),0,.65,(0,220,255),2);tiles.append(a)
c.imwrite('fields.jpg',np.vstack([np.hstack(tiles[j:j+3]) for j in range(0,len(tiles),3)]))
