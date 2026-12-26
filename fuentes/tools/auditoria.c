/* auditoría: juega una fase con la nave invulnerable y sin disparar (o disparando) y vigila cada cuadro:
   enemigos y cápsulas dentro del decorado, balas paradas, sprites que no caben en su fila.  auditoria f.xex f.lbl cuadros semilla dispara [modo 0-1] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "libatari800.h"
static UBYTE*m; static char N[4000][32]; static int V[4000],nl;
static int L(const char*s){for(int i=0;i<nl;i++)if(!strcmp(N[i],s))return V[i];printf("falta %s\n",s);exit(1);}
static int aRL,aRH,aS0,aF;
static int solid(int x,int y){int b=(x+m[aF]-35)>>2,r=(y-42)>>3;if(r<0||r>19||b<0||b>47)return 0;return (m[(m[aRL+r]+256*m[aRH+r]+b)&0xffff]&0x7f)>=m[aS0];}
int main(int c,char**v){FILE*f=fopen(v[2],"r");char l[200];while(fgets(l,200,f)){unsigned a;char n[64];if(sscanf(l,"al %x .%63s",&a,n)==2&&nl<4000){strncpy(N[nl],n,31);V[nl++]=a;}}fclose(f);
 int tot=atoi(v[3]);srand(atoi(v[4]));int fire=atoi(v[5]);char*a[]={"-xl","-ntsc","-nobasic",v[1],NULL};if(!libatari800_init(4,a))return 1;
 input_template_t in;m=libatari800_get_main_memory_ptr();aRL=L("ROWLL");aRH=L("ROWLH");aS0=L("solid0");aF=L("fine");
 int OT=L("OT"),OX=L("OX"),OY=L("OY"),OW=L("OWID"),OH=L("OHGT"),e0x=L("e0x"),st=L("state"),gm=L("gmode"),co=L("coarse"),sx=L("shipx"),sy=L("shipy"),lag=L("lag"),fr=L("frame"),pc=L("pcap"),OPT=L("OPAT"),SDY=L("SDY"),rdy=L("shown");
 int age[10]={0},in_[10]={0},pt[10]={0},still[2]={0},cae[2]={0},px[2]={0},py[2]={0},d=0,n=0,lg=0,pl=0,viv=0,fv=0,maxv=0,parp=0,dib=0,caps=0,michi=0,espera=0,pf=-1,hang=0; int LC[60]={0},LT[20]={0},pT[20]={0},dT[20]={0},tN[20]={0},tS[20]={0};
 for(int k=0;k<tot;k++){libatari800_clear_input_array(&in); if(c>6){m[0x580]=0x56;m[0x581]=atoi(v[6]);if(k<30)for(int q=2;q<16;q++)m[0x580+q]=0;}
  if(m[gm]!=1){in.start=(k%40)<3;in.trig0=(k%60)<3;}
  else{ if(m[st]==2){printf("jefe en %d\n",k);break;}
   if(n--<=0){static int D[]={1,2,1,2,5,6,9,10,0};d=D[rand()%9];n=8+rand()%30;} in.joy0=d;in.trig0=fire&&(k%14)<11;
   int al=0;
   for(int i=0;i<10;i++){int t=m[OT+i];
    if(t!=pt[i]||!t){ if(pt[i]&&pt[i]!=5&&in_[i]>=6)printf("  col %d tipo %d pat %d: %d cuadros dentro del decorado\n",m[co]+256*m[co+1],pt[i],m[OPT+i],in_[i]); if(t&&t!=5&&t!=pt[i])tN[t]++; if((t==3||t==4||t==14)&&t!=pt[i])caps++; if(t==12&&t!=pt[i])michi++; in_[i]=0; pt[i]=t; }
    if(!t||t==5)continue; al++; int X=m[OX+i],Y=m[OY+i],w=m[OW+t],h=m[OH+t]; if(X>=212||X<44)continue;
    int s=0; for(int q=0;q<5;q++){static int U[]={1,0,2,1,1},W[]={1,1,1,0,2}; if(solid(X+w*U[q]/2-(U[q]==2),Y+h*W[q]/2-(W[q]==2)))s++;}
    if(t==15?solid(X+12,Y+10):s>=2){in_[i]++;tS[t]++;} dib++; if(!m[SDY+(m[rdy]?10:0)+i]){parp++;pT[t]++;} dT[t]++; }
   if(al>maxv)maxv=al; viv+=al;fv++;
   for(int b=0;b<2;b++){int x=m[e0x+b*4],y=m[e0x+b*4+1]; if(x&&x==px[b]&&y==py[b]){if(++still[b]==20)printf("  BALA PARADA en %d,%d col %d\n",x,y,m[co]+256*m[co+1]);}else still[b]=0; if(x&&x==px[b]){if(++cae[b]==6)printf("  BALA QUE CAE en %d,%d col %d\n",x,y,m[co]+256*m[co+1]);}else cae[b]=0; px[b]=x;py[b]=y;}
   if(m[pc]){if(++espera==600)printf("  cápsula esperando 10 s col %d\n",m[co]+256*m[co+1]);}else espera=0;
   if(m[lag]!=pl){int q=(m[lag]-pl)&255; lg+=q; LC[(m[co]+256*m[co+1])/25]+=q; for(int i=0;i<10;i++)LT[m[OT+i]%20]+=q; pl=m[lag];}
   if(m[fr]==pf){if(++hang==200){printf("COLGADO\n");break;}}else hang=0;pf=m[fr]; }
  libatari800_next_frame(&in);}
 printf("enemigos a la vez: media %.1f máx %d · cápsulas %d · Michi %d · cuadros perdidos %d de %d · sin dibujar por turnos %.1f %%\n",viv/(double)fv,maxv,caps,michi,lg,fv,100.*parp/(dib+1));
 for(int t=1;t<20;t++)if(tN[t])printf("  tipo %d: %d%s %d%%",t,tN[t],tS[t]?" (roza)":"",100*pT[t]/(dT[t]+1)); printf("\n  perdidos cada 25 columnas:");for(int i=0;i<36;i++)printf(" %d",LC[i]);printf("\n  presentes al perder (por tipo, sobre %d):",lg);for(int t=1;t<20;t++)if(LT[t])printf(" %d:%d",t,LT[t]);printf("\n");return 0;}
