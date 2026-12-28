"""题目8 数据10 分箱夹紧组的装配基准。长度以 mm 计，实例平移向量以 m 计。"""
JOINT = [(x,y,61 if x < 100 else 80) for x in (-65,55,182,357) for y in (-7,221)]
FEET = [(x,y) for x in (-119,452) for y in (-8,222)]
T=2.5
N=10.8
def add(meta):
    """首件 160、176、184、185 均按总装位置绘制，其余使用相同几何。"""
    if len(meta)==186 and meta[160][0]=='T810_合箱平垫圈12':return
    if len(meta)!=160:raise ValueError(('基线应有160实例',len(meta)))
    def place(name,x,y,z,upper=1,col='9BAAB7'):
        meta.append(['T810_'+name,col,upper,[round((x+65)*.001,8),round((z-61)*.001,8),round(-(y+7)*.001,8)]])
    for x,y,h in JOINT:
        place('合箱平垫圈12',x,y,h)
        place('合箱平垫圈12',x,y,-h-T)
    for x,y,h in JOINT:
        # 首件绘制范围 [-74.3,-63.5]；相对首件的高度平移为 61-h。
        place('合箱六角螺母M12',x,y,122-h)
    for name in ('放油塞铜垫16','油标座铜垫24'):
        meta.append(['T810_'+name,'B87554',0,[0.,0.,0.]])
    for k,(x,y,h) in enumerate(JOINT):
        ax=-65 if k<4 else 182
        meta[k+104][3]=[round((x-ax)*.001,8),0.,round(-(y+7)*.001,8)]
