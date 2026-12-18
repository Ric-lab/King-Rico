shader_type canvas_item;
uniform float speed;
uniform bool jewel;
void fragment(){
 vec4 c = texture(TEXTURE, UV);
 if (speed > 0.0 && !jewel) {
  vec4 sum = vec4(0.0);
  for(int j=-6;j<=6;j++){
   float i=float(j);
   vec2 p=UV+vec2(0.,i*speed/3.);
   vec4 t=texture(TEXTURE,clamp(p,vec2(0.),vec2(1.)));
   sum+=vec4(t.rgb*t.a,t.a)*exp(-i*i/18.)*step(0.,p.y)*step(p.y,1.);
  }
  c=vec4(sum.rgb/max(.00001,sum.a),sum.a/7.298);
 } else if(speed>0.0){
  c.rgb=mix(vec3(dot(c.rgb,vec3(.299,.587,.114))),c.rgb,1.15)*1.07;
 }
 COLOR=c;
}
