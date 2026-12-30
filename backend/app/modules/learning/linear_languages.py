"""Five-language node rewiring, duplicate-safe minimum stacks and counted rings."""

from .dsa_foundations_content import programs


def linked_programs():
    return programs(
        """import sys
class Node:
    def __init__(self,value=0):
        self.value=value
        self.next=None
data=list(map(int,sys.stdin.read().split()))
n,k=data[:2]
dummy=Node()
tail=dummy
for value in data[2:2+n]:
    tail.next=Node(value)
    tail=tail.next
before=dummy
while True:
    end=before
    for _ in range(k):
        end=end.next
        if end is None:
            break
    if end is None:
        break
    after=end.next
    current=before.next
    first=current
    previous=after
    while current is not after:
        following=current.next
        current.next=previous
        previous=current
        current=following
    before.next=end
    before=first
answer=[]
node=dummy.next
while node is not None:
    answer.append(str(node.value))
    node=node.next
print(' '.join(answer) if answer else 'EMPTY')""",
        """int n,k; if(scanf("%d%d",&n,&k)!=2)return 0;
Node *pool=n?malloc((size_t)n*sizeof(Node)):NULL;
if(n && !pool)return 1;
Node dummy={0,NULL}; Node *tail=&dummy;
for(int i=0;i<n;i++){scanf("%d",&pool[i].value);pool[i].next=NULL;tail->next=&pool[i];tail=&pool[i];}
Node *before=&dummy;
while(1){
 Node *end=before;
 for(int j=0;j<k;j++){end=end->next;if(!end)break;}
 if(!end)break;
 Node *after=end->next,*current=before->next,*first=current,*previous=after;
 while(current!=after){Node *following=current->next;current->next=previous;previous=current;current=following;}
 before->next=end;before=first;
}
if(!dummy.next)puts("EMPTY");
else {int first=1;for(Node *p=dummy.next;p;p=p->next){printf("%s%d",first?"":" ",p->value);first=0;}puts("");}
free(pool);""",
        """int n,k;cin>>n>>k;vector<Node> pool(n);Node dummy;Node *tail=&dummy;
for(int i=0;i<n;i++){cin>>pool[i].value;tail->next=&pool[i];tail=&pool[i];}
Node *before=&dummy;
while(true){
 Node *end=before;
 for(int j=0;j<k;j++){end=end->next;if(!end)break;}
 if(!end)break;
 Node *after=end->next,*current=before->next,*first=current,*previous=after;
 while(current!=after){Node *following=current->next;current->next=previous;previous=current;current=following;}
 before->next=end;before=first;
}
if(!dummy.next)cout<<"EMPTY";
else {bool first=true;for(Node *p=dummy.next;p;p=p->next){if(!first)cout<<' ';cout<<p->value;first=false;}}
cout<<'\\n';""",
        """int[] data=Console.In.ReadToEnd().Split((char[])null,StringSplitOptions.RemoveEmptyEntries).Select(int.Parse).ToArray();
int n=data[0],k=data[1];Node dummy=new Node(0),tail=dummy;
for(int i=0;i<n;i++){tail.Next=new Node(data[i+2]);tail=tail.Next;}
Node before=dummy;
while(true){
 Node end=before;
 for(int j=0;j<k;j++){end=end.Next;if(end==null)break;}
 if(end==null)break;
 Node after=end.Next,current=before.Next,first=current,previous=after;
 while(current!=after){Node following=current.Next;current.Next=previous;previous=current;current=following;}
 before.Next=end;before=first;
}
var answer=new System.Collections.Generic.List<int>();
for(Node p=dummy.Next;p!=null;p=p.Next)answer.Add(p.Value);
Console.WriteLine(answer.Count==0?"EMPTY":string.Join(" ",answer));""",
        """int n=in.nextInt(),k=in.nextInt();Node dummy=new Node(0),tail=dummy;
for(int i=0;i<n;i++){tail.next=new Node(in.nextInt());tail=tail.next;}
Node before=dummy;
while(true){
 Node end=before;
 for(int j=0;j<k;j++){end=end.next;if(end==null)break;}
 if(end==null)break;
 Node after=end.next,current=before.next,first=current,previous=after;
 while(current!=after){Node following=current.next;current.next=previous;previous=current;current=following;}
 before.next=end;before=first;
}
StringBuilder out=new StringBuilder();
for(Node p=dummy.next;p!=null;p=p.next){if(out.length()>0)out.append(' ');out.append(p.value);}
System.out.println(out.length()==0?"EMPTY":out.toString());""",
        helpers={
            "c": "#include <stdlib.h>\ntypedef struct Node { int value; struct Node *next; } Node;",
            "cpp": "#include <vector>\nstruct Node {int value=0;Node *next=nullptr;};",
            "csharp": "class Node {public int Value;public Node Next;public Node(int value){Value=value;}}",
            "java": "static class Node {int value;Node next;Node(int v){value=v;}}",
        },
    )


