extends Node2D

const SIZES = preload("res://symbols.gd").SIZES
const ATLAS = {10:0, 2:6, 0:8, 6:7, 11:11}
const MOTION = preload("res://motion.gdshader")
var art = {}
var pool = []
var bridge
var spin = {}
var serial = -1

func _ready():
 get_viewport().transparent_bg = true
 for id in SIZES:
  var img = Image.new()
  img.load_webp_from_buffer(FileAccess.get_file_as_bytes("res://art/%s.bin" % (0 if id in ATLAS else id)))
  img.convert(Image.FORMAT_RGBA8)
  if id in ATLAS:
   var side = img.get_height()
   img = img.get_region(Rect2i(ATLAS[id]*side,0,side,side))
  # Transparent guard pixels keep the vertical blur clear of adjacent tiles.
  var rect = img.get_used_rect()
  var pad = int(img.get_height()*.25)
  var surface = Image.create(img.get_width(),img.get_height()+2*pad,false,Image.FORMAT_RGBA8)
  surface.blit_rect(img,rect,Vector2i((surface.get_width()-rect.size.x)/2,(surface.get_height()-rect.size.y)/2))
  art[id] = ImageTexture.create_from_image(surface)
 for i in 15:
  var tile = Sprite2D.new()
  tile.material = ShaderMaterial.new()
  tile.material.shader = MOTION
  add_child(tile)
  pool.append(tile)
 if OS.has_feature("web"):
  bridge = JavaScriptBridge.get_interface("window")
  bridge.ricoReady()
 else:
  for col in 3:
   paint(col,{"items":[10,2,0,6,8,5,11],"first":-2},0,0,1)

# Position, velocity, impact. The game clock pauses with the paytable.
func sample(c,t,v,a):
 t = maxf(0,t-c.delay)
 if t < c.s:
  return Vector3(v*t*t/(2*a),v*t/a,0) if t<a else Vector3(v*(t-a/2),v,0)
 var dt = t-c.s
 if c.get("suspense",false): return approach(c,dt,v)
 if dt < c.D:
  var u = dt/c.D
  var p = c.ps+v*c.D*u*(1-u/2)
  return Vector3(p,v*(1-u),1 if p>=c.pf else 0)
 return Vector3(c.pf+c.overshoot*(1-smoothstep(0.,c.settle,dt-c.D)),0,2 if dt>=c.D+c.settle else 1)

func paint(col,c,p,v,sx):
 var amount = clampf((absf(v)-.25)*2.55,0,9)
 for row in range(-1,4):
  var tile = pool[5*col+row+1]
  var index = row-floori(p/128)-int(c.first)
  var id = int(c.items[index]) if index>=0 and index<c.items.size() else -1
  tile.visible = id in art
  if not tile.visible: continue
  tile.texture = art[id]
  var size = SIZES[id]
  tile.scale = Vector2(207.7487*sx,198.4)*size/tile.texture.get_width()
  tile.position = Vector2(130+260*col,128+256*row+2*fposmod(p,128))
  tile.material.set_shader_parameter("speed",amount*(.22 if id==12 else 1.)/(99.2*size*1.5))
  tile.material.set_shader_parameter("jewel",id==0)

func _process(_delta):
 if not bridge: return
 var key = bridge.ricoId
 if key < 0: return
 if serial != key:
  spin = JSON.parse_string(bridge.ricoPlan)
  serial = key
 var elapsed = bridge.ricoTime()
 if elapsed < 0: return
 for col in 3:
  var c = spin.cols[col]
  if c.get("done",false): continue
  var frame = sample(c,elapsed,spin.v,spin.a)
  paint(col,c,frame.x,frame.y,spin.sx)
  c.done = frame.z==2
  bridge.ricoStep(serial,col,elapsed>=c.delay+c.s,frame.x,frame.y,frame.z)
  if bridge.ricoId != serial: break

func herm(u,p,q,a,b,d):
 var x = u*u
 return Vector3(p+(q-p)*x*(3-2*u)+a*u*(1-u)*(1-u)+b*x*(u-1),absf((6*u*(1-u)*(q-p)+a*(3*x-4*u+1)+b*(3*x-2*u))/d),0)

func brake(u):
 return 1+2.2*(u-1)*(u-1)*(u-1)+1.2*(u-1)*(u-1)

func approach(c,dt,v):
 var t = dt-c.D
 if c.suspense=="soft":
  if t<0:
   var f=herm(dt/c.D,c.ps,c.pe,v*c.D,c.vT*c.D,c.D)
   if dt/c.D>.9: f.z=-1
   return f
  if t<c.S2:
   var f=herm(t/c.S2,c.pe,c.pf,c.vT*c.S2,0,c.S2)
   f.z=1 if t/c.S2>.985 else -1
   return f
  var u=minf(1,(t-c.S2)/c.bounce)
  return Vector3(c.pf+4*sin(PI*u)*(1-u),0,2 if u>=1 else 1)
 if t<0:
  var u=dt/c.D
  return Vector3(c.ps+(c.pe-c.ps)*brake(u),absf((c.pe-c.ps)*(6.6*(u-1)+2.4)*(u-1)/c.D),-1 if u>=.4545 else 0)
 if t<c.H: return Vector3(c.pe+10*t*t/(c.H*c.H),20*t/(c.H*c.H),-1)
 var u=clampf((t-c.H)/c.L,0,1)
 var w=smoothstep(0.,1.,u)
 return Vector3(c.pe+10+118*brake(w),absf(118*(6.6*(w-1)+2.4)*(w-1)*6*u*(1-u)/c.L),2 if u>=1 else (1 if brake(w)>=1 else -1))
