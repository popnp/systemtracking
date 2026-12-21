// A-01 전체 지도 배치 — 기하 + 비용 + 담금질. 파이썬에서 ctypes로 부른다.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define MAXI 160
#define MAXC 24
#define MAXM 10
#define MAXX 48
#define DEG (M_PI/180.0)
enum {HUB=0, CNODE=1, FREEP=2, TAIL=3};

static int NI, NC, NX;
static int it_type[MAXI], it_p0[MAXI], it_tgt[MAXI], it_shape[MAXI], it_ring[MAXI];
static double it_fx[MAXI], it_fy[MAXI], it_hw[MAXI], it_hh[MAXI], it_rad[MAXI];
static int c_a1[MAXC], c_a2[MAXC], c_ja[MAXC], c_m[MAXC], c_dir[MAXC], c_side[MAXC], c_pr[MAXC], c_pd[MAXC], c_pw[MAXC];
static int c_node[MAXC][MAXM], c_style[MAXC][MAXM];
static int x_from[MAXX], x_to[MAXX], x_pb[MAXX], x_style[MAXX];
static double RR, RMAX, AXX=1.0, AYY=1.0, MG2=0.0, WS=0.0, R2=0.0, INW=0.8;
static double px[MAXI], py[MAXI], ccx[MAXC], ccy[MAXC], cr[MAXC], cang[MAXC][MAXM];
static double xg[MAXX][5];   // r>0: cx,cy,r,a0,sweep(부호)  /  r==0: 직선 (x0,y0,0,x1,y1)

void set_items(int n, const int *type, const double *fx, const double *fy, const int *p0, const int *tgt,
               const int *shape, const double *hw, const double *hh, const double *rad, const int *ring){
  NI=n; for(int i=0;i<n;i++){it_type[i]=type[i];it_fx[i]=fx[i];it_fy[i]=fy[i];it_p0[i]=p0[i];it_tgt[i]=tgt[i];
    it_shape[i]=shape[i];it_hw[i]=hw[i];it_hh[i]=hh[i];it_rad[i]=rad[i];it_ring[i]=ring[i];}
}
void set_circles(int n, const int *a1, const int *a2, const int *ja, const int *m, const int *dir, const int *side,
                 const int *pr, const int *pd, const int *pw, const int *node, const int *style){
  NC=n; for(int c=0;c<n;c++){c_a1[c]=a1[c];c_a2[c]=a2[c];c_ja[c]=ja[c];c_m[c]=m[c];c_dir[c]=dir[c];c_side[c]=side[c];
    c_pr[c]=pr[c];c_pd[c]=pd[c];c_pw[c]=pw[c];
    for(int k=0;k<MAXM;k++){c_node[c][k]=node[c*MAXM+k];c_style[c][k]=style[c*MAXM+k];}}
}
void set_extras(int n, const int *from, const int *to, const int *pb, const int *style){
  NX=n; for(int i=0;i<n;i++){x_from[i]=from[i];x_to[i]=to[i];x_pb[i]=pb[i];x_style[i]=style[i];}
}
void set_globals(double rr, double rmax){RR=rr;RMAX=rmax;}
void set_ring2(double r2){R2=r2;}
void set_inside(double w){INW=w;}
void set_shape(double ax,double ay,double mg2,double ws){AXX=ax;AYY=ay;MG2=mg2;WS=ws;}
static inline double ellq(double dx,double dy){double a=dx/(RMAX*AXX),b=dy/(RMAX*AYY);return a*a+b*b;}

static inline double angof(double dx,double dy){return atan2(dx,-dy)/DEG;}
static inline double mod360(double a){a=fmod(a,360.0); if(a<0)a+=360.0; return a;}

