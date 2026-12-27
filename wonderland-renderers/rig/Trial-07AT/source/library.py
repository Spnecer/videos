"""Pack each attachment and selected outfits as independent, self-contained GLBs.

Keep original bind space, weights, parent hierarchy and animation. All retained
resources are copied from the actor GLB. There are no external file references.
"""
import json,re,struct,sys,copy
from pathlib import Path
from snapshot import unpack
from rest_keys import complete
import numpy as np

def slug(s):return re.sub(r'[^0-9a-z]+','-',s.lower()).strip('-')
def pack(source,part_names,path):
    g,get=source
    keep=set();joints=set()
    parent={n:i for i,node in enumerate(g['nodes']) for n in node.get('children',[])}
    chosen={i for i,n in enumerate(g['nodes']) if n.get('extras',{}).get('piece') in part_names}
    if len(chosen)!=len(set(part_names)):raise KeyError(part_names)
    def ancestry(i):
        while i not in keep:
            keep.add(i)
            if i not in parent:break
            i=parent[i]
    skin=any('skin' in g['nodes'][n] for n in chosen)
    for i in chosen:ancestry(i)
    if skin:
        source_skin=g['skins'][0]
        for i in chosen:
            for prim in g['meshes'][g['nodes'][i]['mesh']]['primitives']:
                a=prim['attributes']
                if 'JOINTS_0' not in a:continue
                ids=get(a['JOINTS_0'])[get(a['WEIGHTS_0'])>0]
                for ix in np.unique(ids):ancestry(source_skin['joints'][ix])
    relevant=set(keep)
    if skin:keep.update(source_skin['joints'])
    remap={k:j for j,k in enumerate(sorted(keep))}
    out=dict(asset={'version':'2.0','generator':'Wonderland | asset library'},scene=0,
        scenes=[dict(nodes=[remap[i] for i in g['scenes'][0]['nodes'] if i in keep])],
        nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[],animations=[])
    buf=bytearray()
    accessors={};materials={}
    def copy_access(i):
        if i not in accessors:
            a=g['accessors'][i].copy()
            view=g['bufferViews'][a['bufferView']].copy()
            raw=get(i).tobytes()
            a['bufferView']=len(out['bufferViews'])
            view['byteOffset']=len(buf)
            assert len(raw)==view['byteLength']
            out['bufferViews'].append(view)
            accessors[i]=len(out['accessors'])
            out['accessors'].append(a)
            buf.extend(raw);buf.extend(b'\0'*(-len(buf)%4))
        return accessors[i]
    for i in sorted(keep):
        n=copy.deepcopy(g['nodes'][i])
        if 'children' in n:
            kids=[remap[j] for j in n.pop('children') if j in keep]
            if kids:n['children']=kids
        if 'mesh' in n:
            assert i in chosen
            mesh=copy.deepcopy(g['meshes'][n['mesh']])
            for p in mesh['primitives']:
                k=p['material']
                if k not in materials:
                    materials[k]=len(out['materials'])
                    out['materials'].append(g['materials'][k])
                p['material']=materials[k]
                p['indices']=copy_access(p['indices'])
                p['attributes']={key:copy_access(v) for key,v in p['attributes'].items()}
            n['mesh']=len(out['meshes'])
            out['meshes'].append(mesh)
        out['nodes'].append(n)
    if skin:
        s=copy.deepcopy(source_skin)
        s['inverseBindMatrices']=copy_access(s['inverseBindMatrices'])
        s['joints']=[remap[k] for k in s['joints']]
        s['skeleton']=remap[s['skeleton']]
        out['skins']=[s]
    for a in g['animations']:
        action=dict(name=a['name'],channels=[],samplers=[])
        for ch in a['channels']:
            i=ch['target']['node']
            if i not in relevant:continue
            s=a['samplers'][ch['sampler']].copy()
            for k in ('input','output'):s[k]=copy_access(s[k])
            action['channels'].append(dict(sampler=len(action['samplers']),
                target=dict(node=remap[i],path=ch['target']['path'])))
            action['samplers'].append(s)
        if action['channels']:out['animations'].append(action)
    # Players that switch directly from a bent elbow or moving chain must
    # restore the local bind transforms omitted by the next source clip.
    complete(out,buf)
    if not out['animations']:del out['animations']
    out['buffers']=[dict(byteLength=len(buf))]
    header=json.dumps(out,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
    header+=b' '*(-len(header)%4)
    if path.exists():raise FileExistsError(path)
    with path.open('xb') as f:
        f.write(struct.pack('<4sIIII',b'glTF',2,28+len(header)+len(buf),len(header),0x4e4f534a))
        f.write(header)
        f.write(struct.pack('<II',len(buf),0x004e4942))
        f.write(buf)
    return [a['name'] for a in out.get('animations',[])]

def library(src,dest):
    dest.mkdir(exist_ok=True,parents=True)
    records=[]
    for actor,filename in [('alice','Alice'),('rabbit','Rabbit')]:
        source=unpack(src/(filename+'.glb'))
        data={n['extras']['piece']:n['extras'] for n in source[0]['nodes'] if 'mesh' in n}
        def add(key,label,parts,layer,rank=0):
            code=actor+'-'+key
            path=dest/(code+'.glb')
            clips=pack(source,parts,path)
            label=label.replace('.L',' · L').replace('.R',' · R')
            records.append(dict(actor=actor,key=code,label=label,names=parts,rank=rank,
                layer=layer,size=path.stat().st_size,clips=len(clips),motions=clips))
        def layer(*layers):return [k for k,v in data.items() if v['layer'] in layers]
        if actor=='alice':
            add('blouse-set','Blouse',[n for n in layer('Blouse') if not n.startswith('Undersleeve')],'Outfit',6)
            add('long-blouse-set','Blouse & undersleeves',layer('Blouse'),'Assembly',22)
            add('skirt-set','Skirt & lining',layer('Skirt'),'Outfit',7)
            add('boots-set','Boots',layer('Boots'),'Outfit',10)
            add('stockings-set','Stockings & bloomers',layer('Foundations'),'Outfit',15)
            add('hands-set','Hands & nails',[n for n in layer('Body') if n.startswith('Hand.') or ' nail.' in n],'Assembly',17)
            add('head-set','Alice’s head',[k for k,v in data.items() if v['category'] in ('Head','Eyes')],'Assembly',16)
            add('hair-set','Hair & clip',layer('Hair')+['Hair clip'],'Assembly',19)
        else:
            add('spectacles','Spectacles',['Spectacle frame','Lens.L','Lens.R'],'Outfit',5)
            add('coat-set','Tailcoat',layer('Coat'),'Outfit',8)
            add('timepiece','Pocket watch',[k for k,v in data.items() if v['category']=='Pocket watch' and k!='Waistcoat clasp'],'Outfit',12)
            add('chain-set','Watch & chain',layer('Props'),'Outfit',9)
            add('vest-set','Waistcoat',layer('Waistcoat','Shirt'),'Outfit',11)
            add('ears-set','Ears',['Ear.L','Ear.R'],'Outfit',13)
            add('paws-set','Paws',['Paw.L','Paw.R','Down · Paw.L','Down · Paw.R'],'Outfit',14)
            add('head-set','Rabbit’s head',[k for k,v in data.items() if v['category'] in ('Head','Ears','Eyes')],'Assembly',18)
            add('links-set','Chain & clasp',[k for k,v in data.items() if v['category']=='Watch chain' or k=='Waistcoat clasp'],'Assembly',20)
            add('feet-set','Feet & down',['Foot.L','Foot.R','Down · Foot.L','Down · Foot.R'],'Assembly',21)
        for key,d in data.items():
            label={'Pocket watch':'Watch case','Tailcoat':'Coat body','Waistcoat':'Vest front'}.get(key,key)
            add(slug(key),label,[key],d['layer'],{'Hair':3,'Hair clip':4}.get(key,0))
    assert len({r['key'] for r in records})==len(records)
    records.sort(key=lambda r:r['rank'] or 999)
    with (dest/'index.json').open('x',encoding='utf-8') as f:
        json.dump(records,f,ensure_ascii=False,indent=2)
    print(len(records),'assets',sum(x['size'] for x in records),'bytes')

if __name__=='__main__':library(Path(sys.argv[1]),Path(sys.argv[2]))
