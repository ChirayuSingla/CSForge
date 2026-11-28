"""Five-language implementations of probing and dense window counts."""

from .dsa_foundations_content import programs


def probing_programs():
    return programs(
        """capacity, commands = map(int, input().split())
state, keys, values = [0]*capacity, [0]*capacity, [0]*capacity
for _ in range(commands):
    fields = input().split()
    op, key = fields[0], int(fields[1])
    tomb = empty = found = -1
    for probe in range(1, capacity+1):
        slot = (key + probe - 1) % capacity
        if state[slot] == 0:
            empty = slot
            break
        if state[slot] == 2:
            if tomb < 0: tomb = slot
        elif keys[slot] == key:
            found = slot
            break
    if op == 'S':
        slot = found if found >= 0 else tomb if tomb >= 0 else empty
        if slot < 0:
            print('full', probe)
        else:
            state[slot], keys[slot], values[slot] = 1, key, int(fields[2])
            print('set', probe)
    elif found < 0:
        print('missing', probe)
    elif op == 'D':
        state[found] = 2
        print('deleted', probe)
    else:
        print(values[found], probe)
""",
        """int m,q;
if(scanf("%d%d",&m,&q)!=2)return 1;
int *state=calloc((size_t)m,sizeof(int)),*keys=malloc((size_t)m*sizeof(int)),*values=malloc((size_t)m*sizeof(int));
if(!state||!keys||!values){free(state);free(keys);free(values);return 1;}
for(int command=0;command<q;command++){
 char op;int key,value=0;scanf(" %c%d",&op,&key);if(op=='S')scanf("%d",&value);
 int first=(key%m+m)%m,tomb=-1,empty=-1,found=-1,steps=0;
 for(int offset=0;offset<m;offset++){
  int i=(first+offset)%m;steps++;
  if(!state[i]){empty=i;break;}
  if(state[i]==2){if(tomb<0)tomb=i;}
  else if(keys[i]==key){found=i;break;}
 }
 if(op=='S'){
  int i=found>=0?found:tomb>=0?tomb:empty;
  if(i<0)printf("full %d\\n",steps);
  else{state[i]=1;keys[i]=key;values[i]=value;printf("set %d\\n",steps);}
 }else if(found<0)printf("missing %d\\n",steps);
 else if(op=='D'){state[found]=2;printf("deleted %d\\n",steps);}
 else printf("%d %d\\n",values[found],steps);
}
free(state);free(keys);free(values);""",
        """int m,q;cin>>m>>q;
vector<int>state(m),keys(m),values(m);
for(int command=0;command<q;command++){
 char op;int key,value=0;cin>>op>>key;if(op=='S')cin>>value;
 int first=(key%m+m)%m,tomb=-1,empty=-1,found=-1,steps=0;
 for(int offset=0;offset<m;offset++){
  int i=(first+offset)%m;steps++;
  if(!state[i]){empty=i;break;}
  if(state[i]==2){if(tomb<0)tomb=i;}
  else if(keys[i]==key){found=i;break;}
 }
 if(op=='S'){
  int i=found>=0?found:tomb>=0?tomb:empty;
  if(i<0)cout<<"full "<<steps<<'\\n';
  else{state[i]=1;keys[i]=key;values[i]=value;cout<<"set "<<steps<<'\\n';}
 }else if(found<0)cout<<"missing "<<steps<<'\\n';
 else if(op=='D'){state[found]=2;cout<<"deleted "<<steps<<'\\n';}
 else cout<<values[found]<<' '<<steps<<'\\n';
}""",
        """string[] header=Console.ReadLine()!.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries);
int m=int.Parse(header[0]),q=int.Parse(header[1]);
int[] state=new int[m],keys=new int[m],values=new int[m];
for(int command=0;command<q;command++){
 string[] f=Console.ReadLine()!.Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries);
 char op=f[0][0];int key=int.Parse(f[1]);
 int first=(key%m+m)%m,tomb=-1,empty=-1,found=-1,steps=0;
 for(int offset=0;offset<m;offset++){
  int i=(first+offset)%m;steps++;
  if(state[i]==0){empty=i;break;}
  if(state[i]==2){if(tomb<0)tomb=i;}
  else if(keys[i]==key){found=i;break;}
 }
 if(op=='S'){
  int i=found>=0?found:tomb>=0?tomb:empty;
  if(i<0)Console.WriteLine($"full {steps}");
  else{state[i]=1;keys[i]=key;values[i]=int.Parse(f[2]);Console.WriteLine($"set {steps}");}
 }else if(found<0)Console.WriteLine($"missing {steps}");
 else if(op=='D'){state[found]=2;Console.WriteLine($"deleted {steps}");}
 else Console.WriteLine($"{values[found]} {steps}");
}""",
        """int m=in.nextInt(),q=in.nextInt();
int[] state=new int[m],keys=new int[m],values=new int[m];
for(int command=0;command<q;command++){
 char op=in.next().charAt(0);int key=in.nextInt(),value=op=='S'?in.nextInt():0;
 int first=Math.floorMod(key,m),tomb=-1,empty=-1,found=-1,steps=0;
 for(int offset=0;offset<m;offset++){
  int i=(first+offset)%m;steps++;
  if(state[i]==0){empty=i;break;}
  if(state[i]==2){if(tomb<0)tomb=i;}
  else if(keys[i]==key){found=i;break;}
 }
 if(op=='S'){
  int i=found>=0?found:tomb>=0?tomb:empty;
  if(i<0)System.out.println("full "+steps);
  else{state[i]=1;keys[i]=key;values[i]=value;System.out.println("set "+steps);}
 }else if(found<0)System.out.println("missing "+steps);
 else if(op=='D'){state[found]=2;System.out.println("deleted "+steps);}
 else System.out.println(values[found]+" "+steps);
}""",
        helpers={"c": "#include <stdlib.h>\n", "cpp": "#include <vector>\n"},
    )


