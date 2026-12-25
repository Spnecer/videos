"""Neutral armatures, fitted bodies and common tailoring measurements."""
from forms import *
from fibre import _merge as merge, _ell as egg, _paint
from linen import material

class Pattern:
    def __init__(self,actor):
        self.actor=actor
        self.rabbit=r=actor.rabbit
        # Narrowest waist to shoulders, neck and pelvis. z, radius x, radius f, depth.
        self.trunk=np.array(spline(([
            (198,10,14,-3),(204,35,38,-3),(225,59,58,-1),(250,68,67,0),
            (274,70,69,2),(300,66,65,3),(330,60,57,2),(357,56,52,1),
            (374,55,49,0),(385,51,43,0),(394,41,38,0),(404,31,30,0),
            (424,29,28,0),(442,32,31,0),(458,27,26,0),(464,10,10,0)
        ] if r else [
            (444,7,9,0),(453,26,23,-2),(474,43,31,-3),(495,41,30,-1),
            (520,34,26,0),(545,32,25,0),(569,37,29,0),(595,43,32,0),
            (616,45,31,0),(630,46,27,0),(639,39,23,0),(646,26,19,0),
            (654,17,16,0),(674,16,16,-1),(697,17,17,-2),(709,9,10,-3)
        ]),5))
        # Leg cross-sections share a single centre line with pants, hose and footwear.
        self.legs=np.array(spline(([
            (22,11,13,39,-6),(37,14,16,39,-6),(56,15,17,39,-5),
            (92,18,21,39,-2),(119,21,23,39,5),(138,25,27,39,10),
            (162,33,38,38,9),(196,36,43,37,4),(227,34,36,35,0),
            (254,27,29,34,-1),(273,10,13,32,-1)
        ] if r else [
            (25,9,10,35,0),(42,12,12,35,0),(70,13,12.5,35,0),
            (100,14,14,35,-1),(154,18,18,34,-3),(196,19,20,34,-3),
            (237,16,17,33,0),(267,16.5,18,33,3),(300,18,19,32,1),
            (361,20,21,30,0),(429,22,25,27,-1),(456,23,26,24,-2),
            (483,19,21,23,-2),(496,9,10,22,-1)
        ]),4))
        self.ankle=np.array((39,-6,39) if r else (35,0,45))
        self.knee=np.array((39,10,138) if r else (33,3,267))
        self.hip=np.array((35,0,235) if r else (24,-2,471))
        self.shoulder=np.array((54.,0,374) if r else (47.,0,628))
        self.alpha=radians(38 if r else 37)
        self.down=np.array([sin(self.alpha),0.,-cos(self.alpha)])
        self.out=np.array([cos(self.alpha),0.,sin(self.alpha)])
        self.elbow_t=79 if r else 116
        self.wrist_t=145 if r else 219
        self.elbow=self.shoulder+self.elbow_t*self.down
        self.wrist=self.shoulder+self.wrist_t*self.down
        self.hand=self.wrist+self.down*(29 if r else 48)
        self.arm=np.array(spline(([
            (-15,6),(-8,14),(6,17),(25,16),(55,14.5),(79,14),(97,15),(120,14),(145,11.6),(155,10)
        ] if r else [
            (-14,5),(-8,13),(4,16),(28,15.5),(72,13),(104,11.6),(116,11.7),
            (137,12.7),(158,12.5),(191,10),(215,8.4),(228,7.6)
        ]),4))
        self.base=243 if r else 479
        self.belt=282 if r else 538
        self.collar=402 if r else 645
        self.neck=433 if r else 687
        self.crown=476 if r else 752
        self.ear_base=np.array([23.,-9,511])
        self.ear_axis=unit([.365,-.083,1.])
        self.bones()
    def bones(self):
        def joint(label,parent,head,tail):
            if np.isscalar(head):head=(0,0,head)
            if np.isscalar(tail):tail=(0,0,tail)
            self.actor.spec[label]=(parent,np.asarray(head,float),np.asarray(tail,float))
        joint('Root',None,0,31)
        joint('Pelvis','Root',self.base,self.belt)
        joint('Spine','Pelvis',self.belt,self.shoulder[2]-32)
        joint('Chest','Spine',self.shoulder[2]-32,self.collar)
        joint('Neck','Chest',self.collar,self.neck)
        joint('Head','Neck',self.neck,self.crown+30)
        for s in (-1,1):
            reflect=[s,1,1]
            def j(name,parent,a,b):
                joint(pair(name,s),parent if parent in ['Chest','Pelvis','Head'] else pair(parent,s),a*reflect,b*reflect)
            j('Clavicle','Chest',np.array([6,0,self.shoulder[2]+2]),self.shoulder)
            j('UpperArm','Clavicle',self.shoulder,self.elbow)
            j('Forearm','UpperArm',self.elbow,self.wrist)
            j('Hand','Forearm',self.wrist,self.hand)
            j('Thigh','Pelvis',self.hip,self.knee)
            j('Shin','Thigh',self.knee,self.ankle)
            j('Foot','Shin',self.ankle,self.ankle+[0,55,-24])
            if self.rabbit:
                j('Ear','Head',self.ear_base,self.ear_base+self.ear_axis*145)
            else:
                j('Skirt','Pelvis',np.array([28,0,528]),np.array([66,0,208]))
        if self.rabbit:
            joint('Tail','Pelvis',(0,-61,241),(0,-120,228))
    @staticmethod
    def profile(rows,t):
        return [np.interp(t,rows[:,0],col) for col in rows.T[1:]]
    def trunk_pt(self,z,a,offset=0):
        rx,rf,f=self.profile(self.trunk,z)
        return np.array(((rx+offset)*sin(a),f+(rf+offset)*cos(a),z))
    def arm_pt(self,s,t,a,offset=0):
        r=self.profile(self.arm,t)[0]+offset
        p=self.shoulder+self.down*t+self.out*(sin(a)*r)
        p[1]+=cos(a)*r
        return p*[s,1,1]
    def leg_pt(self,s,z,a,offset=0):
        rx,rf,x,f=self.profile(self.legs,z)
        return np.array((s*(x+(rx+offset)*sin(a)),f+(rf+offset)*cos(a),z))
    def volume(self,x,f,z):
        x=np.abs(x)
        def ellipse(x,f,z,table):
            rx,rf,*p=self.profile(table,z)
            ctr,depth=(p if len(p)==2 else (0,p[0]))
            r=(np.sqrt(((x-ctr)/rx)**2+((f-depth)/rf)**2)-1)*np.minimum(rx,rf)
            return np.maximum(r,np.maximum(z-table[-1,0],table[0,0]-z))
        body=ellipse(x,f,z,self.trunk)
        leg=ellipse(x,f,z,self.legs)
        t=(x-self.shoulder[0])*self.down[0]+(z-self.shoulder[2])*self.down[2]
        across=(x-self.shoulder[0])*self.out[0]+(z-self.shoulder[2])*self.out[2]
        arm=np.maximum(np.sqrt(across**2+f**2)-self.profile(self.arm,t)[0],np.maximum(self.arm[0,0]-t,t-self.arm[-1,0]))
        return merge(merge(body,leg,14),arm,12)

    def weights(self,q,zone):
        if getattr(self,'recut',False) and not isinstance(zone,str):
            from fit_lengths import material_stations
            q=material_stations(q,zone)
        """Continuous skin fields shared between the form and corresponding garments."""
        x,f,z=q.T
        ax=np.abs(x)
        n=len(q)
        full=np.ones(n)
        if isinstance(zone,str):return {zone:full}
        part,s=zone
        w={}
        def add(key,value):
            a=np.broadcast_to(value,(n,))
            if np.any(a>1.e-6):w[key]=w.get(key,0)+a
        def arms(s,t,mask):
            elbow=smooth(.5+(t-self.elbow_t)/(43 if self.rabbit else 54))
            wrist=smooth(.5+(t-self.wrist_t+2)/20)
            shoulder=smooth((t+17)/40)
            collar=smooth((t+37)/25)
            add('Chest',mask*(1-collar))
            add(pair('Clavicle',s),mask*collar*(1-shoulder))
            add(pair('UpperArm',s),mask*collar*shoulder*(1-elbow))
            roll=smooth((t-self.elbow_t-4)/(self.wrist_t-self.elbow_t-5))
            add(pair('Forearm',s),mask*elbow*(1-wrist)*(1-roll))
            add(pair('Radius',s),mask*elbow*(1-wrist)*roll)
            add(pair('Hand',s),mask*wrist)
        def legs(s,mask):
            hip=smooth(.5+(self.hip[2]-z)/(70 if self.rabbit else 56))
            knee=smooth(.5+(self.knee[2]-z)/(58 if self.rabbit else 69))
            ankle=smooth(.5+(self.ankle[2]-z)/37)
            add('Pelvis',mask*(1-hip))
            add(pair('Thigh',s),mask*hip*(1-knee))
            add(pair('Shin',s),mask*knee*(1-ankle))
            add(pair('Foot',s),mask*ankle)
        def spine(mask):
            lumbar=smooth(.5+(z-self.belt)/58)
            chest=smooth(.5+(z-self.shoulder[2]+32)/65)
            neck=smooth(.5+(z-self.collar)/28)
            skull=smooth(.5+(z-self.neck)/26)
            add('Pelvis',mask*(1-lumbar))
            add('Spine',mask*lumbar*(1-chest))
            add('Chest',mask*chest*(1-neck))
            add('Neck',mask*neck*(1-skull))
            add('Head',mask*skull)
        t=(ax-self.shoulder[0])*self.down[0]+(z-self.shoulder[2])*self.down[2]
        outside=(ax-self.shoulder[0])*self.out[0]+(z-self.shoulder[2])*self.out[2]
        if part=='face':
            # Pin the brow and cranium while a graded lower-cheek envelope
            # carries the jaw. Densify the blend along the lip opening.
            lips=smooth((15-ax)/6)*smooth((f-39)/14)
            narrow=smooth((719.15-z)/4.47)
            broad=smooth((731-z)/24)*smooth((f+6)/28)
            jaw=narrow*lips+broad*(1-lips)
            add('Jaw',jaw);add('Head',1.-jaw)
        elif part=='arm':arms(s,t,full)
        elif part=='sleeve':
            # Keep the sleeve cap round as the humerus rolls. End the
            # gathers at the elbow with a narrow band of blended weights.
            elbow=.40*smooth((t-self.elbow_t+15)/34)
            add(pair('UpperArm',s),1-elbow)
            add(pair('Forearm',s),elbow)
        elif part=='leg':legs(s,full)
        elif part in ('tailcoat','skirt'):
            free=smooth((self.belt+(3 if self.rabbit else -7)-z)/(100 if self.rabbit else 103))
            if self.rabbit:
                rise=smooth((278-z)/64)
                free=np.maximum(free,rise*smooth((f+24)/70))
            spine(1-free)
            for k in (-1,1):
                side=smooth(.5+k*x/(28 if self.rabbit else 75))*free
                if self.rabbit:
                    # Load the front edge over the flexed thigh but leave the
                    # centre back, vent and trailing corners free to swing.
                    front=smooth((f+26)/72)*rise
                    carried=.826*side*front
                    add(pair('Thigh',k),carried)
                    add(pair('Coattail',k),side-carried)
                else:
                    # Front gores ride up with the lifted thigh. The upper waistband
                    # and the back of the skirt keep their own secondary response.
                    contact=.64*smooth((f+15)/124)*smooth((428-z)/62)*(.39+.61*smooth((z-169)/101))
                    add(pair('Thigh',k),side*contact)
                    add(pair('Skirt',k),side*(1-contact))
        elif part=='body':
            # Joint partitions fade into the trunk across the axilla and pelvis.
            rx=self.profile(self.trunk,z)[0]
            proximity=smooth((ax-rx+10)/21)*smooth((t+20)/20)
            arm=proximity*smooth((outside+34)/17)
            leg=(1-arm)*smooth((self.hip[2]+34-z)/30)
            spine(1-arm-leg)
            for k in (-1,1):
                mask=smooth(.5+k*x/14)
                arms(k,t,arm*mask)
                legs(k,leg*mask)
        elif part=='hand':
            # Carpal flexion and distinct metacarpals let the hand close around a prop.
            h=(q*[s,1,1]-self.wrist)@self.down
            flex=smooth((h-(10 if self.rabbit else 22))/(10 if self.rabbit else 9))
            thumb=smooth((f-8)/5)*smooth((h-4)/13)
            spread=[-10,-3.3,3.3,10] if self.rabbit else [-10.5,-4,3.5,10.6]
            contributions=np.exp(-((f[:,None]-np.array(spread)[None,:])/3.45)**2)
            contributions/=np.maximum(contributions.sum(axis=1,keepdims=True),1.e-30)
            add(pair('Thumb',s),thumb)
            add(pair('Hand',s),(1-thumb)*(1-flex))
            for idx,key in enumerate(['Little','Ring','Middle','Index']):
                strength=contributions[:,idx]*flex*(1-thumb)
                if self.rabbit:add(pair(key,s),strength)
                else:
                    length=[19,26,28,24][idx]
                    knuckle=smooth(.5+(h-25-length*.45)/6)
                    tip=smooth(.5+(h-25-length*.775)/5)
                    add(pair(key,s),strength*(1-knuckle))
                    add(pair(key+'Mid',s),strength*knuckle*(1-tip))
                    add(pair(key+'Tip',s),strength*tip)
            if not self.rabbit:
                bend=smooth(.5+(h-18)/6)
                w[pair('Thumb',s)]=thumb*(1-bend)
                add(pair('ThumbTip',s),thumb*bend)
        elif part=='foot':
            k=smooth((f-31)/16)
            add(pair('Foot',s),1-k)
            add(pair('Toes',s),k)
        else:spine(full)
        # Web skins use four influences. Renormalise once for the master and the GLB.
        keys=list(w)
        a=np.array(list(w.values())).T
        assert np.allclose(a.sum(axis=1),1.,atol=.00002),(part,a.sum(axis=1).min())
        if a.shape[1]>4:
            ids=np.argsort(-a,axis=1,kind='stable')[:,4:]
            np.put_along_axis(a,ids,0.,axis=1)
        a[a<.00005]=0
        total=a.sum(axis=1)
        assert np.min(total)>.82,(self.actor.name,part,total.min(),q[total.argmin()])
        return {key:val for key,val in zip(keys,(a/total[:,None]).T) if np.any(val)}
    def detail_bones(self):
        for s in (-1,1):
            reflect=np.array([s,1,1])
            def make(name,parent,a,b):
                self.actor.spec[pair(name,s)]=(parent,np.asarray(a)*reflect,np.asarray(b)*reflect)
            if self.rabbit:
                make('Coattail','Pelvis',[42,-35,281],[72,-87,114])
            palm=13 if self.rabbit else 25
            for i,key in enumerate(['Little','Ring','Middle','Index','Thumb']):
                depth=[-10.5,-4.,3.5,10.6,14][i]
                d=palm if i<4 else 8
                a=self.wrist+self.down*d+[0,depth,0]
                b=a+self.down*([15,17,17,15,12][i] if self.rabbit else [19,26,28,24,20][i])
                if i==4:b=b+[0,6,0]-self.out*5
                make(key,pair('Hand',s),a,b)

    def create_base(self):
        self.detail_bones()
        from axes import add_articulation
        add_articulation(self)
        a=self.actor;r=self.rabbit
        felt=material('Oat rib knit',(.61,.48,.354),.79,weave=(1.74,(.94,.76,.53)),grain=.48)
        ivory=_paint('Ivory undercoat',(.92,.837,.681),.82,sheen=.16,texture=.68)
        skin=material('Warm bisque',(.611,.331,.197),.736,grain=.054)
        ob=a.piece('Body','Body',('body',0),'Foundation')
        torso=ob.solid(self.volume,(-206,-86,10),(206,87,self.neck+41),2.5 if r else 2.25,ivory if r else felt)
        if not r:
            # The removable clothes reveal an uninterrupted knitted base.
            torso.data.materials.append(skin)
            zs=xyz(torso)[:,2]
            for f in torso.data.polygons:
                if all(zs[i]>641 for i in f.vertices):f.material_index=1
        for sign in (-1,1):
            h=a.piece(pair('Paw' if r else 'Hand',sign),'Body',('hand',sign),'Hands')
            def hand(x,f,z):
                diff=(sign*x-self.wrist[0],z-self.wrist[2])
                v=diff[0]*self.down[0]+diff[1]*self.down[2]
                u=diff[0]*self.out[0]+diff[1]*self.out[2]
                p=(u,f,v)
                palm=egg(p,(0,0,8,12.31,15.46,15.9) if r else (0,0,12,8.43,14.24,17.29))
                palm=merge(palm,egg(p,(0,0,0,11.8,11.8,9) if r else (0,0,0,8.5,8.5,9)),3)
                for j,depth in enumerate([-10.5,-4,3.5,10.6]):
                    # Round caps, a broader proximal segment and subtle ridges at
                    # the true flexion landmarks replace a single tapered ellipsoid.
                    tip=([28,30,30,28] if r else [44,51,53,49])[j]
                    length=tip-(13 if r else 25)
                    root=tip-length
                    w=([4.76,4.93,4.96,4.71] if r else [2.77,3.02,3.1,3.03])[j]
                    along=np.clip((v-root)/length,0.,1.)
                    bend=along*(2.47 if r else 2.71)
                    spread=depth*(1+(0.21 if r else .072)*along)
                    crown=w*(1.109-.145*along+.088*np.exp(-((along-.43)/.105)**2)+.052*np.exp(-((along-.734)/.079)**2))
                    h=v-np.clip(v,root-w*1.09,tip-w*.943)
                    digit=np.sqrt(((u+bend)/(1.46 if r else 1.09))**2+(f-spread)**2+h*h)-crown
                    palm=merge(palm,digit,1.29 if r else 1.11)
                thumb=egg((u+.39*(v-6),f-.286*(v-12),v),(0,13,13,6.1,5.48,11.8) if r else (0,13.32,16.3,4.71,4.58,13.8))
                thumb=merge(thumb,egg(p,(-5.65,16.5,20.1,5.5,4.7,5.8) if r else (-7.66,18.3,25.1,3.43,3.54,5.13)),2.07)
                return merge(palm,thumb,3.1)
            cx=sign*self.wrist[0];cz=self.wrist[2]
            h.solid(hand,(cx-55,-27,cz-61),(cx+55,29,cz+21),.98 if r else .73,ivory if r else skin)
            foot=a.piece(pair('Foot',sign),'Body',('foot',sign),'Feet')
            def last(x,f,z):
                q=(sign*x-self.ankle[0],f,z)
                if r:
                    upper=egg(q,(0,-5,31,16,20,24))
                    upper=merge(upper,egg(q,(0,21,18.5,25.9,42.6,17.67)),8.7)
                    for i in (-1,0,1):
                        upper=merge(upper,egg(q,(i*18.6,60-abs(i)*4.07,17.7,13.4,26.9,16.88)),4.57)
                else:
                    upper=egg(q,(0,0,35,12.9,14.2,21))
                    upper=merge(upper,egg(q,(0,10,20,14.8,24,15)),5)
                    upper=merge(upper,egg(q,(0,36,16,17.5,32,8.3)),9)
                return upper
            cx=sign*self.ankle[0]
            foot.solid(last,(cx-36,-34,-4),(cx+36,91,62),1.55,ivory if r else felt)
        if r:
            tail=a.piece('Cotton tail','Body','Tail','Foundation')
            tail.ball((0,-84,235),(33,35,35),ivory,n=38)
            tail.finish()
