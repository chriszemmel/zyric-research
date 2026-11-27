// Exhaustive branch-and-bound for the best square tile map on an R x C canvas (version 2).
// Minimises the neighbour error subject to flips <= FCAP and edge-connectedness.
// Internally all costs are doubled ("quarter points") so that the bound can use halves.
//
// Search tree: one level per state. At each node the state with the largest forced cost is
// chosen and tried on every free cell (cheapest first).
// Lower bound at a node = cost so far
//   + sum over unplaced states s of  min over free cells q of
//       [ cost of s on q against all placed states
//         + 1/2 * cheapest possible cost of s against its unplaced true neighbours,
//           given how many free edge/corner cells surround q ]
// The 1/2 avoids counting an unplaced pair twice. A node is cut when bound > best known.
// Usage: bnb2 R C FCAP UB [firstState firstCellLo firstCellHi]   (instance on stdin; UB in half points)
#include <bits/stdc++.h>
using namespace std;
int n, R, C, N, FCAP; long long UB;
int adjm[32][32], ns_[32][32], ew_[32][32], sns[32][32];
int cellOf[32]; bool usedCell[64];
int pc[32][64], pf[32][64];
vector<int> nbE[64], nbC[64];
long long nodes = 0; vector<vector<int>> sols; long long bestE;
int rootLo = 0, rootHi = 1 << 30;
inline int strength(int p, int q){ int dr=abs(p/C-q/C), dc=abs(p%C-q%C); if(dr+dc==1) return 2; if(dr==1&&dc==1) return 1; return 0; }
inline int pairErr(int a,int b,int p,int q){ int s=strength(p,q); return 2*(adjm[a][b]? 2-s : s); }   // doubled
inline int pairFlip(int a,int b,int p,int q){ int f=0; int dr=p/C-q/C, dc=p%C-q%C;
    if(ns_[a][b]!=0 && ns_[a][b]*dr>0) f++; if(ew_[a][b]!=0 && ew_[a][b]*dc<0) f++;
    if(sns[a][b]!=0 && sns[a][b]*dr>=0) f+=1000;   // strict rule: clearly further north => strictly higher row
    return f; }
bool connectedLayout(){ vector<int> st; vector<char> seen(N,0); int cnt=0; st.push_back(cellOf[0]); seen[cellOf[0]]=1;
    while(!st.empty()){ int p=st.back(); st.pop_back(); cnt++; for(int x: nbE[p]) if(usedCell[x]&&!seen[x]){seen[x]=1; st.push_back(x);} }
    return cnt==n; }
void rec(int placed, long long E, int F, bool r0, bool c0){
    nodes++;
    if(placed==n){ if(!r0||!c0) return; if(!connectedLayout()) return;
        if(E<bestE){ bestE=E; sols.clear(); UB=E; }
        if(E==bestE && sols.size()<200000) sols.push_back(vector<int>(cellOf,cellOf+n)); return; }
    int un[32]; int nu=0; for(int s=0;s<n;s++) if(cellOf[s]<0) un[nu++]=s;
    int fe[64], fc[64];
    for(int c=0;c<N;c++){ if(usedCell[c]) continue; int a=0,b=0; for(int x: nbE[c]) if(!usedCell[x]) a++; for(int x: nbC[c]) if(!usedCell[x]) b++; fe[c]=a; fc[c]=b; }
    long long lb=E; int pick=-1; long long pickKey=-1; int minOf[32];
    for(int k=0;k<nu;k++){ int s=un[k]; int u=0; for(int j=0;j<nu;j++) if(adjm[s][un[j]]) u++;
        long long mn=LLONG_MAX; int cnt=0;
        for(int c=0;c<N;c++){ if(usedCell[c]||F+pf[s][c]>FCAP) continue; cnt++;
            int a=min(u,fe[c]); int b=min(u-a,fc[c]); int rest=u-a-b;
            long long v=pc[s][c] + (b*2 + rest*4)/2;       // doubled units: corner=2, apart=4; half of it
            if(v<mn) mn=v; }
        if(cnt==0) return; minOf[s]=(int)mn; lb+=mn;
        long long key=mn*1000+(100-cnt); if(key>pickKey){pickKey=key;pick=s;} }
    if(lb>UB) return;
    int s=pick; int u=0; for(int j=0;j<nu;j++) if(adjm[s][un[j]]) u++;
    vector<pair<long long,int>> cand;
    for(int c=0;c<N;c++){ if(usedCell[c]||F+pf[s][c]>FCAP) continue;
        int a=min(u,fe[c]); int b=min(u-a,fc[c]); int rest=u-a-b; cand.push_back({pc[s][c]+(b*2+rest*4)/2,c}); }
    sort(cand.begin(),cand.end());
    int idx=0;
    for(auto&pr:cand){ int c=pr.second;
        if(lb-minOf[s]+pr.first>UB) break;
        if(placed==0){ if(idx<rootLo||idx>=rootHi){idx++;continue;} idx++; }
        long long e2=E+pc[s][c]; int f2=F+pf[s][c];
        cellOf[s]=c; usedCell[c]=true;
        for(int k=0;k<nu;k++){ int t=un[k]; if(t==s) continue; for(int q=0;q<N;q++){ if(usedCell[q]) continue; pc[t][q]+=pairErr(t,s,q,c); pf[t][q]+=pairFlip(t,s,q,c);} }
        rec(placed+1,e2,f2,r0||c/C==0,c0||c%C==0);
        for(int k=0;k<nu;k++){ int t=un[k]; if(t==s) continue; for(int q=0;q<N;q++){ if(usedCell[q]) continue; pc[t][q]-=pairErr(t,s,q,c); pf[t][q]-=pairFlip(t,s,q,c);} }
        cellOf[s]=-1; usedCell[c]=false; }
}
int main(int argc,char**argv){
    R=atoi(argv[1]); C=atoi(argv[2]); FCAP=atoi(argv[3]); UB=2LL*atoi(argv[4]); N=R*C;
    if(argc>6){ rootLo=atoi(argv[5]); rootHi=atoi(argv[6]); }
    if(scanf("%d",&n)!=1) return 1;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++) if(scanf("%d",&adjm[i][j])!=1) return 1;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++) if(scanf("%d",&ns_[i][j])!=1) return 1;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++) if(scanf("%d",&ew_[i][j])!=1) return 1;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++) if(scanf("%d",&sns[i][j])!=1) return 1;
    for(int p=0;p<N;p++) for(int q=0;q<N;q++){ int s=strength(p,q); if(s==2) nbE[p].push_back(q); if(s==1) nbC[p].push_back(q); }
    for(int i=0;i<n;i++)cellOf[i]=-1; bestE=LLONG_MAX;
    auto t0=chrono::steady_clock::now();
    rec(0,0,0,false,false);
    double sec=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
    printf("{\"R\":%d,\"C\":%d,\"fcap\":%d,\"best\":%lld,\"count\":%zu,\"nodes\":%lld,\"seconds\":%.2f,\"solutions\":[",R,C,FCAP,bestE==LLONG_MAX?-1:bestE/2,sols.size(),nodes,sec);
    for(size_t k=0;k<sols.size();k++){ printf("%s[",k?",":""); for(int i=0;i<n;i++)printf("%s%d",i?",":"",sols[k][i]); printf("]"); }
    printf("]}\n"); return 0; }
