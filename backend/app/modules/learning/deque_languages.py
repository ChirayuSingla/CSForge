"""A counted bounded deque with four independent endpoint operations."""

from .dsa_foundations_content import programs


def deque_programs():
    return programs(
        """import sys
data=iter(sys.stdin.read().split())
capacity=int(next(data));q=int(next(data))
ring=[0]*capacity
head=0;size=0
for _ in range(q):
    operation=next(data)
    if operation in ('L','R'):
        value=int(next(data))
        if size==capacity:
            print('FULL')
            continue
        if operation=='L':
            head=(head+capacity-1)%capacity
            ring[head]=value
        else:
            ring[(head+size)%capacity]=value
        size+=1
        print('OK')
    elif size==0:
        print('EMPTY')
    elif operation=='F':
        print(ring[head])
        head=(head+1)%capacity
        size-=1
    else:
        print(ring[(head+size-1)%capacity])
        size-=1""",
        """int capacity,q;scanf("%d%d",&capacity,&q);int ring[20],head=0,size=0;
for(int i=0;i<q;i++){char operation;scanf(" %c",&operation);
 if(operation=='L'||operation=='R'){int value;scanf("%d",&value);
  if(size==capacity){puts("FULL");continue;}
  if(operation=='L'){head=(head+capacity-1)%capacity;ring[head]=value;}
  else ring[(head+size)%capacity]=value;
  size++;puts("OK");
 }else if(!size)puts("EMPTY");
 else if(operation=='F'){printf("%d\\n",ring[head]);head=(head+1)%capacity;size--;}
 else {printf("%d\\n",ring[(head+size-1)%capacity]);size--;}
}""",
        """int capacity,q;cin>>capacity>>q;vector<int> ring(capacity);int head=0,size=0;
for(int i=0;i<q;i++){char operation;cin>>operation;
 if(operation=='L'||operation=='R'){int value;cin>>value;
  if(size==capacity){cout<<"FULL\\n";continue;}
  if(operation=='L'){head=(head+capacity-1)%capacity;ring[head]=value;}
  else ring[(head+size)%capacity]=value;
  size++;cout<<"OK\\n";
 }else if(!size)cout<<"EMPTY\\n";
 else if(operation=='F'){cout<<ring[head]<<'\\n';head=(head+1)%capacity;size--;}
 else {cout<<ring[(head+size-1)%capacity]<<'\\n';size--;}
}""",
        """string[] data=Console.In.ReadToEnd().Split((char[]?)null,StringSplitOptions.RemoveEmptyEntries);
int capacity=int.Parse(data[0]),q=int.Parse(data[1]),pos=2,head=0,size=0;int[] ring=new int[capacity];
for(int i=0;i<q;i++){string operation=data[pos++];
 if(operation=="L"||operation=="R"){int value=int.Parse(data[pos++]);
  if(size==capacity){Console.WriteLine("FULL");continue;}
  if(operation=="L"){head=(head+capacity-1)%capacity;ring[head]=value;}
  else ring[(head+size)%capacity]=value;
  size++;Console.WriteLine("OK");
 }else if(size==0)Console.WriteLine("EMPTY");
 else if(operation=="F"){Console.WriteLine(ring[head]);head=(head+1)%capacity;size--;}
 else {Console.WriteLine(ring[(head+size-1)%capacity]);size--;}
}""",
        """int capacity=in.nextInt(),q=in.nextInt(),head=0,size=0;int[] ring=new int[capacity];
for(int i=0;i<q;i++){String operation=in.next();
 if(operation.equals("L")||operation.equals("R")){int value=in.nextInt();
  if(size==capacity){System.out.println("FULL");continue;}
  if(operation.equals("L")){head=(head+capacity-1)%capacity;ring[head]=value;}
  else ring[(head+size)%capacity]=value;
  size++;System.out.println("OK");
 }else if(size==0)System.out.println("EMPTY");
 else if(operation.equals("F")){System.out.println(ring[head]);head=(head+1)%capacity;size--;}
 else {System.out.println(ring[(head+size-1)%capacity]);size--;}
}""",
        helpers={"cpp": "#include <vector>"},
    )


def faulty_deques():
    return {lang: code.replace("head+capacity-1", "head+1") for lang, code in deque_programs().items()}
