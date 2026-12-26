/* recorre el juego entero (disco o cartucho) con el truco puesto: cadena juego.atr cuadros prefijo [-pal] [paso] */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "libatari800.h"
int main(int c,char**v){ char*a[]={"-xl","-nobasic","-nopatchall",c>4?v[4]:"-ntsc",v[1],NULL}; if(!libatari800_init(5,a))return 1;
  input_template_t in; UBYTE*m=libatari800_get_main_memory_ptr(); int tot=atoi(v[2]),paso=c>5?atoi(v[5]):3000; UBYTE old[16]={0}; int d=0,n=0,shot=0,last=0; srand(3); setvbuf(stdout,0,_IOLBF,0);
  for(int k=0;k<tot;k++){ libatari800_clear_input_array(&in);
    if(k<1500){ int t=k-700; if((t>=0&&t<6)||(t>=20&&t<26))in.joy0=2; if((t>=40&&t<45)||(t>=100&&t<105)||(t>200&&t%120<4))in.trig0=1; }
    else { if(n--<=0){static int D[]={1,2,1,2,5,6,4,9,10,4};d=D[rand()%10];n=8+rand()%40;} in.joy0=d; in.trig0=(k%14)<11; }
    if(m[0x580]==0x56)m[0x58C]=1; if(k%1000==0)printf("",0);
    libatari800_next_frame(&in);
    if(memcmp(old,m+0x580,16)){ printf("%7d PERS",k); for(int i=0;i<16;i++)printf(" %02X",m[0x580+i]); printf("\n"); memcpy(old,m+0x580,16); last=k;}
    if(k%paso==0||(last&&k==last+400)){ char p[100]; sprintf(p,"%s%04d.raw",v[3],shot++); FILE*o=fopen(p,"wb"); fwrite(libatari800_get_screen_ptr(),1,384*240,o); fclose(o);} }
  return 0;}