def stack_programs():
    return programs(
        """import sys
tokens=iter(sys.stdin.read().split())
q=int(next(tokens))
values=[]
minimum=[]
for _ in range(q):
    op=next(tokens)
    if op=='P':
        value=int(next(tokens))
        values.append(value)
        if not minimum or value<=minimum[-1]:
            minimum.append(value)
    elif op=='O':
        if not values:
            print('EMPTY')
        else:
            value=values.pop()
            if value==minimum[-1]:
                minimum.pop()
            print(value)
    else:
        print(minimum[-1] if minimum else 'EMPTY')""",
        """int q;scanf("%d",&q);int values[201],minimum[201],size=0,mins=0;
for(int i=0;i<q;i++){char op;scanf(" %c",&op);
 if(op=='P'){int value;scanf("%d",&value);values[size++]=value;if(!mins || value<=minimum[mins-1])minimum[mins++]=value;}
 else if(op=='O'){if(!size)puts("EMPTY");else {int value=values[--size];if(value==minimum[mins-1])mins--;printf("%d\\n",value);}}
 else {if(!mins)puts("EMPTY");else printf("%d\\n",minimum[mins-1]);}
}""",
        """int q;cin>>q;vector<int> values,minimum;
for(int i=0;i<q;i++){char op;cin>>op;
 if(op=='P'){int value;cin>>value;values.push_back(value);if(minimum.empty() || value<=minimum.back())minimum.push_back(value);}
 else if(op=='O'){if(values.empty())cout<<"EMPTY\\n";else {int value=values.back();values.pop_back();if(value==minimum.back())minimum.pop_back();cout<<value<<'\\n';}}
 else {if(minimum.empty())cout<<"EMPTY\\n";else cout<<minimum.back()<<'\\n';}
}""",
        """string[] data=Console.In.ReadToEnd().Split((char[])null,StringSplitOptions.RemoveEmptyEntries);int q=int.Parse(data[0]),pos=1;
var values=new System.Collections.Generic.List<int>();var minimum=new System.Collections.Generic.List<int>();
for(int i=0;i<q;i++){string op=data[pos++];
 if(op=="P"){int value=int.Parse(data[pos++]);values.Add(value);if(minimum.Count==0 || value<=minimum[minimum.Count-1])minimum.Add(value);}
 else if(op=="O"){if(values.Count==0)Console.WriteLine("EMPTY");else {int value=values[values.Count-1];values.RemoveAt(values.Count-1);if(value==minimum[minimum.Count-1])minimum.RemoveAt(minimum.Count-1);Console.WriteLine(value);}}
 else {if(minimum.Count==0)Console.WriteLine("EMPTY");else Console.WriteLine(minimum[minimum.Count-1]);}
}""",
        """int q=in.nextInt();ArrayList<Integer> values=new ArrayList<>(),minimum=new ArrayList<>();
for(int i=0;i<q;i++){String op=in.next();
 if(op.equals("P")){int value=in.nextInt();values.add(value);if(minimum.isEmpty() || value<=minimum.get(minimum.size()-1))minimum.add(value);}
 else if(op.equals("O")){if(values.isEmpty())System.out.println("EMPTY");else {int value=values.remove(values.size()-1);if(value==minimum.get(minimum.size()-1))minimum.remove(minimum.size()-1);System.out.println(value);}}
 else {if(minimum.isEmpty())System.out.println("EMPTY");else System.out.println(minimum.get(minimum.size()-1));}
}""",
        helpers={"cpp": "#include <vector>"},
    )


