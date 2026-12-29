if True:
    e[0].color=hexc('e9eef0'); 
    for q,c in zip(list(e)[1:],('c9dcec','93bbe2','5b94d4','3a74bd')): q.color=hexc(c)
    ci[1].default_value=hexc('ffffff'); fm.inputs[1].default_value=.85; bg.inputs[1].default_value=.62
    sun.energy=6.5; sun.angle=.012; sun.color=(1,.90,.76); so.rotation_euler=(math.radians(50),0,math.radians(-38))
    def paint(n,c,rough=.4):
        t=M[n].node_tree; t.nodes.clear(); o_=t.nodes.new('ShaderNodeOutputMaterial'); b_=t.nodes.new('ShaderNodeBsdfPrincipled'); b_.inputs['Base Color'].default_value=hexc(c); b_.inputs['Roughness'].default_value=rough; t.links.new(b_.outputs[0],o_.inputs[0])
    for n_,c_ in (('sgteal','06605f'),('sgorange','ffc24a'),('sgwarm','fff3df'),('sgwhite','ffffff'),('sgsoft','fff3df'),('win','20282f'),('wincool','20282f'),('bulb','f3e7cf')): paint(n_,c_,.35 if n_[:2]=='sg' else .1)
