"""Five runnable versions of the offline rectangle ledger."""

from .dsa_foundations_content import programs


def rectangle_programs():
    return programs(
        """rows, cols, updates, queries = map(int, input().split())
d = [[0]*(cols+1) for _ in range(rows+1)]
for _ in range(updates):
    a,b,c,e,x = map(int,input().split())
    d[a][b] += x; d[c][b] -= x
    d[a][e] -= x; d[c][e] += x
p = [[0]*(cols+1) for _ in range(rows+1)]
for r in range(rows):
    for c in range(cols):
        if r: d[r][c] += d[r-1][c]
        if c: d[r][c] += d[r][c-1]
        if r and c: d[r][c] -= d[r-1][c-1]
        p[r+1][c+1] = d[r][c] + p[r][c+1] + p[r+1][c] - p[r][c]
for _ in range(queries):
    a,b,c,e = map(int,input().split())
    print(p[c][e]-p[a][e]-p[c][b]+p[a][b])
""",
        """int rows,cols,updates,queries;
if(scanf("%d%d%d%d",&rows,&cols,&updates,&queries)!=4)return 1;
int w=cols+1;size_t cells=(size_t)(rows+1)*w;
long long*d=calloc(cells,sizeof(long long)),*p=calloc(cells,sizeof(long long));
if(!d||!p){free(d);free(p);return 1;}
for(int i=0;i<updates;i++){
 int a,b,c,e;long long x;scanf("%d%d%d%d%lld",&a,&b,&c,&e,&x);
 CELL(d,a,b,w)+=x;CELL(d,c,b,w)-=x;CELL(d,a,e,w)-=x;CELL(d,c,e,w)+=x;
}
for(int r=0;r<rows;r++)for(int c=0;c<cols;c++){
 if(r)CELL(d,r,c,w)+=CELL(d,r-1,c,w);
 if(c)CELL(d,r,c,w)+=CELL(d,r,c-1,w);
 if(r&&c)CELL(d,r,c,w)-=CELL(d,r-1,c-1,w);
 CELL(p,r+1,c+1,w)=CELL(d,r,c,w)+CELL(p,r,c+1,w)+CELL(p,r+1,c,w)-CELL(p,r,c,w);
}
for(int i=0;i<queries;i++){
 int a,b,c,e;scanf("%d%d%d%d",&a,&b,&c,&e);
 printf("%lld\\n",CELL(p,c,e,w)-CELL(p,a,e,w)-CELL(p,c,b,w)+CELL(p,a,b,w));
}
free(d);free(p);""",
        """int rows,cols,updates,queries;cin>>rows>>cols>>updates>>queries;
vector<vector<long long>> d(rows+1,vector<long long>(cols+1)),p=d;
for(int i=0;i<updates;i++){
 int a,b,c,e;long long x;cin>>a>>b>>c>>e>>x;
 d[a][b]+=x;d[c][b]-=x;d[a][e]-=x;d[c][e]+=x;
}
for(int r=0;r<rows;r++)for(int c=0;c<cols;c++){
 if(r)d[r][c]+=d[r-1][c];
 if(c)d[r][c]+=d[r][c-1];
 if(r&&c)d[r][c]-=d[r-1][c-1];
 p[r+1][c+1]=d[r][c]+p[r][c+1]+p[r+1][c]-p[r][c];
}
for(int i=0;i<queries;i++){
 int a,b,c,e;cin>>a>>b>>c>>e;
 cout<<p[c][e]-p[a][e]-p[c][b]+p[a][b]<<'\\n';
}""",
        """int[] h=Numbers();int rows=h[0],cols=h[1],updates=h[2],queries=h[3];
long[,] d=new long[rows+1,cols+1],p=new long[rows+1,cols+1];
for(int i=0;i<updates;i++){
 int[] f=Numbers();int a=f[0],b=f[1],c=f[2],e=f[3],x=f[4];
 d[a,b]+=x;d[c,b]-=x;d[a,e]-=x;d[c,e]+=x;
}
for(int r=0;r<rows;r++)for(int c=0;c<cols;c++){
 if(r>0)d[r,c]+=d[r-1,c];
 if(c>0)d[r,c]+=d[r,c-1];
 if(r>0&&c>0)d[r,c]-=d[r-1,c-1];
 p[r+1,c+1]=d[r,c]+p[r,c+1]+p[r+1,c]-p[r,c];
}
for(int i=0;i<queries;i++){
 int[] f=Numbers();int a=f[0],b=f[1],c=f[2],e=f[3];
 Console.WriteLine(p[c,e]-p[a,e]-p[c,b]+p[a,b]);
}""",
        """int rows=in.nextInt(),cols=in.nextInt(),updates=in.nextInt(),queries=in.nextInt();
long[][] d=new long[rows+1][cols+1],p=new long[rows+1][cols+1];
for(int i=0;i<updates;i++){
 int a=in.nextInt(),b=in.nextInt(),c=in.nextInt(),e=in.nextInt();long x=in.nextLong();
 d[a][b]+=x;d[c][b]-=x;d[a][e]-=x;d[c][e]+=x;
}
for(int r=0;r<rows;r++)for(int c=0;c<cols;c++){
 if(r>0)d[r][c]+=d[r-1][c];
 if(c>0)d[r][c]+=d[r][c-1];
 if(r>0&&c>0)d[r][c]-=d[r-1][c-1];
 p[r+1][c+1]=d[r][c]+p[r][c+1]+p[r+1][c]-p[r][c];
}
for(int i=0;i<queries;i++){
 int a=in.nextInt(),b=in.nextInt(),c=in.nextInt(),e=in.nextInt();
 System.out.println(p[c][e]-p[a][e]-p[c][b]+p[a][b]);
}""",
        helpers={
            "c": "#include <stdlib.h>\n#define CELL(a,r,c,w) ((a)[(r)*(w)+(c)])\n",
            "cpp": "#include <vector>\n",
            "csharp": "static int[] Numbers()=>Console.ReadLine()!.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries).Select(int.Parse).ToArray();\n",
        },
    )
