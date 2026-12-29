import sys,time
def shot(out,W_,H_,spp,passes=True):
    S.render.engine='CYCLES'; C=S.cycles; C.device='CPU'; C.samples=spp; C.use_adaptive_sampling=True; C.adaptive_threshold=.02; C.max_bounces=8; C.diffuse_bounces=3; C.glossy_bounces=4; C.transmission_bounces=8; C.transparent_max_bounces=12; C.sample_clamp_indirect=4; C.caustics_reflective=False; C.caustics_refractive=False; C.use_denoising=False; C.blur_glossy=.6
    VL.cycles.denoising_store_passes=True; VL.use_pass_z=True; S.render.resolution_x=W_; S.render.resolution_y=H_
    i=S.render.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='16'; i.exr_codec='ZIP'; S.render.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',out,round(time.time()-t),'s',flush=True)
def look(pos,tgt,lens,fstop=0,focus=None,shx=0,shy=0):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.shift_x=shx; c.shift_y=shy; c.clip_end=500; o=bpy.data.objects.new('c',c); o.location=pos; o.rotation_euler=(V(tgt)-V(pos)).to_track_quat('-Z','Y').to_euler(); COL.objects.link(o); S.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(V(focus)-V(pos)).length; c.dof.aperture_blades=7
    return o
def rrect(m,cx,cy,z0,z1,w,h,r,seg=10,at=None,bev=.0):
    P=[(cx+sx*(w/2-r)+r*math.cos(a+q*pi/2/seg),cy+sy*(h/2-r)+r*math.sin(a+q*pi/2/seg)) for sx,sy,a in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)) for q in range(seg+1)]; n=len(P); v=[(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in P]
    return np.array(v,float),[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[list(range(n))[::-1],list(range(n,2*n))]
def imgmat(n,path,st,g=None):
    m,N,L=nodemat(n); o=N.new('ShaderNodeOutputMaterial'); im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(path); e=N.new('ShaderNodeEmission'); e.inputs[1].default_value=st; gl=N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.04; f=N.new('ShaderNodeFresnel'); mx=N.new('ShaderNodeMixShader'); L.new(im.outputs[0],e.inputs[0]); L.new(f.outputs[0],mx.inputs[0]); L.new(e.outputs[0],mx.inputs[1]); L.new(gl.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0]); return m
def quad(m,pts,g):
    me=bpy.data.meshes.new('q'); me.from_pydata(pts,[],[[0,1,2,3]]); uv=me.uv_layers.new(); [setattr(uv.data[i],'uv',u) for i,u in enumerate([(0,0),(1,0),(1,1),(0,1)])]; me.materials.append(m); o=bpy.data.objects.new('q',me); o.lightgroup=g; COL.objects.link(o); return o
