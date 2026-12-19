mergeInto(LibraryManager.library,{
 RicoReady:function(){
  if(window.ricoReady)window.ricoReady();
 },
 // navigator.vibrate with a pattern "40,80,40" (ms); silently absent on iOS and desktop.
 RicoVibrate:function(pattern){
  try{if(navigator.vibrate)navigator.vibrate(UTF8ToString(pattern).split(',').map(Number));}catch(e){}
 },
 // The Fullscreen API is there (Android, desktop; not iPhone Safari).
 RicoCanFullscreen:function(){
  var d=document;return (d.fullscreenEnabled||d.webkitFullscreenEnabled)?1:0;
 }
});
