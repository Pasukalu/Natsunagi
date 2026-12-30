"""Forested islands, strips of backlit foliage and a little shore village."""
from coast import *
from shiomi import town

from capes import ridge

def coastal_panorama(angle,dist,width,height,flip):
    """The island painter used a single sheet. Keep each shore identifiable."""
    # Villages alternate with real capes. From the garden, the bridge's
    # north abutment now disappears into a cedar ridge, not a duplicate port.
    if angle in (144,302):
        tilt=19 if angle==144 else -13
        with at((0,-.97,dist+1.5),tilt):
            ridge(O,width*.476,height*.665,width*.183,angle+821,43)
        return

    # Bend the waterfront away from the observer at both ends. The UV at
    # the painted quay is .204, so sink it a fraction below the actual tide.
    # This also hides the lower border at shallow angles from the sea steps.
    phase=radians(angle*7)
    reverse=flip!=(angle==192)
    points=[];tris=[];uv=[]
    for j in range(33):
        f=j/32
        x=f-.5
        wave=sin(tau*f+phase)*sin(pi*f)
        # Keep the painted harbour entirely behind the western spur.
        d=dist+width*(.36*x*x+.021*wave)+(10. if angle==249 else 0.)
        scale=1.+.09*wave+(.088 if angle==192 else -.074)*x
        if angle==249:scale*=.913-.159*sin((f-.174)*tau)
        u=f+.031*wave
        for v in (0.,1.):
            points.append((x*width,-1.177+(v-.215)*height*scale,d))
            uv.append((1-u if reverse else u,v))
        if j:
            k=2*j
            tris.extend(((k-2,k-1,k+1),(k-2,k+1,k)))
    mesh(points,tris,white,'Port',uv,n=-Z)
    from inlet import port
    port(angle,dist,width)
    # A lower spur on the west hides part of the painted harbour. The view
    # through the round room window differs from the open eastern inlet.
    if angle==249:
        with at((width*.239,-1.041,dist-5.819),-16):
            ridge(O,16.593,7.054,6.811,754,39)

def scenery_strip():
    state=rnd.getstate();rnd.seed(19320)
    # The southern train bridge terminates at a headland, with a tiled village
    # and a narrow platform instead of dead-ending on exposed water.
    with batch('10 Horizon'):
        with at((9.0,-1.,-68.12),180):
            ridge(O,29.13,14.431,12.81,36)
        with batch('33 Shiomi'):
            town()
    rnd.setstate(state)
