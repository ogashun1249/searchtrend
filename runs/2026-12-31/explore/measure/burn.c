// 1リクエストを「合計 work_ms の CPU 時間を threads 本で等分して使う仕事」として、壁時計の時間を測る。
//   burn <threads> <work_ms> <concurrent> <runs> <cpu.stat のパス>
// concurrent 件を同時に始め、全部が終わるまで（all_ms）と、1件ごとの時間（req_ms、セミコロン区切り）を CSV で出す。
// リクエストの間は 150〜350ms の乱数で眠り、周期のどこで始まるかを散らす。
#define _GNU_SOURCE
#include <pthread.h>
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <unistd.h>
static int T, K, R; static double W; static pthread_barrier_t go, fin;
static double endt[64]; static int cpu0[64], cpu1[64];
static double now(clockid_t c){struct timespec t;clock_gettime(c,&t);return t.tv_sec*1e3+t.tv_nsec/1e6;}
static void *worker(void *a){
  long id=(long)a; volatile unsigned x=1;
  for(int r=0;r<R;r++){
    pthread_barrier_wait(&go);
    cpu0[id]=sched_getcpu();
    double end=now(CLOCK_THREAD_CPUTIME_ID)+W/T;
    while(now(CLOCK_THREAD_CPUTIME_ID)<end) for(int i=0;i<2000;i++) x=x*1664525u+1013904223u;
    endt[id]=now(CLOCK_MONOTONIC); cpu1[id]=sched_getcpu();
    pthread_barrier_wait(&fin);
  }
  return 0;
}
static void st(const char *p,long long *v){
  char k[64]; long long n; v[0]=v[1]=v[2]=0; FILE *f=fopen(p,"r"); if(!f) return;
  while(fscanf(f,"%63s %lld",k,&n)==2){ if(!strcmp(k,"nr_periods"))v[0]=n; if(!strcmp(k,"nr_throttled"))v[1]=n; if(!strcmp(k,"throttled_time"))v[2]=n; }
  fclose(f);
}
// マシン全体で使われた CPU 時間（ms）。g[0]=user+nice+system+irq+softirq, g[1]=steal。10ms 刻み
static void mach(double *g){
  double u,n,s,i,w,q,f,l; FILE *p=fopen("/proc/stat","r");
  if(fscanf(p,"cpu %lf %lf %lf %lf %lf %lf %lf %lf",&u,&n,&s,&i,&w,&q,&f,&l)!=8) exit(1);
  fclose(p); g[0]=(u+n+s+q+f)*10; g[1]=l*10;
}
int main(int c,char**v){
  T=atoi(v[1]);W=atof(v[2]);K=atoi(v[3]);R=atoi(v[4]); int n=T*K; pthread_t th[64];
  pthread_barrier_init(&go,0,n+1); pthread_barrier_init(&fin,0,n+1);
  srand48(20261231);
  for(long i=0;i<n;i++) pthread_create(&th[i],0,worker,(void*)i);
  printf("run,all_ms,req_ms,d_periods,d_throttled,d_throttled_ms,cpus_start,cpus_end,other_ms,steal_ms\n");
  for(int r=0;r<R;r++){
    usleep(150000+(long)(drand48()*200000));
    long long a[3],b[3]; double g0[2],g1[2]; st(v[5],a); mach(g0); double own=now(CLOCK_PROCESS_CPUTIME_ID);
    double t0=now(CLOCK_MONOTONIC); pthread_barrier_wait(&go); pthread_barrier_wait(&fin); own=now(CLOCK_PROCESS_CPUTIME_ID)-own; mach(g1); st(v[5],b);
    double all=0; char q[512]="",s0[256]="",s1[256]="",z[32];
    for(int k=0;k<K;k++){ double m=0; for(int t=0;t<T;t++){int i=k*T+t; if(endt[i]-t0>m)m=endt[i]-t0;
        sprintf(z,"%s%d",i?" ":"",cpu0[i]);strcat(s0,z); sprintf(z,"%s%d",i?" ":"",cpu1[i]);strcat(s1,z);}
      if(m>all)all=m;
      sprintf(z,"%s%.1f",k?";":"",m); strcat(q,z);}
    printf("%d,%.1f,%s,%lld,%lld,%.1f,%s,%s,%.0f,%.0f\n",r+1,all,q,b[0]-a[0],b[1]-a[1],(b[2]-a[2])/1e6,s0,s1,g1[0]-g0[0]-own,g1[1]-g0[1]);
  }
  for(int i=0;i<n;i++) pthread_join(th[i],0);
}
