"""共用灯位。半径以米计，平面沿用校园图坐标。"""
lamps=[]
def light(x,y,z,r,c,p=1.0):
    lamps.append([round((x-775)*.56,3),round((230-y)*.56,3),float(z),float(r),c,float(p)])
