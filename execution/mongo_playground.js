// Trusted MongoDB shell adapter. User input is parsed as EJSON data, never eval'd.
const payload=EJSON.parse(require('fs').readFileSync(0,'utf8'));
try {
  try { rs.initiate({_id:'csforge',members:[{_id:0,host:'127.0.0.1:27017'}]}); } catch (_) {}
  for(let i=0;i<150&&!db.hello().isWritablePrimary;i++)sleep(100);
  if(!db.hello().isWritablePrimary)throw new Error('Local replica set did not become ready.');
  const database=db.getSiblingDB('csforge_practice');
  const seed={
    learners:[{_id:1,name:'Ada',track:'DSA',skills:['arrays','search']},{_id:2,name:'Lin',track:'DBMS',skills:['sql']},{_id:3,name:'Sam',track:'DSA',skills:['arrays','graphs']},{_id:4,name:'Mira',track:'ML',skills:['models']}],
    attempts:[{_id:1,learner_id:1,topic:'arrays',score:90,minutes:20},{_id:2,learner_id:1,topic:'binary-search',score:60,minutes:35},{_id:3,learner_id:2,topic:'sql',score:95,minutes:25},{_id:4,learner_id:3,topic:'arrays',score:70,minutes:30},{_id:5,learner_id:3,topic:'graphs',score:85,minutes:40},{_id:6,learner_id:4,topic:'models',score:80,minutes:45}]
  };
  const state=payload.snapshot?.collections||seed;
  for(const [name,documents] of Object.entries(state)) {
    database.createCollection(name);
    if(documents.length)database.getCollection(name).insertMany(documents);
    for(const index of payload.snapshot?.indexes?.[name]||[])database.getCollection(name).createIndex(index.key,{name:index.name,unique:Boolean(index.unique)});
  }
  function execute(op,base) {
    const collection=(base||db.getSiblingDB('csforge_practice')).getCollection(op.collection||'learners');
    switch(op.operation) {
      case 'find':return collection.find(op.filter||{},op.projection||{}).sort(op.sort||{_id:1}).limit(200).maxTimeMS(1500).toArray();
      case 'aggregate':return collection.aggregate(op.pipeline||[],{maxTimeMS:1500,allowDiskUse:false}).toArray();
      case 'insertOne':return collection.insertOne(op.document);
      case 'insertMany':return collection.insertMany(op.documents);
      case 'updateMany':return collection.updateMany(op.filter||{},op.update);
      case 'deleteMany':return collection.deleteMany(op.filter||{});
      case 'createIndex':return collection.createIndex(op.keys,{name:op.name,unique:Boolean(op.unique)});
      case 'indexes':return collection.getIndexes().map(x=>({name:x.name,key:x.key}));
      case 'explain':return collection.find(op.filter||{}).limit(200).explain('executionStats');
      case 'transaction': {
        const session=db.getMongo().startSession();
        const sessionDb=session.getDatabase('csforge_practice');
        session.startTransaction();
        try {const results=op.operations.map(item=>execute(item,sessionDb));session.commitTransaction();return results;}
        catch(error){session.abortTransaction();throw error;}
        finally{session.endSession();}
      }
      default:throw new Error('Unsupported MongoDB operation.');
    }
  }
  const started=Date.now();
  let rows=execute(payload.query);
  if(!Array.isArray(rows))rows=[rows];
  if(rows.length>200)throw new Error('Result limit exceeded. Add a pipeline limit of at most 200.');
  const grade=payload.grade_query?execute(payload.grade_query):null;
  const snapshot={collections:{},indexes:{}};
  for(const name of database.getCollectionNames().sort()) {
    snapshot.collections[name]=database.getCollection(name).find().sort({_id:1}).limit(301).toArray();
    if(snapshot.collections[name].length>300)throw new Error('Collection limit is 300 documents for this educational workspace.');
    snapshot.indexes[name]=database.getCollection(name).getIndexes().filter(x=>x.name!=='_id_').map(x=>({key:x.key,name:x.name,unique:Boolean(x.unique)}));
  }
  if(EJSON.stringify(snapshot).length>35000)throw new Error('Workspace snapshot exceeds the 35 KB educational limit.');
  print(EJSON.stringify({ok:true,rows,snapshot,grade,elapsed_ms:Date.now()-started,engine:'MongoDB '+db.version(),schema:database.getCollectionNames()}));
} catch(error) {print(EJSON.stringify({ok:false,error:String(error.message).slice(0,1500)}));}
