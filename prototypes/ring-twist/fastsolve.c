// BFS par solver for Ring Twist. stdin: S R U nl (locked count) ; R rows of S ints ; U units: size then ring ids
// state = offsets of units (S^U) x cleared mask (tiles <=32). prints par or -1.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
int S,R,U,ring[4][8],unitsz[4],unitr[4][4],tid[4][8],T;
static int clearmask(int*offr,unsigned cm){ // returns new cleared mask after cascading clears
  for(;;){int hit=0;
    for(int p=0;p<S;p++){int c0=-2,ok=1;unsigned m=0;
      for(int r=0;r<R;r++){int i=((p-offr[r])%S+S)%S;int t=tid[r][i];
        if(t<0||(cm>>t&1)){ok=0;break;} int c=ring[r][i]; if(c0==-2)c0=c; else if(c!=c0){ok=0;break;} m|=1u<<t;}
      if(ok){cm|=m;hit=1;}}
    if(!hit)return cm;}}
int main(){scanf("%d %d %d",&S,&R,&U);T=0;
  for(int r=0;r<R;r++)for(int i=0;i<S;i++){scanf("%d",&ring[r][i]);tid[r][i]=ring[r][i]>=0?T++:-1;}
  for(int u=0;u<U;u++){scanf("%d",&unitsz[u]);for(int j=0;j<unitsz[u];j++)scanf("%d",&unitr[u][j]);}
  unsigned full=(T==32)?0xffffffffu:((1u<<T)-1);
  int offstates=1;for(int u=0;u<U;u++)offstates*=S;
  // visited: hash set on (offidx, mask)
  size_t cap=1<<24; uint64_t*keys=calloc(cap,8); 
  #define KEY(o,m) ((((uint64_t)(o))<<32)|(uint64_t)(m))
  uint64_t*q=malloc(sizeof(uint64_t)*(cap)); uint8_t*d=malloc(cap); size_t qh=0,qt=0;
  int offr[4]={0};unsigned m0=clearmask(offr,0); if(m0==full){printf("0\n");return 0;}
  #define INS(k) ({size_t h=(k*11400714819323198485ull)>>40; int ins=0; while(1){ if(!keys[h&(cap-1)]){keys[h&(cap-1)]=k+1;ins=1;break;} if(keys[h&(cap-1)]==k+1)break; h++;} ins;})
  uint64_t k0=KEY(0,m0); INS(k0); q[qt]=k0; d[qt++]=0;
  while(qh<qt){uint64_t k=q[qh];int dep=d[qh++];int oi=k>>32;unsigned cm=(unsigned)k;
    int uo[4];int t=oi;for(int u=0;u<U;u++){uo[u]=t%S;t/=S;}
    for(int u=0;u<U;u++)for(int s=1;s<S;s++){int no[4];memcpy(no,uo,sizeof no);no[u]=(no[u]+s)%S;
      int o2[4]={0};for(int v=0;v<U;v++)for(int j=0;j<unitsz[v];j++)o2[unitr[v][j]]=no[v];
      unsigned nm=clearmask(o2,cm);int ni=0;for(int v=U-1;v>=0;v--)ni=ni*S+no[v];
      if(nm==full){printf("%d\n",dep+1);return 0;}
      uint64_t nk=KEY(ni,nm); if(INS(nk)){ if(qt>=cap){printf("-1\n");return 0;} q[qt]=nk;d[qt++]=dep+1;}}}
  printf("-1\n");return 0;}
