/* prueba del SONAR: qué gestos lo lanzan y cuáles no.  toques f.xex f.lbl */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "libatari800.h"
static UBYTE*m;static char N[4000][32];static int V[4000],nl;static int L(const char*s){for(int i=0;i<nl;i++)if(!strcmp(N[i],s))return V[i];printf("falta %s\n",s);exit(1);}
int main(int c,char**v){FILE*f=fopen(v[2],"r");char l[200];while(fgets(l,200,f)){unsigned a;char n[64];if(sscanf(l,"al %x .%63s",&a,n)==2&&nl<4000){strncpy(N[nl],n,31);V[nl++]=a;}}fclose(f);
 char*a[]={"-xl","-ntsc","-nobasic",v[1],NULL};if(!libatari800_init(4,a))return 1;input_template_t in;m=libatari800_get_main_memory_ptr();
 int S=L("sonar"),G=L("gmode"),O=L("onda");
 struct{const char*n;const char*g;int carga,esp;}T[]={ /* + n cuadros pulsado, - n suelto, B barra */
  {"mantener 3 s","+180 -30",1,1},{"dos toques","-30 +4 -5 +4 -20",1,0},{"dos toques lentos (8/10)","-30 +8 -10 +8 -20",1,0},{"mantener, soltar un instante, mantener","+60 -5 +60 -20",1,1},{"mantener y luego dos toques","+60 -8 +4 -5 +4 -20",1,0},
  {"un toque","-30 +4 -40",1,1},{"toques sueltos cada medio segundo","-30 +4 -26 +4 -26 +4 -30",1,1},{"toque y mantener","-30 +4 -5 +60 -20",1,1},{"tres toques seguidos","-30 +4 -5 +4 -5 +4 -20",1,0},{"pulsación larga y toque","-30 +14 -5 +4 -20",1,1},{"barra","-30 B -20",1,0},{"barra sin soltar el disparo","+30 B +20",1,0},{"dos toques sin carga","-30 +4 -5 +4 -20",0,0}};
 for(int k=0;k<4000&&m[G]!=1;k++){libatari800_clear_input_array(&in);in.start=(k%40)<3;libatari800_next_frame(&in);}
 int mal=0;for(int t=0;t<(int)(sizeof T/sizeof*T);t++){for(int k=0;k<40;k++){libatari800_clear_input_array(&in);libatari800_next_frame(&in);}m[S]=T[t].carga;int o=0;char b[99];strcpy(b,T[t].g);
  for(char*p=strtok(b," ");p;p=strtok(0," ")){int n=*p=='B'?3:atoi(p+1);for(int i=0;i<n;i++){libatari800_clear_input_array(&in);in.trig0=*p=='+'||(*p=='B'&&strstr(T[t].n,"sin soltar"));if(*p=='B')in.keychar=' ';libatari800_next_frame(&in);if(m[O])o=1;}}
  int ok=m[S]==T[t].esp&&o==(T[t].carga&&!T[t].esp);mal+=!ok;printf("%s %-42s carga %d -> %d onda %d\n",ok?"bien":"MAL ",T[t].n,T[t].carga,m[S],o);}
 printf(mal?"FALLOS: %d\n":"todo bien\n",mal);return mal;}
