// Continuous separation test for triangulated articulated arms.
// Build with c++ -O3 -std=c++17 sweep.cpp -o sweep. Inputs from sweep_input.py.
// Tests virtual millimetres. No dependency on scene units or an active viewport.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <stdexcept>
#include <limits>
#include <vector>
#include <cstdlib>
#include <string>

constexpr double pi=3.14159265358979323846;
struct V {
    double x,y,z;
    V operator+(V v)const{return {x+v.x,y+v.y,z+v.z};}
    V operator-(V v)const{return {x-v.x,y-v.y,z-v.z};}
    V operator*(double k)const{return {x*k,y*k,z*k};}
    double dot(V v)const{return x*v.x+y*v.y+z*v.z;}
    V cross(V v)const{return {y*v.z-z*v.y,z*v.x-x*v.z,x*v.y-y*v.x};}
    double norm()const{return std::sqrt(dot(*this));}
    V unit()const{return *this*(1./norm());}
    double at(int i)const{return i==0?x:i==1?y:z;}
};
using Tri=std::array<V,3>;
struct Turn {
    V at,axis;
    V rot(V p,double angle)const{
        if(!angle)return p;
        V a=p-at;
        double c=std::cos(angle),s=std::sin(angle);
        return at+a*c+axis.cross(a)*s+axis*((1.-c)*axis.dot(a));
    }
    double radius(V p)const{return axis.cross(p-at).norm();}
};
struct Motion {
    Turn bend,roll;
    V map(V p,double a,double b)const{return bend.rot(roll.rot(p,b),a);}
};
struct Interval { double a,b,c,d; };
struct Box{
    V lo{1.e9,1.e9,1.e9},hi{-1.e9,-1.e9,-1.e9};
    void add(V p){
        lo={std::min(lo.x,p.x),std::min(lo.y,p.y),std::min(lo.z,p.z)};
        hi={std::max(hi.x,p.x),std::max(hi.y,p.y),std::max(hi.z,p.z)};
    }
    V corner(int i)const{return {(i&1)?lo.x:hi.x,(i&2)?lo.y:hi.y,(i&4)?lo.z:hi.z};}
    bool apart(const Box &q,double h)const{
        return hi.x+h<q.lo.x || q.hi.x+h<lo.x || hi.y+h<q.lo.y ||
               q.hi.y+h<lo.y || hi.z+h<q.lo.z || q.hi.z+h<lo.z;
    }
};
struct Node{
    Box box;
    int first,last,left=-1,right=-1;
    double size=0.,r0=0.,r1=0.,ax0=1.e9,ax1=-1.e9;
    bool leaf()const{return last-first==1;}
};
struct Face {Tri p; int index;};
struct Tree{
    std::vector<Face> faces;
    std::vector<Node> nodes;
    int make(int i,int j,const Motion&m,bool both){
        int id=(int)nodes.size();
        nodes.emplace_back();
        Node n;
        n.first=i;n.last=j;
        for(int k=i;k<j;k++)for(V p:faces[k].p){
            n.box.add(p);
            n.r1=std::max(n.r1,m.roll.radius(p));
            const double b=m.bend.radius(p)+(both?2.*m.roll.radius(p):0.);
            n.r0=std::max(n.r0,b);
            const double t=m.bend.axis.dot(p-m.bend.at);
            n.ax0=std::min(n.ax0,t);n.ax1=std::max(n.ax1,t);
        }
        V extent=n.box.hi-n.box.lo;
        n.size=extent.norm();
        if(j-i>1){
            int d=(extent.x>extent.y)?0:1;
            if(extent.z>extent.at(d))d=2;
            auto key=[&](const Face&u){return (u.p[0]+u.p[1]+u.p[2]).at(d);};
            int mid=(i+j)/2;
            std::nth_element(faces.begin()+i,faces.begin()+mid,faces.begin()+j,
                [&](const Face&u,const Face&v){return key(u)<key(v);});
            n.left=make(i,mid,m,both);
            n.right=make(mid,j,m,both);
        }
        nodes[id]=n;return id;
    }
    void form(const Motion&m,bool both){
        nodes.reserve(2*faces.size());
        make(0,int(faces.size()),m,both);
    }
};
struct Proof{
    Tree fixed,move;
    Motion m;
    double target=.05;
    unsigned long long visits=0,planes=0,splits=0;
    int depth=0;
    bool prove(int i,int j,Interval t,int level){
        ++visits;depth=std::max(depth,level);
        const auto&x=fixed.nodes[i];const auto&y=move.nodes[j];
        const double h=target+1.e-7;
        if(t.c==0. && t.d==0. && (x.ax1+h<y.ax0 || y.ax1+h<x.ax0))return true;
        const double da=t.b-t.a,db=t.d-t.c;
        // Bound deviations from the bilinear interpolation of four corner
        // samples by the sum of the two one-dimensional remainders. A
        // point's acceleration is bounded by the distance to its axis.
        const double ea=y.r0*da*da/8.,eb=y.r1*db*db/8.,error=ea+eb;
        double pad=h+error;
        const Tri &f=fixed.faces[x.first].p,&g=move.faces[y.first].p;
        Box swept;
        std::array<V,12> tips;
        int n=0;
        for(int ia=0;ia<1+(da>0.);++ia)for(int ib=0;ib<1+(db>0.);++ib){
            double a=ia?t.b:t.a,b=ib?t.d:t.c;
            if(y.leaf())for(V p:g){
                V v=m.map(p,a,b);
                tips[n++]=v;swept.add(v);
            }else{
                V q=m.map(y.box.lo,a,b);
                V diff=y.box.hi-y.box.lo,lo=q,hi=q;
                for(V p:{V{diff.x,0,0},V{0,diff.y,0},V{0,0,diff.z}}){
                    V v=m.map(y.box.lo+p,a,b)-q;
                    lo=lo+V{std::min(v.x,0.),std::min(v.y,0.),std::min(v.z,0.)};
                    hi=hi+V{std::max(v.x,0.),std::max(v.y,0.),std::max(v.z,0.)};
                }
                swept.add(lo);swept.add(hi);
            }
        }
        if(x.box.apart(swept,pad))return true;
        if(x.leaf() && y.leaf()){
            ++planes;
            // Each candidate normal is checked against every vertex at
            // every corner. The remainder also bounds its unit projection.
            auto test=[&](V u){
                double k=u.norm();
                if(k<1.e-11)return false;
                double va=u.dot(f[0]),vb=u.dot(f[1]),vc=u.dot(f[2]);
                double low=std::min({va,vb,vc})-pad*k,high=std::max({va,vb,vc})+pad*k;
                bool left=true,right=true;
                for(int l=0;l<n;++l){
                    double s=tips[l].dot(u);
                    left=left&&(s<low);right=right&&(s>high);
                    if(!(left||right))return false;
                }
                return true;
            };
            Tri mid;
            for(int k=0;k<3;++k)mid[k]=m.map(g[k],(t.a+t.b)*.5,(t.c+t.d)*.5);
            V nf=(f[1]-f[0]).cross(f[2]-f[0]);
            V ng=(mid[1]-mid[0]).cross(mid[2]-mid[0]);
            if(test(nf)||test(ng))return true;
            for(int k=0;k<3;++k){
                V a=f[(k+1)%3]-f[k];
                for(int l=0;l<3;++l){
                    V b=mid[(l+1)%3]-mid[l],v=f[k]-mid[l];
                    if(test(a.cross(b))||test(v)||test(a.cross(v).cross(a))||test(b.cross(v).cross(b)))return true;
                }
            }
            if(level>96 || (da+db)<1.e-7){
                std::fprintf(stderr,"unresolved triangles %d %d, bend %.9f, turn %.9f, error %.12g\n",
                    fixed.faces[x.first].index,move.faces[y.first].index,(t.a+t.b)*90/pi,(t.c+t.d)*90/pi,error);
                return false;
            }
        }else if(da+db<1.e-10 || std::max(y.r0*da,y.r1*db)<1.9*std::max(x.leaf()?0.:x.size,y.leaf()?0.:y.size)){
            if(y.leaf()||(!x.leaf()&&x.size>y.size))
                return prove(x.left,j,t,level+1)&&prove(x.right,j,t,level+1);
            return prove(i,y.left,t,level+1)&&prove(i,y.right,t,level+1);
        }
        ++splits;
        Interval u=t;
        if(y.r0*da>y.r1*db)t.b=u.a=(t.a+t.b)*.5;
        else t.d=u.c=(t.c+t.d)*.5;
        return prove(i,j,t,level+1)&&prove(i,j,u,level+1);
    }
};

