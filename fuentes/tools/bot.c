/* bot: juega una fase leyendo la memoria del emulador. bot juego.xex|atr etiquetas.lbl cuadros semilla [-pal]
   informa de daños, cascos perdidos, avance, cuadros perdidos y basura gráfica fuera de la pantalla */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "libatari800.h"
static UBYTE *m; static char N[4000][32]; static int V[4000], nl;
static int L(const char*s){for(int i=0;i<nl;i++)if(!strcmp(N[i],s))return V[i];return -1;}
static int aRL,aRH,aS0,aF;
static int solid(int x,int y,int adv){ /* adv: píxeles que habrá avanzado el decorado */
  int b=(x+m[aF]+adv-35)>>2,r=(y-42)>>3; if(y<42||r>19)return 1; if(b<0||b>58)return 0;
  int c=m[(m[aRL+r]+256*m[aRH+r]+b)&0xffff]&0x7f; return c>=m[aS0]; }
int main(int c,char**v){
  FILE*f=fopen(v[2],"r");char l[200];while(fgets(l,200,f)){unsigned a;char n[64];if(sscanf(l,"al %x .%63s",&a,n)==2&&nl<4000){strncpy(N[nl],n,31);V[nl++]=a;}}fclose(f);
  int tot=atoi(v[3]);srand(atoi(v[4]));int skill=c>6?atoi(v[6]):1;
  char*a[]={"-xl","-ntsc","-nobasic",c>5?v[5]:"-ntsc",v[1],NULL}; if(!libatari800_init(5,a))return 1;
  input_template_t in; m=libatari800_get_main_memory_ptr();
  aRL=L("ROWLL");aRH=L("ROWLH");aS0=L("solid0");aF=L("fine");
#define A(n) static int n=-1; if(n<0)n=L(#n);
  setvbuf(stdout,0,_IOLBF,0); int RT=strstr(v[2],"f1")?9:strstr(v[2],"f5")?10:-1;
  int pl=-1,pi=-1,pf=-1,still=0,jy=0,hold=0,basura=0,lagt=0,plag=0,maxb=0,lastc=-1,dm=0,dl=0,pb=-1,ps=-1; int wasplay=0;
  for(int k=0;k<tot;k++){
    A(shipx)A(shipy)A(shipst)A(OT)A(OX)A(OY)A(OWID)A(OHIT)A(e0x)A(e0y)A(e0dx)A(e0dy)A(e1x)A(e1y)A(e1dx)A(e1dy)A(state)A(gmode)A(lives)A(integ)A(frame)A(coarse)A(lag)A(bst)A(bstg)A(PST)A(PHPT)A(PTY)A(PTH)A(NP)A(bmt)A(beamr)A(atk)A(lane)A(platef)A(ODY)A(OS)A(TBK)A(scroll)A(btot)A(GEYCL)A(GEYCH)A(gtm)A(genoff)A(bxl)
    libatari800_clear_input_array(&in);
    if(m[gmode]==1){ wasplay=1;
      int sx=m[shipx],sy=m[shipy],best=0;double bs=-1e9; int boss=m[state]==2;
      if(k%(skill?2:6)==0){
      double ty=sy; double tw=0; int tx=boss?72:70;
      if(boss&&m[bst]==3){ for(int i=0;i<m[0]*0+8;i++) if(m[PST+i]==1&&m[PHPT+i]){ty=m[PTY+i]+m[PTH+i]/2-6;tw=3;} if(!tw){ty=118;tw=.4;} }
      else { int bd=999; for(int i=0;i<10;i++){int t=m[OT+i]; if(!t||t==5)continue; int d=m[OX+i]-sx; if(d>0&&d<bd){ if(t==3||t==4||t==12||t==14){bd=d/2;ty=m[OY+i];tw=2.5;tx=m[OX+i]-4;} else {bd=d;ty=m[OY+i];tw=1;} } } }
      for(int d=0;d<9;d++){ int dx=(d%3-1)*2,dy=(d/3-1)*2; double s=0; 
        double x=sx,y=sy;
        for(int t=1;t<=26;t++){ if(t<=(d==4?0:12)){x+=dx;y+=dy;} if(x<50)x=50;if(x>176)x=176;if(y<48)y=48;if(y>189)y=189; if(!boss&&m[shipy]>=76&&RT==9&&y<78)y=78;
          int adv=m[scroll]?t/2:0; double w=30.0/(t+3);
          int X=x,Y=y; if(solid(X+12,Y+6,adv)||solid(X+7,Y+9,adv)||solid(X+6,Y+2,adv)||solid(X+1,Y+6,adv)||solid(X+18,Y+6,adv))s-=w*9;
          for(int i=0;i<10;i++){int o=m[OT+i]; if(!o||o==5||o==3||o==4||o==12||o==14)continue; double ox=m[OX+i]-(o==6?.5:1.7)*t,oy=m[OY+i];
            if(ox<x+17&&ox+m[OWID+o]+4>x&&oy<y+12&&oy+m[OHIT+o]+4>y)s-=w*8;}
          for(int b=0;b<2;b++){int bx=m[b?e1x:e0x];if(!bx)continue; double X2=bx+(signed char)m[b?e1dx:e0dx]*t,Y2=m[b?e1y:e0y]+(signed char)m[b?e1dy:e0dy]*t/2.;
            if(X2+6>x&&X2<x+17&&Y2+5>y&&Y2<y+13)s-=w*8;}
          for(int r=2;r<18;r++){int q=m[TBK+r]; int hot=0; if(boss&&m[atk]==4&&m[bmt]&&(r==m[beamr]||r==m[beamr]+1))hot=1;
            for(int i=0;i<10;i++)if(m[OT+i]==(RT)&&m[OS+i]==1&&m[ODY+i]==r&&m[OX+i]>x)hot=1; (void)q;
            if(hot&&y+9>=42+8*r&&y<=42+8*r+8)s-=w*4;}
          if(boss&&m[platef]&&m[atk]==5){int lo[3]={58,98,146},hi[3]={86,134,174};int n=m[lane]; if(y<lo[n]+2||y>hi[n]-12)s-=w*2;}
          if(GEYCL>0&&!boss)for(int g=0;g<4;g++){int bc=m[GEYCL+g]+256*m[GEYCH+g]-m[coarse]-256*m[coarse+1];if(bc<0||bc>46)continue;int gx=35+4*bc-adv; int on=(m[gtm]+t)%160; if(!m[genoff]&&on>=96&&gx<x+16&&gx+6>x)s-=w*6;}
        }
        s-=tw*fabs(y-ty)*.35; s-=fabs(x-tx)*.12; s-=fabs(y-118)*.02; if(boss&&x+18>m[bxl])s-=40; s+=(rand()%100)/200.;
        if(s>bs){bs=s;best=d;} }
      int dx=best%3-1,dy=best/3-1; hold=(dy<0?1:dy>0?2:0)|(dx<0?4:dx>0?8:0);}
      in.joy0=hold; in.trig0=(k%16)<13; { static int so=-1; if(so<0)so=L("sonar"); if(so>0&&m[so]&&(m[integ]==1||(m[e0x]&&m[e1x])||(m[state]==2&&m[bst]==3&&k%400<3))&&k%8<4)in.keychar=' '; }
      if(m[lives]!=pl&&pl>=0&&m[lives]<pl){dl++;printf("  %6d casco perdido (col %d jefe %d patron %d atq %d)\n",k,m[coarse]+256*m[coarse+1],m[bst],m[bstg],m[atk]);}
      if((m[integ]<pi&&pi>0)||(pl>0&&m[lives]<pl)){ int X=m[shipx],Y=m[shipy],r=0; if(m[lives]==pl)dm++;
        if(solid(X+12,Y+6,0)||solid(X+7,Y+8,0)||solid(X+6,Y+3,0)||solid(X+1,Y+6,0))r|=1;
        for(int i=0;i<10;i++){int o=m[OT+i];if(o&&m[OX+i]<X+16&&m[OX+i]+m[OWID+o]+3>X&&m[OY+i]<Y+11&&m[OY+i]+14>Y)r|=2|(o<<8);}
        printf("  %6d golpe col %d causa%s%s tipo %d atq %d\n",k,m[coarse]+256*m[coarse+1],r&1?" PARED":"",r&2?" OBJETO":r?"":" bala/rayo",r>>8,m[state]==2?m[atk]:0);} pl=m[lives];pi=m[integ];
      if(plag!=m[lag]){lagt+=(m[lag]-plag)&255;plag=m[lag];}
      if(m[bst]!=pb||m[bstg]!=ps){pb=m[bst];ps=m[bstg];printf("  %6d bst %d patron %d vida %d cascos %d int %d daños %d lag %d\n",k,pb,ps,m[btot],m[lives],m[integ],dm,lagt);}
      if(m[frame]==pf){if(++still==200){printf("COLGADO en %d\n",k);break;}}else still=0; pf=m[frame];
      UBYTE*s=libatari800_get_screen_ptr(); int g=0; for(int y=0;y<240;y++)if(y<22||y>206)for(int x=40;x<344;x++)if(s[y*384+x])g++;
      if(g>0){basura++; if(basura<6)printf("  %6d basura fuera de campo %d px\n",k,g);}
    } else { pl=-1;plag=0; if(wasplay&&k%2==0&&0)break; in.start=(k%40)<3; in.trig0=(k%60)<3; if(wasplay){printf("  %6d fin de partida\n",k);break;} }
    libatari800_next_frame(&in);
    {static char*vd;static int a0=-1,b0;static FILE*fv,*fa;if(a0<0){vd=getenv("VID");a0=vd?atoi(getenv("DE")):0;b0=vd?atoi(getenv("A")):0;if(vd){char p[200];sprintf(p,"%s.v",vd);fv=fopen(p,"wb");sprintf(p,"%s.a",vd);fa=fopen(p,"wb");}} if(vd&&k>=a0&&k<b0){if(k%2==0)fwrite(libatari800_get_screen_ptr(),1,384*240,fv);fwrite(libatari800_get_sound_buffer(),1,libatari800_get_sound_buffer_len(),fa);} if(vd&&k==b0){fclose(fv);fclose(fa);return 0;}}
  }
  printf("RESUMEN daños %d cascos %d lag %d basura %d puntos %02X%02X%02X\n",dm,dl,lagt,basura,m[L("score")+2],m[L("score")+1],m[L("score")]);
  return 0;}
