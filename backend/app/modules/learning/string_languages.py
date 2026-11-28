"""Complete KMP, Z and verified rolling-hash implementations in five languages."""

from .dsa_foundations_content import programs

HELPERS = {
    "python": """def kmp(p,t):
    m,n=len(p),len(t)
    if not m:return list(range(n+1))
    pi=[0]*m
    for i in range(1,m):
        j=pi[i-1]
        while j and p[i]!=p[j]:j=pi[j-1]
        if p[i]==p[j]:j+=1
        pi[i]=j
    out=[];j=0
    for i,ch in enumerate(t):
        while j and ch!=p[j]:j=pi[j-1]
        if ch==p[j]:j+=1
        if j==m:out.append(i-m+1);j=pi[j-1]
    return out
def zsearch(p,t):
    if not p:return list(range(len(t)+1))
    s=p+'#'+t;z=[0]*len(s);left=right=0
    for i in range(1,len(s)):
        if i<right:z[i]=min(right-i,z[i-left])
        while i+z[i]<len(s) and s[z[i]]==s[i+z[i]]:z[i]+=1
        if i+z[i]>right:left,right=i,i+z[i]
    return [i-len(p)-1 for i in range(len(p)+1,len(s)) if z[i]>=len(p)]
def rabin(p,t):
    m,n=len(p),len(t)
    if not m:return list(range(n+1))
    if m>n:return []
    power=pow(31,m-1,101);ph=window=0
    for i in range(m):ph=(ph*31+ord(p[i])-96)%101;window=(window*31+ord(t[i])-96)%101
    out=[]
    for i in range(n-m+1):
        if window==ph and all(t[i+j]==p[j] for j in range(m)):out.append(i)
        if i+m<n:window=((window-(ord(t[i])-96)*power)*31+ord(t[i+m])-96)%101
    return out
def show(values):print(' '.join(map(str,values)) if values else '-1')
""",
    "c": """int empty_matches(int n,int*out){for(int i=0;i<=n;i++)out[i]=i;return n+1;}
int kmp(const char*p,const char*t,int*out){
 int m=(int)strlen(p),n=(int)strlen(t);if(!m)return empty_matches(n,out);
 int*pi=calloc((size_t)m,sizeof(int)),k=0,j=0;
 for(int i=1;i<m;i++){j=pi[i-1];while(j&&p[i]!=p[j])j=pi[j-1];if(p[i]==p[j])j++;pi[i]=j;}
 j=0;for(int i=0;i<n;i++){while(j&&t[i]!=p[j])j=pi[j-1];if(t[i]==p[j])j++;if(j==m){out[k++]=i-m+1;j=pi[j-1];}}
 free(pi);return k;
}
int zsearch(const char*p,const char*t,int*out){
 int m=(int)strlen(p),n=(int)strlen(t);if(!m)return empty_matches(n,out);int size=m+n+1;
 char*s=malloc((size_t)size+1);memcpy(s,p,(size_t)m);s[m]='#';memcpy(s+m+1,t,(size_t)n+1);
 int*z=calloc((size_t)size,sizeof(int)),l=0,r=0,k=0;
 for(int i=1;i<size;i++){if(i<r)z[i]=r-i<z[i-l]?r-i:z[i-l];while(i+z[i]<size&&s[z[i]]==s[i+z[i]])z[i]++;if(i+z[i]>r){l=i;r=i+z[i];}}
 for(int i=m+1;i<size;i++){if(z[i]>=m)out[k++]=i-m-1;}
 free(s);free(z);return k;
}
int rabin(const char*p,const char*t,int*out){
 int m=(int)strlen(p),n=(int)strlen(t);if(!m)return empty_matches(n,out);if(m>n)return 0;
 int power=1,ph=0,h=0,k=0;for(int i=1;i<m;i++)power=power*31%101;
 for(int i=0;i<m;i++){ph=(ph*31+p[i]-96)%101;h=(h*31+t[i]-96)%101;}
 for(int i=0;i<=n-m;i++){if(h==ph){int j=0;while(j<m&&p[j]==t[i+j])j++;if(j==m)out[k++]=i;}
 if(i+m<n){h=(h-(t[i]-96)*power)%101;if(h<0)h+=101;h=(h*31+t[i+m]-96)%101;}}
 return k;
}
void show(int*out,int k){if(!k)printf("-1");for(int i=0;i<k;i++)printf(i?" %d":"%d",out[i]);puts("");}
""",
    "cpp": """vector<int> empty_matches(int n){vector<int>a(n+1);for(int i=0;i<=n;i++)a[i]=i;return a;}
vector<int> kmp(const string&p,const string&t){
 int m=(int)p.size();if(!m)return empty_matches((int)t.size());vector<int>pi(m),out;int j=0;
 for(int i=1;i<m;i++){j=pi[i-1];while(j&&p[i]!=p[j])j=pi[j-1];if(p[i]==p[j])j++;pi[i]=j;}
 j=0;for(int i=0;i<(int)t.size();i++){while(j&&t[i]!=p[j])j=pi[j-1];if(t[i]==p[j])j++;if(j==m){out.push_back(i-m+1);j=pi[j-1];}}return out;
}
vector<int> zsearch(const string&p,const string&t){
 int m=(int)p.size();if(!m)return empty_matches((int)t.size());string s=p+'#'+t;int size=(int)s.size(),l=0,r=0;vector<int>z(size),out;
 for(int i=1;i<size;i++){if(i<r)z[i]=min(r-i,z[i-l]);while(i+z[i]<size&&s[z[i]]==s[i+z[i]])z[i]++;if(i+z[i]>r){l=i;r=i+z[i];}}
 for(int i=m+1;i<size;i++){if(z[i]>=m)out.push_back(i-m-1);}
 return out;
}
vector<int> rabin(const string&p,const string&t){
 int m=(int)p.size(),n=(int)t.size();if(!m)return empty_matches(n);vector<int>out;if(m>n)return out;
 int power=1,ph=0,h=0;for(int i=1;i<m;i++)power=power*31%101;
 for(int i=0;i<m;i++){ph=(ph*31+p[i]-96)%101;h=(h*31+t[i]-96)%101;}
 for(int i=0;i<=n-m;i++){if(h==ph){int j=0;while(j<m&&p[j]==t[i+j])j++;if(j==m)out.push_back(i);}
 if(i+m<n){h=(h-(t[i]-96)*power)%101;if(h<0)h+=101;h=(h*31+t[i+m]-96)%101;}}return out;
}
void show(const vector<int>&a){if(a.empty())cout<<-1;for(size_t i=0;i<a.size();i++){if(i)cout<<' ';cout<<a[i];}cout<<'\\n';}
""",
    "csharp": """static System.Collections.Generic.List<int> EmptyMatches(int n){var a=new System.Collections.Generic.List<int>();for(int i=0;i<=n;i++)a.Add(i);return a;}
static System.Collections.Generic.List<int> Kmp(string p,string t){
 int m=p.Length;if(m==0)return EmptyMatches(t.Length);int[]pi=new int[m];var output=new System.Collections.Generic.List<int>();int j=0;
 for(int i=1;i<m;i++){j=pi[i-1];while(j>0&&p[i]!=p[j])j=pi[j-1];if(p[i]==p[j])j++;pi[i]=j;}
 j=0;for(int i=0;i<t.Length;i++){while(j>0&&t[i]!=p[j])j=pi[j-1];if(t[i]==p[j])j++;if(j==m){output.Add(i-m+1);j=pi[j-1];}}return output;
}
static System.Collections.Generic.List<int> Zsearch(string p,string t){
 int m=p.Length;if(m==0)return EmptyMatches(t.Length);string s=p+"#"+t;int[]z=new int[s.Length];int l=0,r=0;var output=new System.Collections.Generic.List<int>();
 for(int i=1;i<s.Length;i++){if(i<r)z[i]=Math.Min(r-i,z[i-l]);while(i+z[i]<s.Length&&s[z[i]]==s[i+z[i]])z[i]++;if(i+z[i]>r){l=i;r=i+z[i];}}
 for(int i=m+1;i<s.Length;i++)if(z[i]>=m)output.Add(i-m-1);return output;
}
static System.Collections.Generic.List<int> Rabin(string p,string t){
 int m=p.Length,n=t.Length;if(m==0)return EmptyMatches(n);var output=new System.Collections.Generic.List<int>();if(m>n)return output;
 int power=1,ph=0,h=0;for(int i=1;i<m;i++)power=power*31%101;
 for(int i=0;i<m;i++){ph=(ph*31+p[i]-96)%101;h=(h*31+t[i]-96)%101;}
 for(int i=0;i<=n-m;i++){if(h==ph){int j=0;while(j<m&&p[j]==t[i+j])j++;if(j==m)output.Add(i);}
 if(i+m<n){h=(h-(t[i]-96)*power)%101;if(h<0)h+=101;h=(h*31+t[i+m]-96)%101;}}return output;
}
static void Show(System.Collections.Generic.List<int>a){Console.WriteLine(a.Count==0?"-1":string.Join(" ",a));}
""",
    "java": """static ArrayList<Integer> emptyMatches(int n){var a=new ArrayList<Integer>();for(int i=0;i<=n;i++)a.add(i);return a;}
static ArrayList<Integer> kmp(String p,String t){
 int m=p.length();if(m==0)return emptyMatches(t.length());int[]pi=new int[m];var out=new ArrayList<Integer>();int j=0;
 for(int i=1;i<m;i++){j=pi[i-1];while(j>0&&p.charAt(i)!=p.charAt(j))j=pi[j-1];if(p.charAt(i)==p.charAt(j))j++;pi[i]=j;}
 j=0;for(int i=0;i<t.length();i++){while(j>0&&t.charAt(i)!=p.charAt(j))j=pi[j-1];if(t.charAt(i)==p.charAt(j))j++;if(j==m){out.add(i-m+1);j=pi[j-1];}}return out;
}
static ArrayList<Integer> zsearch(String p,String t){
 int m=p.length();if(m==0)return emptyMatches(t.length());String s=p+"#"+t;int[]z=new int[s.length()];int l=0,r=0;var out=new ArrayList<Integer>();
 for(int i=1;i<s.length();i++){if(i<r)z[i]=Math.min(r-i,z[i-l]);while(i+z[i]<s.length()&&s.charAt(z[i])==s.charAt(i+z[i]))z[i]++;if(i+z[i]>r){l=i;r=i+z[i];}}
 for(int i=m+1;i<s.length();i++)if(z[i]>=m)out.add(i-m-1);return out;
}
static ArrayList<Integer> rabin(String p,String t){
 int m=p.length(),n=t.length();if(m==0)return emptyMatches(n);var out=new ArrayList<Integer>();if(m>n)return out;
 int power=1,ph=0,h=0;for(int i=1;i<m;i++)power=power*31%101;
 for(int i=0;i<m;i++){ph=(ph*31+p.charAt(i)-96)%101;h=(h*31+t.charAt(i)-96)%101;}
 for(int i=0;i<=n-m;i++){if(h==ph){int j=0;while(j<m&&p.charAt(j)==t.charAt(i+j))j++;if(j==m)out.add(i);}
 if(i+m<n){h=(h-(t.charAt(i)-96)*power)%101;if(h<0)h+=101;h=(h*31+t.charAt(i+m)-96)%101;}}return out;
}
static void show(ArrayList<Integer>a){StringJoiner out=new StringJoiner(" ");for(int x:a)out.add(Integer.toString(x));System.out.println(a.isEmpty()?"-1":out);}
""",
}