def faulty_stacks():
    replacements = {
        "python": ("value<=minimum[-1]", "value<minimum[-1]"),
        "c": ("value<=minimum[mins-1]", "value<minimum[mins-1]"),
        "cpp": ("value<=minimum.back()", "value<minimum.back()"),
        "csharp": ("value<=minimum[minimum.Count-1]", "value<minimum[minimum.Count-1]"),
        "java": ("value<=minimum.get(minimum.size()-1)", "value<minimum.get(minimum.size()-1)"),
    }
    return {lang: code.replace(*replacements[lang]) for lang, code in stack_programs().items()}


def queue_programs():
    return programs(
        """import sys
tokens=iter(sys.stdin.read().split())
capacity=int(next(tokens));q=int(next(tokens))
ring=[0]*capacity
head=0;size=0
for _ in range(q):
    op=next(tokens)
    if op=='A':
        value=int(next(tokens))
        if size==capacity:
            print('FULL')
        else:
            ring[(head+size)%capacity]=value
            size+=1
            print('OK')
    elif not size:
        print('EMPTY')
    else:
        print(ring[head])
        if op=='D':
            head=(head+1)%capacity
            size-=1""",
        """int capacity,q;scanf("%d%d",&capacity,&q);int ring[20],head=0,size=0;
for(int i=0;i<q;i++){char op;scanf(" %c",&op);
 if(op=='A'){int value;scanf("%d",&value);if(size==capacity)puts("FULL");else {ring[(head+size)%capacity]=value;size++;puts("OK");}}
 else if(!size)puts("EMPTY");
 else {printf("%d\\n",ring[head]);if(op=='D'){head=(head+1)%capacity;size--;}}
}""",
        """int capacity,q;cin>>capacity>>q;vector<int> ring(capacity);int head=0,size=0;
for(int i=0;i<q;i++){char op;cin>>op;
 if(op=='A'){int value;cin>>value;if(size==capacity)cout<<"FULL\\n";else {ring[(head+size)%capacity]=value;size++;cout<<"OK\\n";}}
 else if(!size)cout<<"EMPTY\\n";
 else {cout<<ring[head]<<'\\n';if(op=='D'){head=(head+1)%capacity;size--;}}
}""",
        """string[] data=Console.In.ReadToEnd().Split((char[])null,StringSplitOptions.RemoveEmptyEntries);int capacity=int.Parse(data[0]),q=int.Parse(data[1]),pos=2;
int[] ring=new int[capacity];int head=0,size=0;
for(int i=0;i<q;i++){string op=data[pos++];
 if(op=="A"){int value=int.Parse(data[pos++]);if(size==capacity)Console.WriteLine("FULL");else {ring[(head+size)%capacity]=value;size++;Console.WriteLine("OK");}}
 else if(size==0)Console.WriteLine("EMPTY");
 else {Console.WriteLine(ring[head]);if(op=="D"){head=(head+1)%capacity;size--;}}
}""",
        """int capacity=in.nextInt(),q=in.nextInt();int[] ring=new int[capacity];int head=0,size=0;
for(int i=0;i<q;i++){String op=in.next();
 if(op.equals("A")){int value=in.nextInt();if(size==capacity)System.out.println("FULL");else {ring[(head+size)%capacity]=value;size++;System.out.println("OK");}}
 else if(size==0)System.out.println("EMPTY");
 else {System.out.println(ring[head]);if(op.equals("D")){head=(head+1)%capacity;size--;}}
}""",
        helpers={"cpp": "#include <vector>"},
    )


def faulty_queues():
    return {lang: code.replace("size==capacity", "size==capacity-1") for lang, code in queue_programs().items()}
