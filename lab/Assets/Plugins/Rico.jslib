mergeInto(LibraryManager.library,{
 RicoReady:function(){
  // Unity resumes its AudioContext on mousedown and touchstart only. iPhone Safari unlocks audio on
  // touchend or click (a touchstart does not count), so a phone could keep the music suspended.
  // Resume on every gesture the browsers accept, and again when the page comes back.
  try{
   var resume=function(){
    try{var ac=WEBAudio&&WEBAudio.audioContext;if(ac&&ac.state!=='running'&&ac.state!=='closed')ac.resume().catch(function(){});}catch(e){}
   };
   ['touchend','pointerup','click','keydown'].forEach(function(n){window.addEventListener(n,resume,true);});
   document.addEventListener('visibilitychange',function(){if(!document.hidden)resume();});
  }catch(e){}
  if(window.ricoReady)window.ricoReady();
 },
 // navigator.vibrate with a pattern "40,80,40" (ms). Without it (iPhone), a touch pulse toggles a
 // hidden switch, which iOS 18 answers with its system tick (the web hap() fallback).
 RicoVibrate:function(pattern,touch){
  try{
   if(navigator.vibrate){navigator.vibrate(UTF8ToString(pattern).split(',').map(Number));return;}
   if(!touch)return;
   var l=document.getElementById('rico-ios-hap');
   if(!l){
    l=document.createElement('label');l.id='rico-ios-hap';
    l.style.cssText='position:fixed;left:-99px;top:0;width:1px;height:1px;opacity:0;pointer-events:none;overflow:hidden';
    var i=document.createElement('input');i.type='checkbox';i.setAttribute('switch','');l.appendChild(i);
    document.body.appendChild(l);
   }
   l.click();
  }catch(e){}
 },
 // The Fullscreen API is there (Android, desktop; not iPhone Safari).
 RicoCanFullscreen:function(){
  var d=document;return (d.fullscreenEnabled||d.webkitFullscreenEnabled)?1:0;
 }
});