def comparison_helpers():
    """Expose the complete Z table for the companion's distinct output contract.

    Keep the already reviewed KMP program's unused companion helpers unchanged;
    this correction must not invalidate unrelated KMP study evidence.
    """
    edits = {
        "python": [
            ("def zsearch(p,t):", "def zsearch(p,t,table=False):"),
            ("if not p:return list(range(len(t)+1))", "if not p and not table:return list(range(len(t)+1))"),
            ("return [i-len(p)-1", "return z if table else [i-len(p)-1"),
        ],
        "c": [
            (
                "int zsearch(const char*p,const char*t,int*out)",
                "int zsearch(const char*p,const char*t,int*out,int table)",
            ),
            ("if(!m)return empty_matches(n,out);int size", "if(!m&&!table)return empty_matches(n,out);int size"),
            (
                "for(int i=m+1;i<size;i++){if(z[i]>=m)out[k++]=i-m-1;}",
                "if(table){for(int i=0;i<size;i++)out[k++]=z[i];}\n else{for(int i=m+1;i<size;i++){if(z[i]>=m)out[k++]=i-m-1;}}",
            ),
        ],
        "cpp": [
            (
                "vector<int> zsearch(const string&p,const string&t)",
                "vector<int> zsearch(const string&p,const string&t,bool table=false)",
            ),
            (
                "if(!m)return empty_matches((int)t.size());string s",
                "if(!m&&!table)return empty_matches((int)t.size());string s",
            ),
            ("return out;\n}\nvector<int> rabin", "return table?z:out;\n}\nvector<int> rabin"),
        ],
        "csharp": [
            ("Zsearch(string p,string t)", "Zsearch(string p,string t,bool table=false)"),
            (
                "if(m==0)return EmptyMatches(t.Length);string s",
                "if(m==0&&!table)return EmptyMatches(t.Length);string s",
            ),
            (
                "if(z[i]>=m)output.Add(i-m-1);return output;",
                "if(z[i]>=m)output.Add(i-m-1);return table?z.ToList():output;",
            ),
        ],
        "java": [
            ("zsearch(String p,String t)", "zsearch(String p,String t,boolean table)"),
            (
                "if(m==0)return emptyMatches(t.length());String s",
                "if(m==0&&!table)return emptyMatches(t.length());String s",
            ),
            (
                "if(z[i]>=m)out.add(i-m-1);return out;",
                "if(z[i]>=m)out.add(i-m-1);if(table){out.clear();for(int value:z)out.add(value);}return out;",
            ),
        ],
    }
    result = dict(HELPERS)
    for language, replacements in edits.items():
        for old, new in replacements:
            assert old in result[language], (language, old)
            result[language] = result[language].replace(old, new)
    return result