static void compute(const double *x){
  for(int i=0;i<NI;i++){
    if(it_type[i]==HUB){px[i]=it_fx[i];py[i]=it_fy[i];}
    else if(it_type[i]==FREEP){px[i]=x[it_p0[i]];py[i]=x[it_p0[i]+1];}
  }
  for(int c=0;c<NC;c++){
    { /* 고정점(접점 · 둘째 원)이 셋 이상인 원: 앞의 세 점을 지나는 원. 고정점 사이의 항은 무게대로 나눈다. 방향은 파이썬이 정한 c_dir. */
      int fk[MAXM], nf=0, m=c_m[c]; for(int k=0;k<m;k++) if(it_type[c_node[c][k]]==HUB) fk[nf++]=k;
      if(nf>=3){
        int i1=c_node[c][fk[0]], i2=c_node[c][fk[1]], i3=c_node[c][fk[2]];
        double ax=px[i1],ay=py[i1],bx=px[i2],by=py[i2],qx=px[i3],qy=py[i3];
        double d=2*(ax*(by-qy)+bx*(qy-ay)+qx*(ay-by));
        double cx=((ax*ax+ay*ay)*(by-qy)+(bx*bx+by*by)*(qy-ay)+(qx*qx+qy*qy)*(ay-by))/d;
        double cy=((ax*ax+ay*ay)*(qx-bx)+(bx*bx+by*by)*(ax-qx)+(qx*qx+qy*qy)*(bx-ax))/d;
        double r=hypot(ax-cx,ay-cy); ccx[c]=cx;ccy[c]=cy;cr[c]=r;
        int dir=c_dir[c]; const double *w=x+c_pw[c];
        for(int f=0;f<nf;f++){int it=c_node[c][fk[f]]; cang[c][fk[f]]=angof(px[it]-cx,py[it]-cy);}
        for(int f=0;f<nf;f++){
          int k1=fk[f], k2=(f+1<nf)?fk[f+1]:fk[0]+m; double a1=cang[c][k1], sw=mod360((cang[c][k2%m]-a1)*dir);
          double tot=0,acc=0; for(int k=k1;k<k2;k++)tot+=w[k%m];
          for(int k=k1+1;k<k2;k++){acc+=w[(k-1)%m]; cang[c][k%m]=a1+dir*sw*acc/tot;}
        }
        for(int k=0;k<m;k++){int it=c_node[c][k]; if(it_type[it]==HUB)continue; double a=cang[c][k]*DEG; px[it]=cx+r*sin(a); py[it]=cy-r*cos(a);}
        continue;
      }
    }
    double ax=px[c_a1[c]], ay=py[c_a1[c]], cx,cy,r;
    if(c_a2[c]>=0){
      double bx=px[c_a2[c]], by=py[c_a2[c]], dx=bx-ax, dy=by-ay, L=hypot(dx,dy)+1e-9, h=x[c_pr[c]];
      double nx=dy/L, ny=-dx/L;
      cx=(ax+bx)/2+c_side[c]*h*nx; cy=(ay+by)/2+c_side[c]*h*ny; r=sqrt(h*h+L*L/4);
    } else {
      r=x[c_pr[c]]; double d=(angof(ax,ay)+x[c_pd[c]])*DEG;
      cx=ax+r*sin(d); cy=ay-r*cos(d);
    }
    ccx[c]=cx;ccy[c]=cy;cr[c]=r;
    double a0=angof(ax-cx,ay-cy); int m=c_m[c], ja=c_ja[c], dir=c_dir[c]; const double *w=x+c_pw[c];
    cang[c][0]=a0;
    if(c_a2[c]>=0){
      double aj=angof(px[c_a2[c]]-cx,py[c_a2[c]]-cy), sw1=mod360((aj-a0)*dir);
      double tot=0,acc=0; for(int k=0;k<ja;k++)tot+=w[k];
      for(int k=1;k<ja;k++){acc+=w[k-1];cang[c][k]=a0+dir*sw1*acc/tot;}
      cang[c][ja]=a0+dir*sw1;
      int n2=m-ja; tot=0;acc=0; for(int k=0;k<n2;k++)tot+=w[ja+k];
      for(int k=1;k<n2;k++){acc+=w[ja+k-1];cang[c][ja+k]=cang[c][ja]+dir*(360.0-sw1)*acc/tot;}
    } else {
      double tot=0,acc=0; for(int k=0;k<m;k++)tot+=w[k];
      for(int k=1;k<m;k++){acc+=w[k-1];cang[c][k]=a0+dir*360.0*acc/tot;}
    }
    for(int k=0;k<m;k++){int it=c_node[c][k]; if(it==c_a1[c]||it==c_a2[c]||it_type[it]==HUB)continue;
      double a=cang[c][k]*DEG; px[it]=cx+r*sin(a); py[it]=cy-r*cos(a);}
  }
  for(int i=0;i<NI;i++) if(it_type[i]==TAIL){
    int t=it_tgt[i]; double a=(angof(px[t],py[t])+x[it_p0[i]])*DEG, L=x[it_p0[i]+1];
    px[i]=px[t]+L*sin(a); py[i]=py[t]-L*cos(a);
  }
  for(int e=0;e<NX;e++){
    double ax=px[x_from[e]],ay=py[x_from[e]],bx=px[x_to[e]],by=py[x_to[e]],dx=bx-ax,dy=by-ay,L=hypot(dx,dy)+1e-9;
    double b=x_pb[e]>=0?x[x_pb[e]]:0.0;
    if(fabs(b)<0.03){xg[e][0]=ax;xg[e][1]=ay;xg[e][2]=0;xg[e][3]=bx;xg[e][4]=by;continue;}
    double s=b*L, as=fabs(s), sg=s>0?1:-1, R=(L*L/4+as*as)/(2*as), nx=dy/L, ny=-dx/L, mx=(ax+bx)/2, my=(ay+by)/2;
    double cx=mx+nx*sg*(as-R), cy=my+ny*sg*(as-R), apx=mx+nx*s, apy=my+ny*s;
    double a0=angof(ax-cx,ay-cy), a1=angof(bx-cx,by-cy), aa=angof(apx-cx,apy-cy);
    double swp=mod360(a1-a0), app=mod360(aa-a0);
    xg[e][0]=cx;xg[e][1]=cy;xg[e][2]=R;xg[e][3]=a0;xg[e][4]=(app<swp)?swp:-(360.0-swp);
  }
}

