"""Shared attachment fields for the sculpted hairstyle, curves and portable strips.

Native Blender strand positions are evaluated by a small Geometry Nodes group.
The same stations drive mesh weights, GLB strips and the independently moving
left and right curls. The barrette uses the rigid cap.
"""
import numpy as np
from forms import bpy,field,U,AXIS,smooth
from mathutils import Matrix

def rig(actor):
    spec=actor.spec
    spec['Hair']=('Head',np.array([0.,-37,788]),np.array([0.,-43,818.]))
    for s,k in ((1.,'.L'),(-1.,'.R')):
        a=np.array([45*s,-42,721.])
        b=np.array([58*s,-65,643.])
        c=np.array([63*s,-73,553.])
        spec['Curl'+k]=('Hair',a,b)
        spec['CurlTip'+k]=('Curl'+k,b,c)

def weights(v):
    x,_,z=v.T
    fall=smooth((720.8-z)/62.65)
    tip=smooth((650.2-z)/70.38)
    side=smooth(.5+x/71.3)
    # The upper and lower blending regions stay separate. No more than
    # four simultaneous influences are required, even at the centre back.
    return {'Hair':1.-fall,'Curl.L':(fall-tip)*side,'Curl.R':(fall-tip)*(1-side),
            'CurlTip.L':tip*side,'CurlTip.R':tip*(1-side)}

def graph(actor,keys=None,title='Curls'):
    rig=actor.rig
    out=bpy.data.node_groups.new(title+' • Follow the armature','GeometryNodeTree')
    out.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
    out.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    out.is_modifier=True
    links=out.links.new
    def node(typ,x,y,caption=''):
        n=out.nodes.new(typ)
        n.location=x,y
        n.label=caption
        return n
    bind=node('NodeGroupInput',225,350)
    result=node('NodeGroupOutput',848,350)
    coords=node('GeometryNodeInputPosition',-1220,-76)
    apply=node('GeometryNodeSetPosition',596,350)
    links(bind.outputs[0],apply.inputs[0])
    links(apply.outputs[0],result.inputs[0])
    anchors=bpy.data.collections.new('Groom • Joint frames')
    actor.collection.children.link(anchors)
    value=None
    for i,k in enumerate(keys or weights(np.zeros((1,3)))):
        ob=bpy.data.objects.new('Bind frame • '+k,None)
        anchors.objects.link(ob)
        ob.empty_display_size=.003
        ob.empty_display_type='ARROWS'
        ob.hide_set(True)
        ob.hide_render=True
        ob.parent=rig
        ob.parent_type='BONE'
        ob.parent_bone=k
        bone=rig.data.bones[k]
        ob.matrix_parent_inverse=(bone.matrix_local@Matrix.Translation((0,bone.length,0))).inverted()
        ob.matrix_basis=Matrix.Identity(4)
        y=-419*i
        reference=node('GeometryNodeObjectInfo',-938,y,k)
        reference.transform_space='RELATIVE'
        reference.inputs['Object'].default_value=ob
        at=node('FunctionNodeTransformPoint',-698,y+58,'Joint frame')
        links(coords.outputs[0],at.inputs['Vector'])
        links(reference.outputs['Transform'],at.inputs['Transform'])
        blend=node('GeometryNodeInputNamedAttribute',-691,y-115)
        blend.data_type='FLOAT'
        blend.inputs[0].default_value='Influence • '+k
        factor=node('ShaderNodeVectorMath',-446,y+46,k)
        factor.operation='SCALE'
        links(at.outputs[0],factor.inputs[0])
        links(blend.outputs[0],factor.inputs['Scale'])
        signal=factor.outputs[0]
        if value is not None:
            add=node('ShaderNodeVectorMath',-293+164*i,y+286)
            add.operation='ADD'
            links(value,add.inputs[0])
            links(signal,add.inputs[1])
            signal=add.outputs[0]
        value=signal
    links(value,apply.inputs['Position'])
    return out

def bind_strands(actor,ob):
    if not hasattr(actor,'curl_tree'):actor.curl_tree=graph(actor)
    ob.parent=actor.rig
    ob['fit']='locks'
    q=field(ob.data.attributes['position'].data,'vector',3)*AXIS/U
    for k,w in weights(q).items():
        if not np.any(w>0):continue
        attr=ob.data.attributes.new('Influence • '+k,'FLOAT','POINT')
        attr.data.foreach_set('value',np.asarray(w,dtype='f'))
    ob.modifiers.new('Follow the curls','NODES').node_group=actor.curl_tree

def ear_weights(joints,s,q):
    # Project onto the bind axis after all changes to the leg lengths. A
    # cubic transition spreads bending over the upper third of the pinna.
    suffix='.L' if s>0 else '.R'
    k='Ear'+suffix
    pivot=np.asarray(joints[k][2])
    axis=pivot-np.asarray(joints[k][1])
    dist=(q-pivot)@(axis/np.linalg.norm(axis))
    amount=smooth(.5+dist/62.)
    return {k:1-amount,'EarTip'+suffix:amount}

def bind_ear(actor,ob,s):
    if not hasattr(actor,'tip_trees'):actor.tip_trees={}
    ob.parent=actor.rig
    ob['fit']='pinna'
    q=field(ob.data.attributes['position'].data,'vector',3)*AXIS/U
    w=ear_weights(actor.spec,s,q)
    if s not in actor.tip_trees:
        actor.tip_trees[s]=graph(actor,list(w),'Ear tip '+('L' if s>0 else 'R'))
    for k,item in w.items():
        attr=ob.data.attributes.new('Influence • '+k,'FLOAT','POINT')
        attr.data.foreach_set('value',np.asarray(item,dtype='f'))
    ob.modifiers.new('Follow the ear','NODES').node_group=actor.tip_trees[s]

def web(file,pos,pinna=0):
    # glTF coordinates are right, up, forward with metre units.
    p=pos[:,[0,2,1]]/U
    w=ear_weights(file.a.spec,pinna,p) if pinna else weights(p)
    js=np.zeros((len(pos),4),'B')
    ws=np.zeros((len(pos),4),'f')
    n=np.zeros(len(pos),int)
    for k,values in w.items():
        ids=np.where(values>0)[0]
        slots=n[ids]
        js[ids,slots]=file.joints.index(k)
        ws[ids,slots]=values[ids]
        n[ids]+=1
    assert np.allclose(ws.sum(1),1)
    return dict(JOINTS_0=js,WEIGHTS_0=ws)
