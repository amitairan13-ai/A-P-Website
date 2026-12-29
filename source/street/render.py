# python3 render.py out.exr 2400 1600 44 wide night   (views: wide dorm pg shop cafe; night or day; needs: pip install bpy)
import os, sys; HERE=os.path.dirname(os.path.abspath(__file__)); exec(open(os.path.join(HERE,'scene.py')).read())
import time
out,W_,H_,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); view=sys.argv[5] if len(sys.argv)>5 else 'wide'
VIEWS={'wide':(0,30,.087,0),'dorm':(11,22.5,.081,.10),'pg':(3.6,29,.056,.10),'shop':(-4,42.6,-.01,.10),'cafe':(-11.2,42.6,-.01,.10)}
x_,lens_,sy_,sx_=VIEWS[view]; camera(x_,-27 if view=='wide' else -20,3.6,x_,0,lens_,-sx_,sy_)
if len(sys.argv)>6 and sys.argv[6]=='day':
    e[0].color=hexc('e9eef0'); 
    for q,c in zip(list(e)[1:],('c9dcec','93bbe2','5b94d4','3a74bd')): q.color=hexc(c)
    ci[1].default_value=hexc('ffffff'); fm.inputs[1].default_value=.85; bg.inputs[1].default_value=.62
    sun.energy=6.5; sun.angle=.012; sun.color=(1,.90,.76); so.rotation_euler=(math.radians(50),0,math.radians(-38))
    def paint(n,c,rough=.4):
        t=M[n].node_tree; t.nodes.clear(); o_=t.nodes.new('ShaderNodeOutputMaterial'); b_=t.nodes.new('ShaderNodeBsdfPrincipled'); b_.inputs['Base Color'].default_value=hexc(c); b_.inputs['Roughness'].default_value=rough; t.links.new(b_.outputs[0],o_.inputs[0])
    for n_,c_ in (('sgteal','06605f'),('sgorange','ffc24a'),('sgwarm','fff3df'),('sgwhite','ffffff'),('sgsoft','fff3df'),('win','20282f'),('wincool','20282f'),('bulb','f3e7cf')): paint(n_,c_,.35 if n_[:2]=='sg' else .1)
    for n_,c_ in (('far0','a9b4bf'),('far1','b8b6b0'),('far2','9fabb8'),('far3','c2bcb2')): paint(n_,c_,.9)
    for n_ in M['road'].node_tree.nodes:
        if n_.type=='BSDF_PRINCIPLED': n_.inputs['Base Color'].default_value=hexc('5d5f63')
        if n_.type=='VALTORGB': n_.color_ramp.elements[0].position=.40; n_.color_ramp.elements[1].position=.50; n_.color_ramp.elements[0].color=(.08,.08,.08,1); n_.color_ramp.elements[1].color=(.62,.62,.62,1)
S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'; C.samples=spp; C.use_adaptive_sampling=True; C.adaptive_threshold=.02; C.max_bounces=7; C.diffuse_bounces=3; C.glossy_bounces=3; C.transparent_max_bounces=12; C.sample_clamp_indirect=4; C.sample_clamp_direct=0; C.caustics_reflective=False; C.caustics_refractive=False; C.use_denoising=False; C.use_light_tree=True; C.blur_glossy=.6
VL.cycles.denoising_store_passes=True; VL.use_pass_z=True; VL.use_pass_position=True
S.render.resolution_x=W_; S.render.resolution_y=H_; S.render.resolution_percentage=100; S.render.use_persistent_data=False
i=S.render.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='ZIP'; S.render.filepath=out
t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',round(time.time()-t),'s')