int main(int argc,char**argv){
    static_assert(sizeof(Tri)==9*sizeof(double));
    if(argc!=3){std::fprintf(stderr,"input and minimum clearance in mm required\n");return 2;}
    auto input=std::fopen(argv[1],"rb");
    if(!input)return 2;
    auto read=[&](auto &v){
        if(std::fread(&v,sizeof(v),1,input)!=1)throw std::runtime_error("short file");
    };
    Proof q;
    q.target=std::stod(argv[2]);
    Interval t;
    read(q.m);read(t);
    if(!(q.target>0. && q.target<10. && t.a<t.b && t.c<=t.d &&
         std::abs(q.m.bend.axis.norm()-1)<1.e-10 && std::abs(q.m.roll.axis.norm()-1)<1.e-10))
        return 2;
    for(Tree*v:{&q.fixed,&q.move}){
        unsigned int count;
        read(count);
        if(!count||count>1000000)return 2;
        v->faces.resize(count);
        int i=0;
        for(auto&f:v->faces){
            f.index=i++;
            read(f.p);
            for(V p:f.p)if(!(p.norm()<5000))return 2;
        }
        v->form(q.m,t.d>t.c);
    }
    if(std::fgetc(input)!=EOF)return 2;
    std::fclose(input);
    bool ok=q.prove(0,0,t,0);
    std::printf("{\"clear\":%s,\"clearanceMM\":%.9g,\"boundTests\":%llu,\"triangleTests\":%llu,\"subdivisions\":%llu,\"depth\":%d}\n",
        ok?"true":"false",q.target,q.visits,q.planes,q.splits,q.depth);
    return ok?0:1;
}
