// 正方形にカットした宝石を真上から見た絵を、光の屈折・全反射・分散・吸収を追って計算する
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef struct { double x, y, z; } V;
static V P_n[96]; static double P_d[96]; static int NP = 0, PAV = 999; static double FOIL = 0.9;
static double dot(V a, V b){ return a.x*b.x+a.y*b.y+a.z*b.z; }
static V mk(double x, double y, double z){ V v = {x,y,z}; return v; }
static V add(V a, V b, double s){ return mk(a.x+b.x*s, a.y+b.y*s, a.z+b.z*s); }
static void plane(double nx, double ny, double nz, double px, double py, double pz){
  double l = sqrt(nx*nx+ny*ny+nz*nz); V n = mk(nx/l, ny/l, nz/l); P_n[NP] = n; P_d[NP] = dot(n, mk(px,py,pz)); NP++;
}
typedef struct { double el, az, rad, I; } Light;
static Light LS[] = { {55,0,9,9}, {34,140,7,7}, {70,250,6,8}, {36.1,54.3,2.64,23.3}, {49.2,131.6,1.69,31.1}, {18.3,156.1,1.71,23.6}, {42.3,297.7,1.8,26}, {54.9,341.2,2.52,29.1}, {76.5,16.8,2.97,27.2}, {24.9,42.4,2.09,36.7}, {27.2,209.4,2.62,28.7}, {50,22.6,1.7,25.7}, {58.2,153.9,2.1,32.5}, {44.1,107.9,2.87,34.6}, {31.1,206.8,2.44,37.8}, {61.2,103.7,3.17,24.1}, {41.9,272.6,1.84,30.8}, {18.4,240.6,2.82,32.3}, {70.3,112.9,2.71,32.7}, {52,164.2,2.94,39} };
#define NL (sizeof(LS)/sizeof(LS[0]))
static double ENVB = 1.0, SPOT = 1.0, CH = 0.94, CQ = 0.55; static int SQ = 0;
static double sstep(double a, double b, double x){ double t = (x-a)/(b-a); t = t<0?0:(t>1?1:t); return t*t*(3-2*t); }
static double env(V d, double rot){
  if (d.z<=0) return 0.02;
  double el = asin(d.z)*180/M_PI, az = atan2(d.y, d.x)-rot;
  double ring = sstep(8,28,el)*(1-sstep(74,84,el));            // 真上（見る人の頭）と地平線は暗い
  double lobes = 0.5+0.5*cos(3*az+0.6); lobes = lobes*lobes*lobes;   // 窓のような明るい帯が3つ
  double v = ENVB*(0.045+ring*(0.10+1.5*lobes)*(0.55+0.45*sstep(20,60,el)));
  for (unsigned i=0;i<NL;i++){
    double e = LS[i].el*M_PI/180, a = LS[i].az*M_PI/180+rot, cr = cos(LS[i].rad*M_PI/180);
    V L = mk(cos(e)*cos(a), cos(e)*sin(a), sin(e)); double c = dot(d, L);
    if (c>cr){ double q = (c-cr)/(0.35*(1-cr)); v += SPOT*LS[i].I*(q>1?1:q); }
  }
  return v;
}
static double fres(double n1, double n2, double ci, double ct){ double rs = (n1*ci-n2*ct)/(n1*ci+n2*ct), rp = (n1*ct-n2*ci)/(n1*ct+n2*ci); return 0.5*(rs*rs+rp*rp); }
static int trace(double ox, double oy, double n, double k, double rot, double *out){
  V o = mk(ox, oy, 5), d = mk(0,0,-1); double tin = -1e9, tout = 1e9; int ie = -1;
  for (int i=0;i<NP;i++){ double nd = dot(P_n[i], d), t = (P_d[i]-dot(P_n[i], o))/nd; if (nd<-1e-12){ if (t>tin){ tin = t; ie = i; } } else if (nd>1e-12){ if (t<tout) tout = t; } else if (dot(P_n[i], o)>P_d[i]) return 0; }
  if (ie<0 || tin>=tout) return 0;
  V p = add(o, d, tin), N = P_n[ie]; double ci = -dot(d, N), eta = 1/n, s2 = eta*eta*(1-ci*ci), ct = sqrt(1-s2), R = fres(1, n, ci, ct), rad = 0;
  rad += R*env(add(d, N, 2*ci), rot);
  d = add(mk(d.x*eta, d.y*eta, d.z*eta), N, eta*ci-ct); double w = 1-R;
  for (int b=0;b<40 && w>0.002;b++){
    double t = 1e9; int ix = -1;
    for (int i=0;i<NP;i++){ double nd = dot(P_n[i], d); if (nd>1e-12){ double tt = (P_d[i]-dot(P_n[i], p))/nd; if (tt<t){ t = tt; ix = i; } } }
    if (ix<0) break; if (t<0) t = 0;
    p = add(p, d, t); w *= exp(-k*t); N = P_n[ix]; ci = dot(d, N); s2 = n*n*(1-ci*ci);
    if (ix>=PAV){ w *= FOIL; }
    else if (s2<1){ ct = sqrt(1-s2); R = fres(n, 1, ci, ct); V td = add(mk(d.x*n, d.y*n, d.z*n), N, ct-n*ci); rad += w*(1-R)*env(td, rot); w *= R; }
    d = add(d, N, -2*ci);
  }
  *out = rad; return 1;
}
int main(int argc, char **argv){
  int T = argc>5?atoi(argv[5]):128, NPH = argc>6?atoi(argv[6]):24, SS = argc>7?atoi(argv[7]):5; double half = T*0.375;
  if (argc>8) ENVB = atof(argv[8]); if (argc>9) SPOT = atof(argv[9]); if (argc>10) CH = atof(argv[10]); if (argc>11) { SQ = 1; CQ = atof(argv[11]); }
  double kR = atof(argv[1]), kG = atof(argv[2]), kB = atof(argv[3]); const char *fn = argv[4];
  // ガードル（外周）と角の面取り
  plane(1,0,0, 1,0,0); plane(-1,0,0, -1,0,0); plane(0,1,0, 0,1,0); plane(0,-1,0, 0,-1,0);
  for (int k=0;k<4;k++){ double a = (45+90*k)*M_PI/180; plane(cos(a), sin(a), 0, CH*cos(a)*M_SQRT2, CH*sin(a)*M_SQRT2, 0); }
  // クラウン（上側）：テーブル、主面、角の面、ガードル寄りの面、テーブル寄りの面
  plane(0,0,1, 0,0,0.30);
  for (int k=0;k<4;k++){ double a = 90*k*M_PI/180; plane(cos(a)*0.30, sin(a)*0.30, 0.48, cos(a), sin(a), 0); }
  for (int k=0;k<4;k++){ double a = (45+90*k)*M_PI/180; plane(cos(a)*0.30, sin(a)*0.30, 0.40, CH*cos(a)*M_SQRT2, CH*sin(a)*M_SQRT2, 0); }
  for (int k=0;k<4;k++) for (int s=-1;s<=1;s+=2){ double a = (90*k+25*s)*M_PI/180, b = 90*k*M_PI/180; plane(cos(a)*0.55, sin(a)*0.55, 0.45, cos(b)-sin(b)*CQ*s, sin(b)+cos(b)*CQ*s, 0); }
  for (int k=0;k<8;k++){ double a = (22.5+45*k)*M_PI/180; plane(cos(a)*0.18, sin(a)*0.18, 0.5, 0.56*cos(a), 0.56*sin(a), 0.30); }
  // パビリオン（下側）：主面、角の面、ガードル寄りの面、その間の面
  PAV = NP; double g = 0.06, zc = 0.96;
  for (int k=0;k<4;k++){ double a = 90*k*M_PI/180; plane(cos(a)*(zc-g), sin(a)*(zc-g), -1.0, 0,0,-zc); }
  for (int k=0;k<4;k++){ double a = (45+90*k)*M_PI/180, Rr = CH*M_SQRT2; plane(cos(a)*(zc-g), sin(a)*(zc-g), -Rr, 0,0,-zc); }
  for (int k=0;k<4;k++) for (int s=-1;s<=1;s+=2){ double a = (90*k+20*s)*M_PI/180, ap = 1.35, Rr = SQ ? (cos(20*M_PI/180)+sin(20*M_PI/180))*CH : 1/cos(20*M_PI/180); plane(cos(a)*(ap-g), sin(a)*(ap-g), -Rr, 0,0,-ap); }
  for (int k=0;k<4;k++) for (int s=-1;s<=1;s+=2){ double a = (90*k+35*s)*M_PI/180, ap = 1.12, Rr = SQ ? (cos(35*M_PI/180)+sin(35*M_PI/180))*CH : 1/cos(35*M_PI/180); plane(cos(a)*(ap-g), sin(a)*(ap-g), -Rr, 0,0,-ap); }
  double nn[3] = {1.985, 2.0, 2.025}, kk[3] = {kR, kG, kB};
  float *buf = malloc(sizeof(float)*NPH*T*T*4); FILE *f = fopen(fn, "wb");
  for (int ph=0; ph<NPH; ph++){ double rot = 2*M_PI*ph/NPH;
    for (int y=0;y<T;y++) for (int x=0;x<T;x++){
      double acc[3] = {0,0,0}; int hit = 0;
      for (int sy=0;sy<SS;sy++) for (int sx=0;sx<SS;sx++){
        double gx = (x+(sx+0.5)/SS-T/2.0)/half, gy = (y+(sy+0.5)/SS-T/2.0)/half, r; int h = 0;
        for (int c=0;c<3;c++) if (trace(gx, gy, nn[c], kk[c], rot, &r)){ acc[c] += r; h = 1; }
        hit += h;
      }
      float *o = buf+((size_t)ph*T*T+y*T+x)*4; double inv = hit ? 1.0/hit : 0;
      o[0] = acc[0]*inv; o[1] = acc[1]*inv; o[2] = acc[2]*inv; o[3] = (float)hit/(SS*SS);
    } }
  fwrite(buf, sizeof(float), (size_t)NPH*T*T*4, f); fclose(f); fprintf(stderr, "planes %d\n", NP); return 0;
}
