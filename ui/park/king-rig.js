// Local coordinates are in a 400 × 400 square. Angles in degrees, clockwise.
// One upright sprite. Grip points in original 866 × 1817 pixels follow the
// curve under the fingers while the gold tip stays level with each sole.
export const emerald = {
  src:'/assets/king-rico/cajado-serpentina.webp', height:278, angle:0,
  gripPx:[435,829],
  poseGrip:{cheer:[441,855],surprised:[442,868],cheerFall:[436,836],crouch2:[397,1019]}
};
const standing={hand:[87,241],shoulder:[132,225],ear:[0,0],scale:1};
export const poses={
  ...Object.fromEntries('master blink wink look happy sad cheerRise cheer land'.split(' ').map(f=>[f,standing])),
  surprised:{hand:[97,241],shoulder:[136,224],ear:[0,0],scale:.96},
  cheerFall:{hand:[94,218],shoulder:[139,203],ear:[0,0],scale:.96},
  crouch2:{hand:[91,259],shoulder:[139,240],ear:[0,0],scale:.96}
};

function joint(ctx,[x,y],degrees,draw){
  ctx.save();ctx.translate(x,y);ctx.rotate(degrees*Math.PI/180);ctx.translate(-x,-y);
  draw();ctx.restore();
}
function clipped(ctx,path,draw){
  ctx.save();ctx.clip(new Path2D(path));draw();ctx.restore();
}

// Adapter for the original single-layer violet-v3 drawings. A layered skin
// implements these same three passes without needing silhouette paths.
export const violet={
  body(c,image,p,master,cape){
    const [x,y]=p.hand, [ex,ey]=p.ear;
    // The raised-arm drawing exposes the entire right cape. Reflect its
    // outer fold behind the hand, keeping this pose's feet and inner cape.
    const falling=image.dataset.f==='cheerFall';
    const low=image.dataset.f==='crouch2';
    const startled=image.dataset.f==='surprised';
    const seam=falling?109:low?107:112;
    const hem=falling?285:low?330:319;
    clipped(c,`M0 ${falling?245:y+5} H${seam+1} V${hem+1} H0Z`,()=>{
      c.translate(400,0);c.scale(-1,1);
      if(falling)c.drawImage(image,4,0,400,400);
      else if(startled)c.drawImage(cape,-7,-9,400,400);
      else c.drawImage(cape,low?-9:-2,low?54:0,400,low?333:400);
    });
    // The opposite ear provides the hidden surface behind the old finial.
    clipped(c,`M0 0 H${x+35} V${y-40} H0Z`,()=>{
      c.translate(400+ex,ey);c.scale(-1,1);c.drawImage(p===standing?master:image,0,0,400,400);
    });
    clipped(c,`M0 0 H400 V400 H0 V${hem} H${seam} V${y+15} H${x+16} V${y-43} L${x+30} ${y-53} L${x+34} ${y-62} V${y-131} H0Z`,()=>c.drawImage(image,0,0,400,400));
  },
  arm(c,image,p){
    const [x,y]=p.hand;
    clipped(c,`M${x-32} ${y-27} h18 l13 9 10 -5 16 -1 15 -5 22 0 -1 42 -20 11 -35 -3 -38 1 Z`,()=>c.drawImage(image,0,0,400,400));
  },
  fingers(c,image,p){
    const [x,y]=p.hand;
    c.save();c.translate(x,y);c.scale(p.scale,p.scale);
    clipped(c,'M-31 -22 Q-11 -27 5 -16 Q14 -28 24 -16 L26 14 Q14 23 7 18 Q-5 26 -31 20Z',()=>{
      c.scale(1/p.scale,1/p.scale);c.drawImage(image,-x,-y,400,400);
    });c.restore();
  }
};

export function drawKing(c,image,master,prop,config,angles={},skin=violet,cape=master){
  const p=poses[image.dataset.f];
  c.save();c.clearRect(0,0,c.canvas.width,c.canvas.height);
  c.scale(c.canvas.width/400,c.canvas.height/400);
  joint(c,[200,315],angles.body||0,()=>{
    skin.body(c,image,p,master,cape);
    joint(c,p.shoulder,angles.arm||0,()=>{
      skin.arm(c,image,p);
      joint(c,p.hand,angles.wrist||0,()=>{
        if(prop)joint(c,p.hand,config.angle+(angles.scepter||0),()=>{
          const [x,y]=p.hand;
          const scale=config.height ? config.height/prop.naturalHeight : config.size*p.scale/prop.naturalWidth;
          const [gx,gy]=config.poseGrip?.[image.dataset.f] ?? config.gripPx ??
            [config.grip[0]*prop.naturalWidth,config.grip[1]*prop.naturalHeight];
          c.drawImage(prop,x-scale*gx,y-scale*gy,prop.naturalWidth*scale,prop.naturalHeight*scale);
        });
        skin.fingers(c,image,p);
      });
    });
  });c.restore();
}

export function createKingRig(body,frames){
  const cache=new Map(),angles={};
  let prop,config=emerald,revision=0,ready=false,skin=violet;
  function repaint(){
    for(const [key,canvas] of cache)drawKing(canvas.getContext('2d'),frames[key],frames.master,prop,config,angles,skin,frames.cheerRise);
  }
  async function equip(item=emerald){
    const id=++revision, image=new Image();
    if(item){image.src=item.src;await image.decode();}
    await Promise.all([frames.master.decode(),frames.cheerRise.decode()]);
    if(id!==revision)return;
    prop=item?image:null;config=item||emerald;ready=true;repaint();
  }
  const loaded=equip().catch(()=>{}); // Original frames remain visible on network failure.
  return {
    loaded,
    equip,
    setSkin(next=violet){skin=next;repaint()},
    pose(patch={}){Object.assign(angles,patch);repaint()},
    reset(){for(const k of Object.keys(angles))delete angles[k];repaint()},
    frame(key){
      if(!ready||!poses[key])return frames[key];
      if(!cache.has(key)){
        const layer=document.createElement('canvas');
        layer.width=layer.height=512;layer.dataset.rigPose=key;
        layer.style.cssText='position:absolute;inset:0;width:100%;height:100%;opacity:0';
        drawKing(layer.getContext('2d'),frames[key],frames.master,prop,config,angles,skin,frames.cheerRise);
        body.append(layer);cache.set(key,layer);
      }
      return cache.get(key);
    }
  };
}

// Retrato parado do mesmo boneco, para telas fora da slot.
export function kingPortrait(host,frame='happy'){
  const frames={};
  for(const key of new Set(['master','cheerRise',frame])){
    const image=new Image();image.src=`/assets/king-rico/violet-v3/${key}.webp`;image.alt='';image.dataset.f=key;frames[key]=image;
  }
  const rig=createKingRig(host,frames);
  rig.loaded.then(()=>{const layer=rig.frame(frame);if(!layer.isConnected)host.append(layer);layer.style.opacity='1';});
}