def window_programs():
    code = programs(
        """width, text = int(input()), input().removesuffix("\\r")
if not text:
    print(-1)
else:
    counts, distinct, output = [0]*26, 0, []
    for right, char in enumerate(text):
        key = ord(char)-97
        counts[key] += 1
        if counts[key] == 1: distinct += 1
        if right >= width:
            key = ord(text[right-width])-97
            counts[key] -= 1
            if counts[key] == 0: distinct -= 1
        if right+1 >= width:
            output.append(f'{max(counts)}:{distinct}')
    print(' '.join(output))
""",
        """char *head=NULL,*text=NULL;size_t a=0,b=0;
if(getline(&head,&a,stdin)<0||getline(&text,&b,stdin)<0){free(head);free(text);return 1;}
int w=atoi(head),n=(int)strcspn(text,"\\r\\n"),count[26]={0},distinct=0;
if(!n)puts("-1");
else{
 for(int i=0;i<n;i++){
  if(++count[text[i]-'a']==1)distinct++;
  if(i>=w&&--count[text[i-w]-'a']==0)distinct--;
  if(i+1>=w){
   int top=0;for(int j=0;j<26;j++){if(count[j]>top)top=count[j];}
   if(i+1>w)putchar(' ');
   printf("%d:%d",top,distinct);
  }
 }
 puts("");
}
free(head);free(text);""",
        """string header,text;getline(cin,header);getline(cin,text);
if(!text.empty()&&text.back()=='\\r')text.pop_back();
int w=stoi(header),count[26]={0},distinct=0;
if(text.empty())cout<<-1;
else for(int i=0;i<(int)text.size();i++){
 if(++count[text[i]-'a']==1)distinct++;
 if(i>=w&&--count[text[i-w]-'a']==0)distinct--;
 if(i+1>=w){
  if(i+1>w)cout<<' ';
  cout<<*max_element(count,count+26)<<':'<<distinct;
 }
}
cout<<'\\n';""",
        """int w=int.Parse(Console.ReadLine()!);string text=Console.ReadLine()!;
int[] count=new int[26];int distinct=0;var output=new System.Collections.Generic.List<string>();
for(int i=0;i<text.Length;i++){
 if(++count[text[i]-'a']==1)distinct++;
 if(i>=w&&--count[text[i-w]-'a']==0)distinct--;
 if(i+1>=w)output.Add($"{count.Max()}:{distinct}");
}
Console.WriteLine(text.Length==0?"-1":string.Join(" ",output));""",
        """int w=Integer.parseInt(in.nextLine().trim());String text=in.nextLine();
int[] count=new int[26];int distinct=0;StringJoiner output=new StringJoiner(" ");
for(int i=0;i<text.length();i++){
 if(++count[text.charAt(i)-'a']==1)distinct++;
 if(i>=w&&--count[text.charAt(i-w)-'a']==0)distinct--;
 if(i+1>=w){
  int top=0;for(int f:count)top=Math.max(top,f);
  output.add(top+":"+distinct);
 }
}
System.out.println(text.isEmpty()?"-1":output);""",
        helpers={"c": "#include <stdlib.h>\n#include <string.h>\n", "cpp": "#include <string>\n"},
    )
    code["c"] = "#define _POSIX_C_SOURCE 200809L\n" + code["c"]
    return code
