mergeInto(LibraryManager.library,{
 // The page hides its loading screen. Unity resumes audio on mousedown/touchstart only; phones unlock it
 // on touchend or click, so resume on every gesture and when the page comes back.
 FabricaReady:function(){
  try{
   var resume=function(){try{var ac=WEBAudio&&WEBAudio.audioContext;if(ac&&ac.state!=='running'&&ac.state!=='closed')ac.resume().catch(function(){});}catch(e){}};
   ['touchend','pointerup','click','keydown'].forEach(function(n){window.addEventListener(n,resume,true);});
   document.addEventListener('visibilitychange',function(){if(!document.hidden)resume();});
  }catch(e){}
  if(window.fabricaReady)window.fabricaReady();
 },
 // navigator.vibrate with a pattern such as "30,60,30" (ms). Android only; elsewhere it does nothing.
 FabricaVibrate:function(pattern){
  try{if(navigator.vibrate)navigator.vibrate(UTF8ToString(pattern).split(',').map(Number));}catch(e){}
 }
});