static inline int inlab(int L,double x,double y,double mg){
  double dx=fabs(x-px[L]),dy=fabs(y-py[L]);
  if(it_shape[L]==0) return dx<it_hw[L]+mg && dy<it_hh[L]+mg;
  return dx*dx+dy*dy<(it_rad[L]+mg)*(it_rad[L]+mg);
}
static double ext(int it,double adeg){
  if(it_shape[it]==1) return it_rad[it]+4;
  double a=adeg*DEG; return it_hw[it]*fabs(cos(a))+it_hh[it]*fabs(sin(a))+6;
}
static double PART[8];
static double cost(const double *x){
  compute(x); double c=0; for(int k=0;k<8;k++)PART[k]=0;
  const double MG=16;
  double gx=0,gy=0; int gn=0; for(int i=0;i<NI;i++) if(it_shape[i]>=0){gx+=px[i];gy+=py[i];gn++;} gx/=gn; gy/=gn;
  // 1 글자끼리
  for(int i=0;i<NI;i++){ if(it_shape[i]<0)continue;
    for(int j=i+1;j<NI;j++){ if(it_shape[j]<0)continue;
      double dx=fabs(px[i]-px[j]),dy=fabs(py[i]-py[j]),p=0;
      if(it_shape[i]==0&&it_shape[j]==0){double ox=it_hw[i]+it_hw[j]+MG-dx,oy=it_hh[i]+it_hh[j]+MG-dy; if(ox>0&&oy>0)p=40+ox*oy*0.03;}
      else if(it_shape[i]==1&&it_shape[j]==1){double g=it_rad[i]+it_rad[j]+MG-hypot(dx,dy); if(g>0)p=40+g*3;}
      else {int r=it_shape[i]==0?i:j,o=it_shape[i]==0?j:i; double qx=fmax(dx-it_hw[r],0),qy=fmax(dy-it_hh[r],0),g=it_rad[o]+MG-hypot(qx,qy); if(g>0)p=40+g*3;}
      if(WS>0&&p==0){
        if(it_shape[i]==0&&it_shape[j]==0){double ox=it_hw[i]+it_hw[j]+MG+MG2-dx,oy=it_hh[i]+it_hh[j]+MG+MG2-dy; if(ox>0&&oy>0)p=WS*fmin(ox,oy);}
        else {double g=(it_shape[i]==1?it_rad[i]:hypot(it_hw[i],it_hh[i])*0.8)+(it_shape[j]==1?it_rad[j]:hypot(it_hw[j],it_hh[j])*0.8)+MG+MG2-hypot(dx,dy); if(g>0)p=WS*g;}
      }
      c+=p;PART[0]+=p;
    }
    {double ex=it_shape[i]==0?it_hw[i]:it_rad[i], ey=it_shape[i]==0?it_hh[i]:it_rad[i];
     double q=sqrt(ellq(fabs(px[i]-gx)+ex,fabs(py[i]-gy)+ey)); if(q>1){double p=(q-1)*RMAX*3;c+=p;PART[3]+=p;}}
    if(i>0&&!it_ring[i]){double e=it_shape[i]==0?hypot(it_hw[i],it_hh[i])*0.85:it_rad[i], dd=hypot(px[i],py[i])-e; if(dd<RR+28){double p=150+(RR+28-dd)*1.5;c+=p;PART[0]+=p;}}
  }
  // 2 선이 남의 글자를 지나가는가 + 3 마디 간격
  int hits[MAXI];
  for(int cc=0;cc<NC;cc++){ int m=c_m[cc];
    for(int k=0;k<m;k++){ int st=c_style[cc][k]; if(!st)continue;
      int k2=(k+1)%m, i1=c_node[cc][k], i2=c_node[cc][k2];
      double a1=cang[cc][k], a2=cang[cc][k2], sw=mod360((a2-a1)*c_dir[cc]); if(sw<1e-6)sw=360.0;
      double len=cr[cc]*sw*DEG, vis=len-ext(i1,a1)-ext(i2,a2), need=(st==3)?95:115;
      if(vis<need){double p=60+(need-vis)*1.5;c+=p;PART[2]+=p;}
      double use=(st==3)?fmin(len,ext(i1,a1)+75):len; int n=(int)(use/12)+2;
      memset(hits,0,sizeof(int)*NI);
      for(int s=0;s<=n;s++){ double a=(a1+c_dir[cc]*(use/cr[cc]/DEG)*s/n)*DEG, sx=ccx[cc]+cr[cc]*sin(a), sy=ccy[cc]-cr[cc]*cos(a);
        if(ellq(sx-gx,sy-gy)>1){c+=2;PART[3]+=2;}
        if(sx*sx+sy*sy<(RR-45)*(RR-45)){c+=INW;PART[6]+=INW;}
        for(int L=0;L<NI;L++){ if(it_shape[L]<0||L==i1||L==i2)continue; if(inlab(L,sx,sy,9))hits[L]++; } }
      for(int L=0;L<NI;L++) if(hits[L]){double p=30+4*hits[L];c+=p;PART[1]+=p;}
    }
  }
  for(int e=0;e<NX;e++){ int i1=x_from[e],i2=x_to[e]; memset(hits,0,sizeof(int)*NI);
    double len; int straight=xg[e][2]==0;
    if(straight)len=hypot(xg[e][3]-xg[e][0],xg[e][4]-xg[e][1]); else len=xg[e][2]*fabs(xg[e][4])*DEG;
    double e1=it_shape[i1]==1?it_rad[i1]:fmax(it_hw[i1],it_hh[i1])*0.8, e2=it_shape[i2]==1?it_rad[i2]:fmax(it_hw[i2],it_hh[i2])*0.8;
    double vis=len-e1-e2; if(vis<100){double p=60+(100-vis)*1.5;c+=p;PART[2]+=p;}
    double use=(x_style[e]==3)?fmin(len,e1+75):len; int n=(int)(use/12)+2;
    for(int s=0;s<=n;s++){ double t=(use/len)*s/n, sx,sy;
      if(straight){sx=xg[e][0]+(xg[e][3]-xg[e][0])*t; sy=xg[e][1]+(xg[e][4]-xg[e][1])*t;}
      else {double a=(xg[e][3]+xg[e][4]*t)*DEG; sx=xg[e][0]+xg[e][2]*sin(a); sy=xg[e][1]-xg[e][2]*cos(a);}
      if(ellq(sx-gx,sy-gy)>1){c+=2;PART[3]+=2;}
      if(sx*sx+sy*sy<(RR-45)*(RR-45)){c+=INW;PART[6]+=INW;}
      for(int L=0;L<NI;L++){ if(it_shape[L]<0||L==i1||L==i2)continue; if(inlab(L,sx,sy,9))hits[L]++; } }
    for(int L=0;L<NI;L++) if(hits[L]){double p=30+4*hits[L];c+=p;PART[1]+=p;}
    {double p=len*0.035; c+=p; PART[5]+=p;}
  }
  // 아파트를 두른 고리
  for(int s=0;s<180;s++){ double a=s*2.0*DEG, sx=RR*sin(a), sy=-RR*cos(a);
    for(int L=0;L<NI;L++){ if(it_shape[L]<0||it_ring[L])continue; if(inlab(L,sx,sy,9)){c+=12;PART[1]+=12;} } }
  if(R2>0) for(int s=0;s<240;s++){ double a=s*1.5*DEG, sx=R2*sin(a), sy=-R2*cos(a);
    for(int L=0;L<NI;L++){ if(it_shape[L]<0||it_ring[L])continue; if(inlab(L,sx,sy,6)){c+=6;PART[1]+=6;} } }
  for(int i=0;i<NC;i++) if(cr[i]>400+MG2*1.5){double p=(cr[i]-400-MG2*1.5)*0.12;c+=p;PART[5]+=p;}
  // 4 원끼리 비스듬히 스치는가 (고리 포함)
  for(int i=-1;i<NC;i++) for(int j=i+1;j<NC;j++){
    double x1=i<0?0:ccx[i],y1=i<0?0:ccy[i],r1=i<0?RR:cr[i],d=hypot(x1-ccx[j],y1-ccy[j]),r2=cr[j],p=0;
    if(d<r1+r2&&d>fabs(r1-r2)){double cv=fabs((r1*r1+r2*r2-d*d)/(2*r1*r2)); if(cv>0.86)p=(cv-0.86)*500;}
    else {double g=fmin(fabs(d-(r1+r2)),fabs(d-fabs(r1-r2))); if(g<28)p=(28-g)*2.5;}
    c+=p;PART[4]+=p;
    if(i>=0&&d<r1+r2&&d>fabs(r1-r2)&&d>1e-6){
      double a=(r1*r1-r2*r2+d*d)/(2*d),hh=sqrt(fmax(r1*r1-a*a,0)),ux=(ccx[j]-x1)/d,uy=(ccy[j]-y1)/d;
      for(int sg=-1;sg<=1;sg+=2){ double qx=x1+a*ux-sg*hh*uy, qy=y1+a*uy+sg*hh*ux; int skip=0;
        for(int L=0;L<NI;L++) if(it_shape[L]==1&&inlab(L,qx,qy,12)){skip=1;break;}
        if(skip)continue; int on[2]={0,0};
        for(int w=0;w<2;w++){ int cc=w?j:i; double th=angof(qx-ccx[cc],qy-ccy[cc]); int m=c_m[cc];
          for(int k=0;k<m;k++){ int st=c_style[cc][k]; if(!st)continue; double sw=mod360((cang[cc][(k+1)%m]-cang[cc][k])*c_dir[cc]); if(sw<1e-6)sw=360.0;
            double t=mod360((th-cang[cc][k])*c_dir[cc]); if(st==3)sw=fmin(sw,(ext(c_node[cc][k],cang[cc][k])+75)/cr[cc]/DEG);
            if(t<sw){on[w]=1;break;} } }
        if(on[0]&&on[1]){c+=7;PART[7]+=7;} }
    }
  }
  return c;
}
double cost_parts(const double *x,double *parts){double c=cost(x);for(int k=0;k<8;k++)parts[k]=PART[k];return c;}

