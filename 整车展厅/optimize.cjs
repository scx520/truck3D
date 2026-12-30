// Produce a lighter, separately usable GLB for the offline viewer.
const root=process.env.TRUCK_MODULES || '/opt/truck-dev/web/node_modules';
const {NodeIO} = require(root+'/@gltf-transform/core');
const {ALL_EXTENSIONS}=require(root+'/@gltf-transform/extensions');
const {join,prune,weld,simplify,quantize}=require(root+'/@gltf-transform/functions');
const {MeshoptSimplifier}=require(root+'/meshoptimizer');
(async()=>{
 const io=new NodeIO().registerExtensions(ALL_EXTENSIONS);
 const doc=await io.read('HOWO-Tractor.glb');
 await MeshoptSimplifier.ready;
 await doc.transform(join({keepNamed:false}),weld(),simplify({simplifier:MeshoptSimplifier,ratio:.28,error:.0023}),prune(),quantize({quantizePosition:15,quantizeNormal:10}));
 const scene=doc.getRoot().listScenes()[0];
 if(scene.listChildren().length!==18||doc.getRoot().listAnimations()[0].listChannels().length!==18)throw Error('Lost assembly nodes');
 console.log(scene.listChildren().map(n=>[n.getName(),n.getExtras().assembly,n.listChildren().length]));
 await io.write('HOWO-Web.glb',doc);
})().catch(e=>{console.error(e);process.exitCode=1})