def implementations(compare=False):
    py = "p=input();t=input()\n" + ("show(zsearch(p,t,True));show(rabin(p,t))" if compare else "show(kmp(p,t))")
    c = (
        """char *p=NULL,*t=NULL;size_t pc=0,tc=0;
if(getline(&p,&pc,stdin)<0||getline(&t,&tc,stdin)<0){free(p);free(t);return 1;}
p[strcspn(p,"\\n")]=0;t[strcspn(t,"\\n")]=0;
int*out=malloc((strlen(t)+1)*sizeof(int));if(!out){free(p);free(t);return 1;}
"""
        + (
            "int k=zsearch(p,t,out,1);show(out,k);k=rabin(p,t,out);show(out,k);"
            if compare
            else "int k=kmp(p,t,out);show(out,k);"
        )
        + "free(out);free(p);free(t);"
    )
    cpp = "string p,t;getline(cin,p);getline(cin,t);" + (
        "show(zsearch(p,t,true));show(rabin(p,t));" if compare else "show(kmp(p,t));"
    )
    cs = "string p=Console.ReadLine()!,t=Console.ReadLine()!;" + (
        "Show(Zsearch(p,t,true));Show(Rabin(p,t));" if compare else "Show(Kmp(p,t));"
    )
    java = "String p=in.nextLine(),t=in.nextLine();" + (
        "show(zsearch(p,t,true));show(rabin(p,t));" if compare else "show(kmp(p,t));"
    )
    if compare:
        c = c.replace("(strlen(t)+1)*sizeof(int)", "(strlen(p)+strlen(t)+1)*sizeof(int)")
    code = programs(py, c, cpp, cs, java, comparison_helpers() if compare else HELPERS)
    code["c"] = "#define _POSIX_C_SOURCE 200809L\n" + code["c"].replace(
        "#include <stdio.h>", "#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>"
    )
    code["cpp"] = code["cpp"].replace(
        "#include <iostream>", "#include <iostream>\n#include <string>\n#include <vector>"
    )
    return code
