# ── build meshes ──
for (m,k,g),(v,f,_) in A.items():
    me=bpy.data.meshes.new(m+k); me.from_pydata(np.vstack(v).tolist(),[],f); me.materials.append(M[m]); o=bpy.data.objects.new(m+k,me); COL.objects.link(o)
    if m in('bulb','tube','warmtube','screen','win','wincool') or g!='base': o.lightgroup=g
    if k=='smo': me.shade_smooth()
    if k=='bev': b=o.modifiers.new('b','BEVEL'); b.width=.012; b.segments=2; b.limit_method='ANGLE'
    if m in('win','wincool','screen'): o.lightgroup=g
v=np.array(LEAF[0]).reshape(-1,3); me=bpy.data.meshes.new('leaf'); me.from_pydata(v.tolist(),[],LEAF[1]); ca=me.color_attributes.new('c','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.repeat(np.array(LEAF[2]),6,0).ravel().astype(np.float32)); me.materials.append(M['leaf']); COL.objects.link(bpy.data.objects.new('leaf',me)); print('leaves',len(LEAF[0]))
