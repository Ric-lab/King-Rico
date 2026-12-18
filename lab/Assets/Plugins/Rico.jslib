mergeInto(LibraryManager.library,{
 RicoReady:function(){
  if(window.ricoReady)window.ricoReady();
 },
 RicoRound:function(bet){
  var result=window.ricoRound(bet);
  var ptr=_malloc(result.length+1);
  stringToUTF8(result,ptr,result.length+1);
  return ptr;
 }
});
