// Exhaustive branch-and-bound for the best square tile map on an R x C canvas.
// Minimises the neighbour error (half points) subject to flips <= FCAP and edge-connectedness.
// Reads a small text instance from stdin (see make_instance.py), prints all optimal layouts.
#include <bits/stdc++.h>
using namespace std;
int n, R, C, N, FCAP, UB;
int adjm[32][32], ns[32][32], ew[32][32];
int cellOf[32]; bool usedCell[64];
int pc[32][64], pf[32][64];           // partial error / flips of unplaced state s on cell c vs. placed states
long long nodes = 0;
vector<vector<int>> sols; int bestE;
inline int strength(int p, int q){ int dr=abs(p/C-q/C), dc=abs(p%C-q%C); if(dr+dc==1) return 2; if(dr==1&&dc==1) return 1; return 0; }
inline int pairErr(int a,int b,int p,int q){ int s=strength(p,q); return adjm[a][b]? 2-s : s; }
inline int pairFlip(int a,int b,int p,int q){ // a on p, b on q
    int f=0; int dr=p/C-q/C, dc=p%C-q%C;
    if(ns[a][b]!=0 && ns[a][b]*dr>0) f++;      // a north of b (ns=+1) but drawn below (dr>0)
    if(ew[a][b]!=0 && ew[a][b]*dc<0) f++;      // a east of b (ew=+1) but drawn left (dc<0)
    return f; }
bool connectedLayout(){
    vector<int> st; vector<char> seen(N,0); int cnt=0; st.push_back(cellOf[0]); seen[cellOf[0]]=1;
    while(!st.empty()){ int p=st.back(); st.pop_back(); cnt++; int r=p/C,c=p%C;
        int nb[4][2]={{r+1,c},{r-1,c},{r,c+1},{r,c-1}};
        for(auto&q:nb){ if(q[0]<0||q[0]>=R||q[1]<0||q[1]>=C) continue; int x=q[0]*C+q[1]; if(usedCell[x]&&!seen[x]){seen[x]=1; st.push_back(x);} } }
    return cnt==n; }
void rec(int placed, int E, int F, bool rowUsed0, bool colUsed0){
    nodes++;
    if(placed==n){
        if(!rowUsed0||!colUsed0) return;           // normal form: touches top row and left column
        if(!connectedLayout()) return;
        if(E<bestE){ bestE=E; sols.clear(); UB=E; }
        if(E==bestE && sols.size()<200000) sols.push_back(vector<int>(cellOf,cellOf+n));
        return; }
    // bound and choose the most constrained unplaced state
    int lb=E, pick=-1, pickKey=-1;
    for(int s=0;s<n;s++){ if(cellOf[s]>=0) continue;
        int mn=INT_MAX, cnt=0;
        for(int c=0;c<N;c++){ if(usedCell[c]||F+pf[s][c]>FCAP) continue; cnt++; mn=min(mn,pc[s][c]); }
        if(cnt==0) return;
        lb+=mn; int key=mn*1000+(100-cnt); if(key>pickKey){pickKey=key;pick=s;} }
    if(lb>UB) return;
    int s=pick; vector<pair<int,int>> cand;
    for(int c=0;c<N;c++){ if(usedCell[c]||F+pf[s][c]>FCAP) continue; cand.push_back({pc[s][c],c}); }
    sort(cand.begin(),cand.end());
    for(auto&pr:cand){ int c=pr.second; int e2=E+pc[s][c], f2=F+pf[s][c];
        if(lb-0+ (pc[s][c]- (pickKey/1000)) > UB) break;
        cellOf[s]=c; usedCell[c]=true;
        for(int t=0;t<n;t++){ if(cellOf[t]>=0) continue; for(int q=0;q<N;q++){ if(usedCell[q]) continue; pc[t][q]+=pairErr(t,s,q,c); pf[t][q]+=pairFlip(t,s,q,c);} }
        rec(placed+1,e2,f2,rowUsed0||c/C==0,colUsed0||c%C==0);
        for(int t=0;t<n;t++){ if(cellOf[t]>=0) continue; for(int q=0;q<N;q++){ if(usedCell[q]) continue; pc[t][q]-=pairErr(t,s,q,c); pf[t][q]-=pairFlip(t,s,q,c);} }
        cellOf[s]=-1; usedCell[c]=false; }
}
int main(int argc,char**argv){
    R=atoi(argv[1]); C=atoi(argv[2]); FCAP=atoi(argv[3]); UB=atoi(argv[4]); N=R*C;
    scanf("%d",&n);
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)scanf("%d",&adjm[i][j]);
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)scanf("%d",&ns[i][j]);
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)scanf("%d",&ew[i][j]);
    for(int i=0;i<n;i++)cellOf[i]=-1; bestE=INT_MAX;
    rec(0,0,0,false,false);
    printf("{\"R\":%d,\"C\":%d,\"fcap\":%d,\"best\":%d,\"count\":%zu,\"nodes\":%lld,\"solutions\":[",R,C,FCAP,bestE==INT_MAX?-1:bestE,sols.size(),nodes);
    for(size_t k=0;k<sols.size();k++){ printf("%s[",k?",":""); for(int i=0;i<n;i++)printf("%s%d",i?",":"",sols[k][i]); printf("]"); }
    printf("]}\n"); return 0; }
