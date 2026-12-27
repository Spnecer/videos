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
            (22,11,13,39,-6),(37,13.07,15.27,39,-6),(56,13.21,15.82,39,-4.5),
            (92,14.51,17.09,39,-.83),(119,19.46,21.08,39,6.17),(138,24.51,25.69,39.41,12.41),
            (162,30.77,34.54,36.42,15.21),(196,32.87,40.46,32.67,12.54),(227,32.86,35.42,31.48,2.4),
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
                pivot=self.ear_base+self.ear_axis*91.5
                j('Ear','Head',self.ear_base,pivot)
                j('EarTip','Ear',pivot,self.ear_base+self.ear_axis*164.05)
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
    def arm_radius(self,t):
        r=self.profile(self.arm,t)[0]
        if self.rabbit:return r
        # The pronator and the cuff share a station on the forearm.
        # Taper the extra volume out before the elbow and wrist seams.
        return r+.665*smooth((t-144.)/31.)*smooth((212.-t)/25.)
    def arm_pt(self,s,t,a,offset=0):
        r=self.arm_radius(t)+offset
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
        arm=np.maximum(np.sqrt(across**2+f**2)-self.arm_radius(t),np.maximum(self.arm[0,0]-t,t-self.arm[-1,0]))
        return merge(merge(body,leg,14),arm,12)

    def stay(self,zone,joint,center,radius,blend):
        """Sew an inelastic patch to carry a separate rigid fastener."""
        if not hasattr(self,'stays'):self.stays={}
        self.stays.setdefault(zone,[]).append((joint,np.asarray(center),radius,blend))
        return joint

    def weights(self,q,zone):
        fitted=q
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
        revers=part=='revers'
        if revers:
            # The back of the facing inherits all of the coat's stays.
            zone=('tailcoat',0)
            part='tailcoat'
        w={}
        def add(key,value):
            a=np.broadcast_to(value,(n,))
            if np.any(a>1.e-6):w[key]=w.get(key,0)+a
        def arms(s,t,mask):
            elbow=smooth(.5+(t-self.elbow_t)/(43 if self.rabbit else 54))
            if self.rabbit and part in ('arm','body'):
                # Spread flexion under the elbow crease. Give the larger
                # sleeve a flatter middle arc. Ease out at the sewn ends.
                u=t-self.elbow_t
                inward=f/np.maximum(np.hypot(f,outside),1.)
                bend=smooth((inward-.35)/.53)
                if part=='arm':
                    edge=smooth((inward+.14)/.59)
                    ease=smooth((inward+1.3)/1.45)
                    ease*=smooth((u+33.)/12.)*smooth((30.+5.*edge-u)/11.)
                    width,share,power=47.-4.*bend,.16+.18*bend,1.55
                else:
                    ease=smooth((inward+1.6)/1.85)*smooth((u+31.+2.1*smooth((inward-.70)/.30))/10.)
                    # Limit the bend to the arm. The chest shares this mesh.
                    ease*=smooth((23.-np.hypot(f,outside))/5.)
                    width,share,power=33.+9.*bend,.48,1.25
                a=np.clip(np.abs(u)/width,0.,1.)
                arc=np.where(a>.925,1.-(1.-a)**2/.144375,a/.9625)
                progress=share*arc+(1.-share)*smooth(a**power)
                elbow+=ease*(.5+.5*np.sign(u)*progress-elbow)
            if not self.rabbit and part in ('arm','body'):
                # Broaden the bend on the inside of the elbow. Skin, band
                # and lining share the same angle around the upper arm.
                inward=f/np.maximum(np.hypot(f,outside),1.)
                ease=smooth((inward-0.4)/0.32)
                width=84.+11.*smooth((f-15.5)/2.8)
                elbow+=ease*(smooth(.5+(t-self.elbow_t)/width)-elbow)
                if part=='body':
                    # Spread the fold within 20 mm of the elbow. Ease away
                    # from the inside and keep the back of the arm intact.
                    hinge=1.-smooth(np.abs(t-self.elbow_t)*1.75/20.)
                    elbow+=.34*hinge*smooth((inward+.2)/.5)*(.5-elbow)
            wrist=smooth(.5+(t-self.wrist_t+2)/20)
            shoulder=smooth((t+17)/40)
            if self.rabbit and part=='arm':
                # Spread the sleeve roll across the shoulder under the coat.
                shoulder=smooth((t+32.)/56.)
            collar=smooth((t+37)/25)
            add('Chest',mask*(1-collar))
            add(pair('Clavicle',s),mask*collar*(1-shoulder))
            add(pair('UpperArm',s),mask*collar*shoulder*(1-elbow))
            roll=smooth((t-self.elbow_t-4)/(self.wrist_t-self.elbow_t-5))
            if self.rabbit and part=='arm':
                # Carry the turn around the full cuff under the first stud.
                # Ease back into the original wrist blend below the second.
                band=smooth((t-92.)/22.)*smooth((136.-t)/12.)
                roll+=.88*band*(1.-roll)
            fore=mask*elbow*(1.-wrist)
            if self.rabbit:
                add(pair('Forearm',s),fore*(1.-roll))
                add(pair('Radius',s),fore*roll)
            else:
                # A pair of short interpolation arcs retains soft-tissue
                # volume as the two rigid bones cross. No extra animator dial.
                a=2.*roll
                add(pair('Forearm',s),fore*np.maximum(0.,1.-a))
                add(pair('HalfRoll',s),fore*(1.-np.abs(1.-a)))
                add(pair('Radius',s),fore*np.maximum(0.,a-1.))
            add(pair('Hand',s),mask*wrist)
        def legs(s,mask):
            hip=smooth(.5+(self.hip[2]-z)/(70 if self.rabbit else 56))
            knee=smooth(.5+(self.knee[2]-z)/(58 if self.rabbit else 69))
            ankle=smooth(.5+(self.ankle[2]-z)/37)
            if not self.rabbit and part=='boot':
                # Spread the ankle turn across the instep and both lace facings.
                # Preserve the heel, welt, toe cap and shin-bound upper rim.
                instep=smooth((f-1.)/16.)*smooth((63.-f)/10.)
                instep*=smooth((z-24.)/8.)*smooth((83.-z)/11.)
                ankle+=instep*(smooth((74.-z)/56.)-ankle)
            add('Pelvis',mask*(1-hip))
            add(pair('Thigh',s),mask*hip*(1-knee))
            add(pair('Shin',s),mask*knee*(1-ankle))
            if part=='boot':
                # The last and the forefoot have exactly the same blend
                # across the ball. Split only the foot's share so the
                # upper still follows the shin and the heel stays firm.
                curl=smooth((f-31)/16)
                add(pair('Foot',s),mask*ankle*(1-curl))
                add(pair('Toes',s),mask*ankle*curl)
            else:add(pair('Foot',s),mask*ankle)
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
            narrow=smooth((717.99-z)/3.48)
            broad=smooth((731-z)/24)*smooth((f+6)/28)
            jaw=narrow*lips+broad*(1-lips)
            add('Jaw',jaw);add('Head',1.-jaw)
        elif part=='stock':
            # Ease the top of the standing collar around the moving jaw.
            # The back and lowest seam remain sewn to the shirt. Work in
            # the material coordinates shared by both sides of the garment.
            u=smooth((z-389.)/29.)*smooth((f+36.)/56.)
            # Let the throat side slip on the jaw while the exposed
            # centre of the rolled edge continues to follow the chin.
            crown=smooth((z-407.)/11.)*smooth((26.-ax)/16.)
            radius=np.hypot(ax,f)+.22*(z-419.)
            grain=.57+.43*smooth((radius-33.4)/3.8)
            give=u*(.51-.42*crown*grain)
            spine(1.-u);add('Head',give);add('Jaw',u-give)
        elif part=='arm':
            if self.rabbit:
                # The inside of the coat sleeve follows the axillary web.
                # Preserve the axillary patch under the shoulder and leave the cuff free.
                rx=self.profile(self.trunk,z)[0]
                roll=smooth((ax-rx+54.)/126.)*smooth((outside+34.)/17.)
                patch=smooth((54.-t)/19.)*smooth((t-4.)/18.)
                patch*=smooth((20.-outside)/20.)*smooth((30.-f)/20.)
                ease=.5*patch*(1.-roll)
                # Share more of the rear shoulder roll with the upper arm.
                # Keep the sewn pipe, the crown and the inner edge seated.
                rear=smooth((t-26.)/10.)*smooth((-f-9.)/6.)
                rear*=smooth((6.-outside)/16.)*smooth((outside+1.04+.40*t)/5.)
                ease*=1.-.33*rear
                # Seat the crown on the chest and release it toward the arm.
                crown=smooth((42.-t)/66.)*smooth((z-310.)/25.)
                inside=smooth((t-10.)/14.)*smooth((f+4.)/15.)*smooth(-outside/9.)
                ease+=crown*(1.-inside)*(1.-ease)
                # Ease the inner roll over a longer arc as the arm comes
                # forward. The collar seam, back and lower sleeve stay fixed.
                turn=smooth(f/16.)*smooth((outside+22.)/16.)
                turn*=smooth((t+15.)/9.)*smooth((32.-t)/16.)
                carry=smooth((t+37.)/88.)
                spine(ease*(1.-turn)+turn*(1.-carry))
                arms(s,t,(1.-ease)*(1.-turn))
                add(pair('UpperArm',s),turn*carry)
            else:arms(s,t,full)
        elif part=='sleeve':
            # Keep the sleeve cap round as the humerus rolls. End the
            # gathers at the elbow with a narrow band of blended weights.
            elbow=.40*smooth((t-self.elbow_t+15)/34)
            add(pair('UpperArm',s),1-elbow)
            add(pair('Forearm',s),elbow)
        elif part in ('leg','boot'):legs(s,full)
        elif part in ('tailcoat','skirt'):
            free=smooth((self.belt+(3 if self.rabbit else -7)-z)/(100 if self.rabbit else 103))
            if self.rabbit:
                rise=smooth((256-z)/72)
                free=np.maximum(free,rise*smooth((f+24)/70))
            spine(1-free)
            for k in (-1,1):
                side=smooth(.5+k*x/(28 if self.rabbit else 75))*free
                if self.rabbit:
                    # Load the front edge over the flexed thigh but leave the
                    # centre back, vent and trailing corners free to swing.
                    front=smooth((f+26)/72)*rise
                    carried=(.765+.061*smooth((225-z)/59))*side*front
                    add(pair('Panel',k),carried)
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
            if self.rabbit:
                # Spread the change from chest to upper arm over the fold.
                # A sharp gradient traps the back of the arm in a deep roll.
                turn=smooth((ax-rx+52.0)/124.0)*smooth((t+20.)/20.)*smooth((outside+34.)/17.)
                patch=smooth((z-300.)/25.)*smooth((396.-z)/14.)*smooth((ax-22.)/20.)
                patch*=smooth((40.-np.abs(f))/14.)*smooth((outside+47.)/14.)
                patch*=smooth((69.-t)/18.)*smooth((52.-t+.16*f)/23.)*smooth((52.-t)/10.)
                patch*=np.where(turn>arm,smooth((arm-.05)/.40),1.)
                arm+=patch*(turn-arm)
            leg=(1-arm)*smooth((self.hip[2]+34-z)/30)
            spine(1-arm-leg)
            for k in (-1,1):
                mask=smooth(.5+k*x/14)
                arms(k,t,arm*mask)
                legs(k,leg*mask)
        elif part=='hand':
            import digits
            digits.bind(self,s,q,add)
        elif part=='foot':
            k=smooth((f-31)/16)
            add(pair('Foot',s),1-k)
            add(pair('Toes',s),k)
        else:spine(full)
        # Backings may overlap. Preserve each rigid sewing centre and
        # distribute only the surrounding cloth between its neighbours.
        pieces={}
        floating=np.ones(n)
        total=np.zeros(n)
        for joint,center,radius,blend in getattr(self,'stays',{}).get(zone,[]):
            dist=np.linalg.norm(q-center,axis=1)
            pin=1.-smooth((dist-radius)/blend)
            # Keep the gold rigid but let the linen bend under the shank.
            if not self.rabbit and part=='arm':pin*=.32
            if not np.any(pin):continue
            priority=pin/np.maximum(1.-pin,1.e-9)
            pieces[joint]=pieces.get(joint,0.)+priority
            total+=priority
            floating*=1.-pin
        if pieces:
            for key in w:w[key]=w[key]*floating
            for key,score in pieces.items():
                add(key,(1.-floating)*score/np.maximum(total,1.e-20))
        if self.rabbit and part=='body' and 'Thigh.R' in w and 'Thigh.L' in w:
            # Broaden the transition at the back of the thighs. Both sides
            # share the same falloff, preserving the total leg influence.
            xx,ff,zz=(fitted*1.75).T
            bridge=smooth((23.-np.abs(xx))/20.7)
            bridge*=smooth((61.-np.abs(ff+52.))/31.)*smooth((70.-np.abs(zz-430.))/45.)
            move=.16*bridge*(w['Thigh.L']-w['Thigh.R'])
            w['Thigh.R']=w['Thigh.R']+move
            w['Thigh.L']=w['Thigh.L']-move
        if self.rabbit and part in ('body','spine') and 'Spine' in w and 'Chest' in w:
            # Let the linen, breast and brocade turn together between the two
            # rigid shanks at 308 and 332. Extend the transition at the sides.
            # Keep the watch pocket, armholes and top facing on their stays.
            front=f/np.maximum(np.hypot(ax,f),1.)
            band=smooth((front-.44)/.52)*smooth((100.-ax)/18.)
            band*=smooth((z-304.)/8.)*smooth((354.-z)/21.)
            flare=smooth((ax-7.)/44.)
            t=np.clip((z-309.5+flare)/(22.+10.*flare),0.,1.)
            # A straight bias between eased ends limits peak stretch.
            r=.095
            share=np.where(t<r,t*t/(2.*r),t-.5*r)
            share=np.where(t>1.-r,1.-r-(1.-t)**2/(2.*r),share)/(1.-r)
            move=band*((w['Spine']+w['Chest'])*share-w['Chest'])
            w['Spine']=w['Spine']-move
            w['Chest']=w['Chest']+move
        if revers:
            # The long outside edge yields toward the breast. The neckline
            # and the edge at the first button stay sewn to the jacket.
            cover=smooth((s*x-16.)/49.)*smooth((z-322.)/30.)*smooth((402.-z)/17.)
            for key in w:w[key]=w[key]*(1.-cover)
            add(pair('Revers',s),cover)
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
            import digits
            digits.frame(self,s)

    def create_base(self):
        self.detail_bones()
        from axes import add_articulation
        add_articulation(self)
        a=self.actor;r=self.rabbit
        felt=material('Oat rib knit',(.497,.381,.264),.81,weave=(1.92,(.752,.609,.41)),grain=.48)
        ivory=_paint('Ivory undercoat',(.883,.741,.575),.827,sheen=.133,texture=.68)
        skin=material('Warm bisque',(.324,.177,.096),.767,grain=.054)
        ob=a.piece('Body','Body',('body',0),'Foundation')
        torso=ob.solid(self.volume,(-206,-86,10),(206,87,self.neck+41),2.5 if r else 2.25,ivory if r else felt)
        if r:
            # Bend the calf inward over the two hocks. The correction goes
            # to zero at the pelvis and below the ankle, before binding.
            v=xyz(torso)
            x,f,z=v.T
            hock=smooth((z-24.)/31.)*smooth((114.-z)/53.)
            arc=smooth((z-39.)/52.)*smooth((149.-z)/52.)
            v[:,0]=x-.114*(x-np.sign(x)*39.)*hock
            v[:,1]=f-.12*(f+5.)*hock-8.3*arc
            # Round the outside of each thigh and taper it into the calf.
            # The inner edge vanishes before the two sides meet. All of
            # this is in the rest form, before skin weights and fur roots.
            thigh=smooth((z-98.)/48.)*smooth((210.-z)/39.)
            lower=smooth((z-50.)/30.)*smooth((164.-z)/52.)
            hind=smooth((z-76.)/38.)*smooth((169.-z)/41.)
            heel=smooth((z-30.)/34.)*smooth((137.-z)/45.)
            radial=(np.abs(x)-38.)/30.
            side=np.sign(x)*smooth((np.abs(x)-3.)/12.)
            v[:,0]+=side*((1.71+2.8*radial)*thigh-.67*lower)
            v[:,1]-=2.27*hind+1.7*heel+1.35*thigh*smooth((22.-f)/28.)
            # Tuck the bridge between the arm and chest under the sleeve.
            # The same fold on both sides follows the shoulder landmarks.
            sx,sf,sz=self.shoulder
            d=np.sqrt(((np.abs(x)-sx-7.)/16.)**2+((f-sf)/28.)**2+((z-sz+42.)/26.)**2)
            fold=smooth((1.-d)/.86)
            v[:,0]-=np.sign(x)*3.*fold
            v[:,2]+=9.*fold
            torso.data.vertices.foreach_set('co',(v*AXIS*U).astype(np.float32).ravel())
            torso.data.update()
        if not r:
            # The removable clothes reveal an uninterrupted knitted base.
            torso.data.materials.append(skin)
            zs=xyz(torso)[:,2]
            for f in torso.data.polygons:
                if all(zs[i]>641 for i in f.vertices):f.material_index=1
        for sign in (-1,1):
            h=a.piece(pair('Paw' if r else 'Hand',sign),'Body',('hand',sign),'Hands')
            import digits
            def hand(x,f,z):return digits.shape(self,sign,x,f,z)
            cx=sign*self.wrist[0];cz=self.wrist[2]
            h.solid(hand,(cx-41,-24,cz-51),(cx+41,31,cz+21),.66 if r else .623,ivory if r else skin)
            if not r:digits.nails(self,sign)
            foot=a.piece(pair('Foot',sign),'Body',('foot',sign),'Feet')
            def last(x,f,z):
                q=(sign*x-self.ankle[0],f,z)
                if r:
                    # Keep both heels round. Taper only the front of the last.
                    q=(q[0]/(1.-.093*smooth((f-12.)/42.)),f,z)
                    upper=egg(q,(0,-4,30.5,14.37,18.39,23.8))
                    upper=merge(upper,egg(q,(0,5.49,25.12,17.73,29.3,20.33)),14.76)
                    upper=merge(upper,egg(q,(0,31.73,20.81,24.92,52.46,19.98)),10.43)
                    for i in (-1,0,1):
                        upper=merge(upper,egg(q,(i*18.72,69.62-abs(i)*4.37,18.12,13.85,31.61,17.29)),6.37)
                else:
                    upper=egg(q,(0,0,35,12.9,14.2,21))
                    upper=merge(upper,egg(q,(0,10,20,14.8,24,15)),5)
                    upper=merge(upper,egg(q,(0,36,16,17.5,32,8.3)),9)
                return upper
            cx=sign*self.ankle[0]
            shoe=foot.solid(last,(cx-36,-34,-4),(cx+36,107,62),1.55,ivory if r else felt)
            if r:
                # Sculpt each toe valley above the pad, leaving the planted
                # vertices and the front-to-back toe hinge in place.
                v=xyz(shoe)
                x, f, z = v.T
                u = sign*x-39.
                # Waist of the foot around the leg. Vanishes by the toe-weight blend at f=31.
                neck = smooth((z-26.)/17.)*(1.-smooth((f-7.)/21.))
                # Height reduction only on the toe dome. The padded sole is left intact.
                pad = smooth((z-9.)/22.)
                dome = smooth((f-9.)/53.)
                crease = np.exp(-((np.abs(u)-8.55)/2.05)**2)*smooth((f-48.)/24.)
                out = v.copy()
                out[:, 0] = sign*(39.+u*(1.-.058*neck))
                out[:, 1] = f-.078*(f+6.)*neck
                out[:, 2] = z-pad*(3.25*dome+2.55*crease)
                x,f,z=out.T
                u=sign*x-39.
                ankle=smooth((z-25.)/19.)*smooth((28.-f)/25.)
                valley=np.exp(-((np.abs(u)-8.55)/2.37)**2)*smooth((f-43.)/25.)*smooth((z-7.)/11.)
                out[:,0]=sign*(39.+u*(1.-.111*ankle))
                out[:,1]=f-.103*(f+5.)*ankle-4.25*valley*smooth((f-76.)/15.)
                out[:,2]=z-3.1*valley
                # Flatten only the plantar surface under the three toe lobes.
                # Heel, toe hinge, fur-bearing surface and toe relief stay fixed.
                contact=smooth((out[:,1]-44.)/13.)*(1.-smooth((out[:,2]-1.03)/3.18))
                out[:,2]*=1.-contact
                shoe.data.vertices.foreach_set('co',(out*AXIS*U).astype(np.float32).ravel())
                shoe.data.update()
            else:
                # The insole rises between the heel and the ball of the foot.
                v=xyz(shoe)
                v[:,2]+=8.85*np.exp(-((v[:,1]-15.)/18.)**2)*smooth((34.-v[:,2])/24.)
                shoe.data.vertices.foreach_set('co',(v*AXIS*U).astype(np.float32).ravel())
                shoe.data.update()
        if r:
            tail=a.piece('Cotton tail','Body','Tail','Foundation')
            tail.ball((0,-84,235),(33,35,35),ivory,n=38)
            tail.finish()
