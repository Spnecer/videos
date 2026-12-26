// Standalone C++17 software rasterizer for the two modular Wonderland portraits.
// Linear-light triangle shading, area-light depth passes and supersampled resolve.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
#include <stdexcept>
#include <zlib.h>
using namespace std;
constexpr float PI=3.14159265359f;
struct V {
    float x=0,y=0,z=0;
    V operator+(V v)const{return {x+v.x,y+v.y,z+v.z};}
    V operator-(V v)const{return {x-v.x,y-v.y,z-v.z};}
    V operator*(float s)const{return {x*s,y*s,z*s};}
    V operator*(V v)const{return {x*v.x,y*v.y,z*v.z};}
};
float dot(V a,V b){ return a.x*b.x+a.y*b.y+a.z*b.z; }
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V unit(V a){return a*(1/sqrtf(max(1.e-16f,dot(a,a))));}
float sat(float v){return min(1.f,max(0.f,v));}
float sq(float v){return v*v;}
float bell(float x,float y){return expf(-x*x-y*y);}
float smooth(float v){return sat(v)*sat(v)*(3-2*sat(v));}
V mix(V a,V b,float t){return a*(1-t)+b*t;}
uint32_t scramble(uint32_t x){
    x^=x>>16; x*=0x7feb352dU; x^=x>>15; x*=0x846ca68bU; x^=x>>16;
    return x;
}
float pixelHash(int x,int y){return (scramble(uint32_t(x)*115249U+uint32_t(y)*8359441U)&0xffffff)*(1.f/16777216);}
float noise(float x,float y){
    int a=floorf(x),b=floorf(y);
    float u=smooth(x-a),v=smooth(y-b);
    return (pixelHash(a,b)*(1-u)+pixelHash(a+1,b)*u)*(1-v)+(pixelHash(a,b+1)*(1-u)+pixelHash(a+1,b+1)*u)*v;
}
struct Random {
    uint32_t seed=183729;
    float next(){seed=seed*1664525u+1013904223u;return (seed>>8)*(1.f/16777216);}
    float sym(){return 2*next()-1;}
    V vec(){return {sym(),sym(),sym()};}
};
enum Surface : uint32_t { Plain, Skin, Hair, Linen, Tweed, Gold, Glass, Fur, Glint, Ear, Shoe, FaceCoat, FaceFibre, Cornea, Complexion };
struct Vertex {V p,n,c;};
struct Info {uint32_t nv,ni,kind,actor;float rough,metal;};
struct Mesh {Info h;vector<Vertex> v;vector<uint32_t> i;vector<uint8_t> coatKind{};};
static_assert(sizeof(Vertex)==36 && sizeof(Info)==24);
using Geometry=vector<Mesh>;
Geometry load(string filename){
    ifstream f(filename,ios::binary);
    Geometry meshes;
    Info h;
    while(f.read((char*)&h,sizeof(h))){
        if(h.nv>5000000 || h.ni>15000000 || h.ni%3)throw runtime_error("Bad mesh header");
        Mesh m{h,vector<Vertex>(h.nv),vector<uint32_t>(h.ni)};
        f.read((char*)m.v.data(),h.nv*sizeof(Vertex));
        f.read((char*)m.i.data(),h.ni*sizeof(uint32_t));
        if(!f || any_of(m.i.begin(),m.i.end(),[&](uint32_t i){return i>=h.nv;}))throw runtime_error("Bad index buffer");
        meshes.push_back(move(m));
    }
    if(meshes.empty())throw runtime_error("No input meshes");
    return meshes;
}
// Grow directional fur on the exported mesh cores. The ribbons are actual triangles
// in world space with tapered tips and real depth against the eyelids and glasses.
void groom(Geometry& model) {
    Random r;
    Mesh fur{{0,0,Fur,1,.81f,0},{},{}}, hair{{0,0,Hair,0,.61f,0},{},{}};
    for(auto& m:model){
        bool curls=m.h.kind==Hair;
        bool cheek=m.h.kind==FaceCoat || m.h.kind==FaceFibre;
        if(!curls && !cheek && m.h.kind!=Fur && m.h.kind!=Ear) continue;
        Mesh& strands=curls?hair:fur;
        for(size_t i=0;i<m.i.size();i+=3){
            auto a=m.v[m.i[i]], b=m.v[m.i[i+1]], c=m.v[m.i[i+2]];
            V cp=cross(b.p-a.p,c.p-a.p);
            float area=.5f*sqrtf(dot(cp,cp));
            int count=int(area*(curls?.38f:1.04f)+r.next());
            for(int j=0;j<count;++j){
                float u=r.next(),v=r.next();
                if(u+v>1){u=1-u;v=1-v;}
                V p=a.p+(b.p-a.p)*u+(c.p-a.p)*v;
                V n=unit(a.n*(1-u-v)+b.n*u+c.n*v);
                if(n.z<-.56f || p.y<2)continue;
                V dir;
                float len=3.8f, width=.32f;
                if(curls){
                    if(p.y<510 || p.y>834)continue;
                    dir={.44f*sinf(.095f*p.y+.11f*p.x),-1.f,.05f};
                    if(p.y>748)dir={p.x<14?-.86f:.65f,-.57f,.13f};
                    len=p.x<-66.f?14.f:7.f;width=p.x<-66.f?.37f:.22f;
                }else if(p.y>528 || (p.x<-59 && p.y>480)){
                    dir={p.x<-42?-.96f:-.36f,p.x<-42?.32f:1.f,0.f};len=5.f;
                }else if(p.y>408) {
                    dir={-.82f+.5f*tanhf(p.x/24),p.y>484?.23f:-.65f,.02f};
                    len=p.y<466 && p.x<-30?10.3f:4.7f;
                    if(p.z>32 && p.x>5)len=2.2f;
                    // Gradually trim the nap around both eyes and the rims.
                    float nearEye=sq((p.x+5)/16)+sq((p.y-500)/17);
                    float farEye=sq((p.x-34)/16)+sq((p.y-511)/16);
                    len*=smooth(min(nearEye,farEye)-.66f);
                }else if(p.y>260){
                    dir={.09f,-1,.4f};len=3.1f;
                }else if(p.y<55){
                    dir={p.x<0?.12f:.9f,-.8f,p.x<0?.89f:.21f};
                    len=4.55f;
                }else{
                    dir={.07f,-1,.09f};len=5.1f;
                }
                dir=unit(dir-n*dot(dir,n)+n*.42f+r.vec()*.23f);
                V dh=dir*(len*(.6f+.77f*r.next()));
                V w=unit(V{dir.y,-dir.x,0})*(width*(.72f+.47f*r.next()));
                V root=p-n*.32f, end=p+dh;
                V nn=unit(n+r.vec()*.27f);
                V col=a.c*(.63f+.57f*r.next());
                if(curls)col=col*V{1.28f,1.08f,.93f};
                if(m.h.kind==Ear)col=mix(col,V{.88f,.58f,.39f},.12f);
                uint32_t k=strands.v.size();
                strands.v.push_back({root-w,nn,col*.83f});
                strands.v.push_back({root+w,nn,col*1.12f});
                strands.v.push_back({end,nn,col*1.03f});
                strands.i.insert(strands.i.end(),{k,k+1,k+2});
                // Keep the triangle stream and shadow pass intact, including their order.
                if(!curls)strands.coatKind.push_back(cheek?FaceFibre:Fur);
            }
        }
    }
    cerr<<"Surface fibres: "<<fur.i.size()/3<<" fur, "<<hair.i.size()/3<<" hair\n";
    model.push_back(move(fur)); model.push_back(move(hair));
}
// The tailored portrait is in design units. The default retains the
// original orthographic camera for archived recipes.
static bool portrait=false;
static bool viewRays=false;
static float castSpacing(){return portrait?321.5f:320.f;}
struct View {
    int width,height;
    float inverseDistance=0;
    float scale;
    V right,up,forward,center;
    View(int w,int h,float scale,V look,V target):width(w),height(h),scale(scale),center(target){
        forward=unit(look);right=unit(cross({0,1,0},forward));up=cross(forward,right);
    }
    V project(V a) const {
        a=a-center;
        float z=dot(a,forward),q=1/(1-inverseDistance*z);
        return {dot(a,right)*scale*q+width*.5f,-dot(a,up)*scale*q+height*.5f,z*q};
    }
    V world(float x,float y,float z)const{
        float depth=1/(1+inverseDistance*z);
        return center+(right*((x-width*.5f)/scale)+up*((height*.5f-y)/scale)+forward*z)*depth;
    }
};
struct Hit{ V n,c; uint32_t kind;float r,m; };
struct Buffer {
    View view;
    vector<float> z;
    vector<Hit> hit;
    Buffer(View c,bool depth=false):view(c),z(size_t(c.width)*c.height,-1e6f),hit(depth?0:z.size()){}
};
template<bool depth>
void raster(const Geometry& meshes,Buffer& buf,int actor) {
    const View& view=buf.view;
    for(auto& m:meshes){
        if(actor>=0 && m.h.actor!=uint32_t(actor)) continue;
        if(depth && (m.h.kind==Glint || m.i.size()>600000)) continue;
        V base=actor>=0?V{}:V{m.h.actor?castSpacing():0,0,0};
        vector<V> scr;
        scr.reserve(m.v.size());
        for(auto& v:m.v)scr.push_back(view.project(v.p+base));
        for(size_t i=0;i<m.i.size();i+=3){
            auto ia=m.i[i],ib=m.i[i+1],ic=m.i[i+2];
            V a=scr[ia],b=scr[ib],c=scr[ic];
            int xmin=max(0,(int)ceilf(min({a.x,b.x,c.x})-.5f));
            int xmax=min(view.width-1,(int)floorf(max({a.x,b.x,c.x})-.5f));
            int ymin=max(0,(int)ceilf(min({a.y,b.y,c.y})-.5f));
            int ymax=min(view.height-1,(int)floorf(max({a.y,b.y,c.y})-.5f));
            if(xmin>xmax||ymin>ymax)continue;
            V e=b-a,f=c-a;
            float det=e.x*f.y-e.y*f.x;
            if(fabsf(det)<1e-8f)continue;
            float du=f.y/det, dv=-e.y/det;
            for(int y=ymin;y<=ymax;++y){
                float py=y+.5f-a.y,px=xmin+.5f-a.x;
                float u=px*du-py*f.x/det,v=px*dv+py*e.x/det;
                size_t k=size_t(y)*view.width+xmin;
                for(int x=xmin;x<=xmax;++x,++k,u+=du,v+=dv){
                    if(u<-.00001f || v<-.00001f || u+v>1.00001f)continue;
                    float z=a.z+u*e.z+v*f.z;
                    if(z<=buf.z[k])continue;
                    buf.z[k]=z;
                    if constexpr(!depth) {
                        auto& va=m.v[ia];auto& vb=m.v[ib];auto& vc=m.v[ic];
                        // Interpolate attributes with reciprocal-depth weights.
                        float k1=view.inverseDistance,denom=1+z*k1;
                        float j=u*(1+b.z*k1)/denom,t=v*(1+c.z*k1)/denom;
                        V n=unit(va.n*(1-j-t)+vb.n*j+vc.n*t);
                        if(!viewRays && dot(n,view.forward)<0)n=n*(-1);
                        uint32_t kind=m.coatKind.empty()?m.h.kind:m.coatKind[i/3];
                        buf.hit[k]={n,va.c*(1-j-t)+vb.c*j+vc.c*t,kind,m.h.rough,m.h.metal};
                    }
                }
            }
        }
    }
}
struct Lighting {
    vector<Buffer> key;
    V main=unit({.73f,.84f,.72f}),rim=unit({.44f,.67f,-.76f});
    Lighting(const Geometry& model,int actor,V center){
        // Nine views of a large window give a stable, deterministic penumbra.
        V u=unit(cross({0,1,0},main)),v=cross(main,u);
        for(int i=0;i<9;++i){
            V light=main+u*((i%3-1)*.259f)+v*((i/3-1)*.265f);
            key.emplace_back(View(1640,1640,1.42f,light,center),true);
            raster<true>(model,key.back(),actor);
        }
    }
    float visibility(V point,V normal) const {
        float s=0;
        for(auto& map:key){
            V p=map.view.project(point+normal*.42f);
            int x=int(p.x),y=int(p.y);
            if(x<0||y<0||x>=map.view.width||y>=map.view.height){s+=1;continue;}
            float dz=map.z[y*map.view.width+x]-p.z;
            s+=1-smooth((dz-.46f)*.51f);
        }
        return s/9.f;
    }
};
float occlusion(const Buffer& g,int x,int y,float z,V n){
    // Sample the projected depth at logarithmically increasing radii.
    const View& view=g.view;
    float f=pixelHash(x,y)*6.283185f,co=cosf(f),si=sinf(f),sum=0;
    float radius=1.3f;
    for(int i=0;i<22;++i){
        int dx=int(roundf(co*radius*view.scale)),dy=int(roundf(si*radius*view.scale));
        int u=x+dx,v=y+dy;
        if(u>=0&&u<view.width&&v>=0&&v<view.height){
            float dz=g.z[v*view.width+u]-z;
            if(fabsf(dz)<98){
                V ray=view.right*(dx/view.scale)-view.up*(dy/view.scale)+view.forward*dz;
                float d=sqrtf(dot(ray,ray)+.02f);
                sum+=max(0.f,dot(n,ray)/d-.047f)*(1-smooth(d/97));
            }
        }
        float a=co;
        co=-.73737f*co-.67549f*si;
        si=.67549f*a-.73737f*si;
        radius*=1.178f;
    }
    return min(.87f,sum*.122f);
}
V shade(const Buffer& g,const Lighting& l,int x,int y,int k){
    auto& h=g.hit[k];
    V n=h.n,c=h.c,v=g.view.forward;
    V p=g.view.world(x+.5f,y+.5f,g.z[k]);
    if(g.view.inverseDistance>0)v=unit(v+(g.view.center-p)*g.view.inverseDistance);
    // Orient two-sided cloth and fur against the ray through this sample.
    if(viewRays && dot(n,v)<0)n=n*(-1);
    float ao=occlusion(g,x,y,g.z[k],n);
    float key=l.visibility(p,n);
    float grain=pixelHash(x+271,y+39)-.5f;
    float ndv=sat(dot(n,v)),fresnel=sq(sq(1-ndv));
    float lit=dot(n,l.main);
    float rim=sat(dot(n,l.rim));
    bool cloth=h.kind==Linen||h.kind==Tweed;
    bool coat=h.kind==FaceCoat||h.kind==FaceFibre;
    bool skin=h.kind==Complexion;
    bool soft=coat||skin||h.kind==Skin||h.kind==Ear||h.kind==Fur;
    if(coat)ao*=.73f;
    if(skin)ao*=.82f;
    if(h.kind==Glint)return {2.6f,2.4f,2.22f};
    if(cloth){
        float a=p.x+.27f*p.z+.097f*p.y,b=p.y+.17f*p.z-.09f*p.x;
        float warp=noise(a*.113f,b*.087f);
        float pitch=h.kind==Tweed?3.6f:2.27f;
        float hilo=sinf((a/pitch)*6.93f+2.4f*warp)*sinf((b/pitch)*6.29f+warp*2.85f);
        c=c*(1+.46f*grain+.28f*hilo+.26f*(warp-.5f));
        if(h.kind==Linen)c=c*V{.98f,1.06f,1.17f};
        if(h.kind==Tweed)c=c+V{.067f,.065f,.052f}*sq(sat(hilo*1.43f));
    }else if(h.kind==Hair){
        float streak=noise((p.x+.12f*p.z+8*sinf(p.y*.058f+p.x*.018f))*1.13f,p.y*.12f);
        c=c*V{1.14f,1.02f,.98f}*(.74f+.54f*streak+.18f*grain);
    }else if(coat){
        // The GLB strips carry dye, but their random cross-strip orientation
        // does not represent the bulk normal. Approximate scattering off
        // neighbouring ivory fibres, keeping the filament's own colour.
        if(h.kind==FaceFibre)c=mix(c,{.611f,.459f,.311f},.34f);
    }else if(skin){
        c=c*(1.f+.044f*grain);
    }else if(soft||h.kind==Shoe){
        c=c*(1.f+(h.kind==Skin?.115f:.17f)*grain);
        if(h.kind==Fur)c=c*V{.932f,.872f,.844f};
    }
    float wrap=soft?.24f:.09f;
    float diffuse=sat((lit+wrap)/(1.f+wrap));
    float fill=sat(dot(n,unit({-.72f,.28f,.61f})));
    V bounce=mix({.301f,.203f,.154f},{.38f,.381f,.396f},.5f+.5f*n.y);
    V light=(bounce+V{.13f,.138f,.165f}*fill)*(1-.91f*ao);
    light=light+V{1.12f,.982f,.801f}*(diffuse*(.067f+.933f*key)*(1-.38f*ao));
    light=light+V{.93f,.79f,.566f}*(rim*rim*(1-.83f*ao));
    if(soft)light=light+V{.117f,.053f,.031f}*((1-diffuse)*(1-.37f*ao));
    if(coat){
        // Lift the soft coat in shade. The solid shell retains its directional
        // lighting, while the translucent strips also pick up diffuse bounce.
        light=light*.855f+V{.285f,.306f,.323f};
        if(h.kind==FaceFibre)light=mix(light,{.858f,.833f,.816f},.40f);
    }
    if(skin)light=light+V{.94f,1.f,1.065f}*(.103f+.58f*sat(n.x));
    if(h.kind==Cornea)light=light+V{.23f,.25f,.27f};
    V rgb=light*c;
    if(h.m>.4f){
        V r=n*(2*ndv)-v;
        float sky=smooth(.45f+r.y*.84f);
        float strip=expf(-sq((r.y-.32f)/(.135f+.17f*h.r)));
        float narrow=expf(-sq((r.x+.63f)/(.084f+.132f*h.r)));
        float main=powf(sat(dot(n,unit(l.main+v))),34.f);
        V mirror=V{.15f,.12f,.09f}+V{.64f,.68f,.84f}*sky+V{1,.96f,.86f}*(strip*1.8f+narrow*.68f+2.8f*main*key);
        rgb=mix(rgb,(mirror*c+V{.47f,.4f,.35f}*fresnel)*(1-.73f*ao),h.m);
    }else{
        float shine=powf(sat(dot(n,unit(l.main+v))),7+85*sq(1-h.r));
        float spec=(.012f+.113f*sq(1-h.r))*shine*key;
        float edge=(soft||cloth||h.kind==Hair?.135f:.042f)*fresnel*(.32f+rim);
        rgb=rgb+V{1,.905f,.76f}*((spec+edge)*(1-ao));
        if(h.kind==Hair)rgb=rgb+V{.095f,.04f,.012f}*(shine*key+rim*rim*rim);
    }
    if(h.kind==Cornea){
        // Alice's linked studio window from stage.py in the renderer's units.
        // This is a shared world-space reflection on the visible eye surface.
        V window=V{2.690f,1.849f,.437f}*(1.f/.00175f)+V{castSpacing()*.5f,0,0};
        V L=unit(window-p),R=n*(2.f*ndv)-v;
        V U=unit(cross({0,1,0},L)),W=cross(L,U);
        if(dot(R,L)>0.f){
            float pane=bell(dot(R,U)/.104f,dot(R,W)/.077f);
            rgb=rgb+V{1.f,.989f,.944f}*(1.13f*pane);
        }
    }
    return rgb*.89f;
}
float groundShadow(float x,float y,int actor){
    float shade=0;
    auto ellipse=[&](float a,float b,float w,float h,float amp){
        shade+=amp*bell((x-a)/w,(y-b)/h);
    };
    if(actor!=1){
        ellipse(-60,0,171,18,.21f);
        ellipse(-79,1,67,6,.25f); ellipse(-46,3.8f,25,2.65f,.93f);
        ellipse(25,-1,83,5,.31f);ellipse(49,0,51,2.4f,.65f);
    }
    if(actor!=0){
        float shift=actor<0?castSpacing():0;
        ellipse(shift-52,0,167,18,.214f);
        ellipse(shift-43,3,57,6.6f,.37f);ellipse(shift-37,4,34,2.85f,.73f);
        ellipse(shift+36,-2,83,5,.33f);ellipse(shift+45,-2,59,2.8f,.63f);
    }
    return expf(-1.78f*shade);
}
V sand(const View& cam,int actor,int x,int y){
    float u=float(x)/cam.width,v=float(y)/cam.height;
    float a=cam.center.x+(x-cam.width*.5f)/cam.scale;
    float b=(y-cam.height*.5f)/cam.scale-cam.center.y*cam.up.y;
    float vignette=sq((u-.61f)*1.3f)+sq(v-.46f);
    float cloud=noise(u*4.3f,v*3.1f)-.5f;
    float value=.96f-.21f*vignette+.098f*cloud+.16f*u+.13f*smooth((b+104)/82.f);
    value*=groundShadow(a,b,actor);
    return V{.686f,.52f,.414f}*value;
}
uint8_t channel(float linear,float noise){
    float r=linear<.59f?linear:.59f+.41f*(1-expf(-2.44f*(linear-.59f)));
    float v=r<.0031308f?12.92f*r:1.055f*powf(r,1.f/2.4f)-.055f;
    return uint8_t(255.f*sat(v+noise)+.5f);
}
void be32(ofstream& f,uint32_t v){
    for(int i:{24,16,8,0})f.put(uint8_t(v>>i));
}
void chunk(ofstream& f,const char* tag,const vector<uint8_t>& data){
    be32(f,uint32_t(data.size()));f.write(tag,4);
    uint32_t sum=crc32(0,(const Bytef*)tag,4);
    if(!data.empty()){f.write((const char*)data.data(),data.size());sum=crc32(sum,data.data(),data.size());}
    be32(f,sum);
}
void writePNG(string filename,int width,int height,const vector<uint8_t>& pixels){
    ofstream f(filename,ios::binary);
    if(!f)throw runtime_error("Cannot create "+filename);
    f.write("\211PNG\r\n\032\n",8);
    vector<uint8_t> header(13);
    for(int b=0;b<4;b++){header[b]=width>>(24-b*8);header[b+4]=height>>(24-b*8);}
    header[8]=8;header[9]=2;
    chunk(f,"IHDR",header);chunk(f,"sRGB",{0});
    uLongf len=compressBound(pixels.size());
    vector<uint8_t> compressed(len);
    if(compress2(compressed.data(),&len,pixels.data(),pixels.size(),5)!=Z_OK)throw runtime_error("PNG deflation failed");
    compressed.resize(len);
    chunk(f,"IDAT",compressed);chunk(f,"IEND",{});
    if(!f)throw runtime_error("Write error");
    cerr<<"Wrote "<<filename<<" ("<<width<<" by "<<height<<")\n";
}
void render(const Geometry& model,int actor,const string& name,float size,int aa){
    int width=int(round(853*size)),height=int(round(973*size));
    float center=actor<0?126.5f:(actor==0?-6.f:-8.f);
    float zoom=actor==1?1.235f:1.f;
    V origin{center,372.5f/zoom,0};
    View camera(width*aa,height*aa,size*aa*zoom,{0,.05854f,1},origin);
    if(portrait&&actor<0){
        camera=View(width*aa,height*aa,height*aa/977.8894f,{0,tanf(2.55f*.01745329252f),1},
                    {castSpacing()*.5f-33.4f,370.75f,0});
        camera.inverseDistance=1.f/3500;
        origin=camera.center;
        // A projection must round-trip in front of and behind the aim point.
        for(V p:{V{0,14,-79},V{170,338,0},V{310,780,109}}){
            V b=camera.project(p),e=camera.world(b.x,b.y,b.z)-p;
            if(dot(e,e)>.000001f)throw runtime_error("Studio projection mismatch");
        }
    }
    Buffer view(camera);
    raster<false>(model,view,actor);
    Lighting lights(model,actor,origin);
    vector<uint8_t> bytes((width*3+1)*height);
    for(int y=0;y<height;y++)for(int x=0;x<width;x++){
        V light{};
        int bg=0;
        for(int v=0;v<aa;v++)for(int u=0;u<aa;u++){
            int a=x*aa+u,b=y*aa+v,k=b*camera.width+a;
            if(view.z[k]>-9999)light=light+shade(view,lights,a,b,k); else ++bg;
        }
        if(bg)light=light+sand(camera,actor,x*aa,y*aa)*float(bg);
        light=light*(1.f/(aa*aa));
        float grain=(pixelHash(x,y)+pixelHash(y+441,x+17)-1.f)*(bg?.019f:.013f);
        int off=(width*3+1)*y+x*3+1;
        bytes[off]=channel(light.x,grain);bytes[off+1]=channel(light.y,grain);bytes[off+2]=channel(light.z,grain);
    }
    writePNG(name,width,height,bytes);
}
int main(int argc,char** argv){
    if(argc==7&&string(argv[5])=="--studio07"&&string(argv[6])=="--view-rays")portrait=viewRays=true;
    else if(argc==6&&string(argv[5])=="--studio07")portrait=true;
    else if(argc!=5)return 2;
    Geometry meshes=load(argv[1]);
    string out=argv[2],selector=argv[3];
    float scale=stof(argv[4]);
    if(scale<.2f||scale>2.f)throw runtime_error("Use scale 0.2 to 2.0");
    groom(meshes);
    for(int actor=-1;actor<2;++actor){
        string role=actor<0?"cast":actor==0?"alice":"rabbit";
        if(selector==role||selector=="all")render(meshes,actor,out+"/"+role+".png",scale,2);
    }
}