static unsigned long long rs;
static inline double urand(void){rs^=rs<<13;rs^=rs>>7;rs^=rs<<17;return (rs>>11)*(1.0/9007199254740992.0);}
static inline double grand(void){double u=urand()+1e-12,v=urand();return sqrt(-2*log(u))*cos(2*M_PI*v);}
double anneal(double *x,const double *lo,const double *hi,const double *sig,int np,long iters,double T0,double T1,unsigned long long seed){
  rs=seed*2685821657736338717ULL+88172645463325252ULL;
  double *cur=malloc(sizeof(double)*np),*best=malloc(sizeof(double)*np);
  memcpy(cur,x,sizeof(double)*np);memcpy(best,x,sizeof(double)*np);
  double cc=cost(cur),bc=cc,T=T0,k=pow(T1/T0,1.0/(double)iters);
  for(long it=0;it<iters;it++){
    int i=(int)(urand()*np); if(i>=np)i=np-1; double old=cur[i];
    double v=old+sig[i]*grand()*(0.3+0.7*T/T0); if(v<lo[i])v=lo[i]; if(v>hi[i])v=hi[i];
    cur[i]=v; double nc=cost(cur);
    if(nc<cc||urand()<exp(-(nc-cc)/T)){cc=nc; if(cc<bc){bc=cc;memcpy(best,cur,sizeof(double)*np);}}
    else cur[i]=old;
    T*=k;
  }
  memcpy(x,best,sizeof(double)*np);free(cur);free(best);return bc;
}
void get_geom(const double *x,double *opx,double *opy,double *occ,double *oang,double *ox){
  compute(x);
  for(int i=0;i<NI;i++){opx[i]=px[i];opy[i]=py[i];}
  for(int c=0;c<NC;c++){occ[c*3]=ccx[c];occ[c*3+1]=ccy[c];occ[c*3+2]=cr[c];for(int k=0;k<MAXM;k++)oang[c*MAXM+k]=cang[c][k];}
  for(int e=0;e<NX;e++)for(int k=0;k<5;k++)ox[e*5+k]=xg[e][k];
}
