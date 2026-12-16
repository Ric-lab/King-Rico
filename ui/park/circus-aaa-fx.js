// Living sky with real 3D Pixar flyers (Big Win airplane, 3D rocket, 3D UFO)
// + 3rd-reel anticipation (gold Gemini ✦ for prizes, crimson red ✕ for villains)
// + real 3D coin bursts (sym-coin.webp) & readable pill win popup (100% visual, zero math/wallet changes).
export function installCircusAaaFx(fc, stage) {
  if (!fc || !stage || fc._aaaFxInstalled) return;
  fc._aaaFxInstalled = true;

  const motion = window.matchMedia?.('(prefers-reduced-motion: reduce)');
  const REDUCED = () => motion?.matches;
  const W = 453;
  const H = 960;
  const SKY_H = 260;
  const ANTIC_LINES = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 4, 8], [6, 4, 2]];

  const optionalArt = [];
  const loadImg = (src, defer = false) => {
    const im = new Image();
    im.decoding = 'async';
    if (defer) optionalArt.push(() => { im.src = src; });
    else im.src = src;
    return im;
  };
  const imgPlane = loadImg('/assets/circus/bonus-plane.webp', true);
  const imgRocket = loadImg('/assets/circus/sky-rocket-v1.webp', true);
  const imgUfo = loadImg('/assets/circus/sky-ufo-v1.webp', true);
  const imgCoin = loadImg('/assets/symbols/sym-coin.webp');
  const imgCloud = loadImg('/assets/circus/cloud-win/central.webp');
  const imgCloudLeft = loadImg('/assets/circus/cloud-win/left-center.webp');
  const imgTony = loadImg('/assets/tony/body-v2.webp', true);
  const imgRay = loadImg('/assets/ray/cameo-body-v1.webp', true);
  const imgTucker = loadImg('/assets/tucker/cameo-body-v1.webp', true);
  const imgFoliage = loadImg('/assets/circus/park-horizon-fg-v1.webp');
  const imgShrub = loadImg('/assets/circus/cameo-shrub.webp');

  // 0. Stage-locked AAA daylight sky backdrop (z-index: -3, behind clouds & park horizon).
  const skyBg = document.createElement('div');
  skyBg.className = 'park-aaa-sky-backdrop';
  skyBg.setAttribute('aria-hidden', 'true');
  stage.prepend(skyBg);

  // 1. Living sky canvas IN THE SKY (z-index: -2: rotating clouds & 3D flyers behind trees/tents).
  const sky = document.createElement('canvas');
  sky.className = 'park-aaa-ambient-canvas';
  sky.setAttribute('aria-hidden', 'true');
  sky.width = W;
  sky.height = SKY_H;
  stage.insertBefore(sky, skyBg.nextSibling);
  const sctx = sky.getContext('2d');

  // 1b. Foreground park horizon (z-index: -1: 3D trees, hills & circus tents in front of clouds, behind King Rico).
  const parkFg = document.createElement('div');
  parkFg.className = 'park-aaa-park-fg';
  parkFg.setAttribute('aria-hidden', 'true');
  stage.insertBefore(parkFg, sky.nextSibling);

  // Small visitors sit in front of the distant park, but behind King and the reels.
  const cameos = document.createElement('canvas');
  cameos.className = 'park-aaa-cameo-canvas'; cameos.setAttribute('aria-hidden', 'true');
  cameos.width = W * 2; cameos.height = SKY_H * 2;
  cameos.style.cssText = 'position:absolute;left:0;top:0;width:453px;height:260px;z-index:0;pointer-events:none';
  stage.insertBefore(cameos, parkFg.nextSibling);
  const cctx = cameos.getContext('2d'); cctx.scale(2, 2);

  // 2. Foreground VFX canvas + floating win popup host (active only during bursts/anticipation).
  const fxHost = document.createElement('div');
  fxHost.className = 'park-aaa-vfx-host';
  fxHost.setAttribute('aria-hidden', 'true');
  const vfx = document.createElement('canvas');
  vfx.className = 'park-aaa-vfx-canvas';
  vfx.width = W;
  vfx.height = H;
  fxHost.append(vfx);
  stage.append(fxHost);
  const vctx = vfx.getContext('2d');

  // Smooth concave 4-point Gemini sparkle (✦) for prize wins & anticipation.
  function drawGeminiSparkle(ctx, x, y, r, color, alpha, rot = 0) {
    const rad = Math.max(1, r);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(x, y);
    if (rot) ctx.rotate(rot);
    const aura = ctx.createRadialGradient(0, 0, 0, 0, 0, rad * 1.15);
    aura.addColorStop(0, 'rgba(255, 210, 64, 0.52)');
    aura.addColorStop(1, 'rgba(255, 180, 32, 0)');
    ctx.fillStyle = aura;
    ctx.beginPath();
    ctx.arc(0, 0, rad * 1.15, 0, Math.PI * 2);
    ctx.fill();
    const g = ctx.createLinearGradient(-rad, -rad, rad, rad);
    g.addColorStop(0, '#fff7bd');
    g.addColorStop(0.5, color);
    g.addColorStop(1, '#e68c08');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(0, -rad);
    ctx.quadraticCurveTo(0, 0, rad, 0);
    ctx.quadraticCurveTo(0, 0, 0, rad);
    ctx.quadraticCurveTo(0, 0, -rad, 0);
    ctx.quadraticCurveTo(0, 0, 0, -rad);
    ctx.closePath();
    ctx.fill();
    ctx.fillStyle = '#ffffff';
    ctx.globalAlpha = Math.min(1, alpha * 0.92);
    const cr = rad * 0.36;
    ctx.beginPath();
    ctx.moveTo(0, -cr);
    ctx.quadraticCurveTo(0, 0, cr, 0);
    ctx.quadraticCurveTo(0, 0, 0, cr);
    ctx.quadraticCurveTo(0, 0, -cr, 0);
    ctx.quadraticCurveTo(0, 0, 0, -cr);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }

  // Bold danger crimson-red ✕ mark for villain anticipation on the 3rd reel.
  function drawRedX(ctx, x, y, r, alpha, rot = 0) {
    const rad = Math.max(2, r * 0.72);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.translate(x, y);
    if (rot) ctx.rotate(rot);
    const aura = ctx.createRadialGradient(0, 0, 0, 0, 0, rad * 1.6);
    aura.addColorStop(0, 'rgba(255, 42, 62, 0.55)');
    aura.addColorStop(1, 'rgba(220, 16, 36, 0)');
    ctx.fillStyle = aura;
    ctx.beginPath();
    ctx.arc(0, 0, rad * 1.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#7a0616';
    ctx.lineWidth = Math.max(3, rad * 0.62);
    ctx.beginPath();
    ctx.moveTo(-rad, -rad); ctx.lineTo(rad, rad);
    ctx.moveTo(rad, -rad); ctx.lineTo(-rad, rad);
    ctx.stroke();
    ctx.strokeStyle = '#ff384c';
    ctx.lineWidth = Math.max(2, rad * 0.42);
    ctx.beginPath();
    ctx.moveTo(-rad, -rad); ctx.lineTo(rad, rad);
    ctx.moveTo(rad, -rad); ctx.lineTo(-rad, rad);
    ctx.stroke();
    ctx.strokeStyle = '#ffd6dc';
    ctx.lineWidth = Math.max(1, rad * 0.16);
    ctx.beginPath();
    ctx.moveTo(-rad * 0.75, -rad * 0.75); ctx.lineTo(rad * 0.75, rad * 0.75);
    ctx.moveTo(rad * 0.75, -rad * 0.75); ctx.lineTo(-rad * 0.75, rad * 0.75);
    ctx.stroke();
    ctx.restore();
  }

  // One turn advances both layers. A half-step keeps each distant cloud
  // between two foreground clouds, including across the wrap.
  const cloudStep = Math.PI * 2 / 12;
  const cloudRadius = W / cloudStep;
  let cloudAngle = -cloudStep / 4;
  const cloudLayer = front => Array.from({ length: 12 }, (_, i) => ({
    offset: (i + (front ? 0 : .5)) * cloudStep,
    height: front ? 91 - ((i % 4) - 1.5) * 10 : 53 - ((i % 3) - 1) * 14,
    w: front ? 225 + (i % 3) * 28 : 155 + (i % 3) * 24,
    alpha: front ? .88 + (i % 2) * .08 : .68 + (i % 3) * .06,
    flip: front ? i % 2 === 0 : i % 2 === 1,
    variant: i % 2,
  }));
  const backClouds = cloudLayer(false), frontClouds = cloudLayer(true);

  // Real 3D Pixar sky visitors passing between the back and front rotating cloud circles.
  const VISITOR_KINDS = ['plane', 'ufo', 'rocket'];
  let visitorIdx = 0;
  let nextVisitorIn = 3.2;
  let visitor = null;
  const puffs = [];

  // Gentle sunlit floating motes in the open sky.
  const skyMotes = Array.from({ length: 8 }, (_, i) => ({
    x: 40 + ((i * 57) % 375),
    y: 52 + ((i * 23) % 120),
    r: 1.6 + (i % 3) * 0.9,
    vy: -(5 + (i % 3) * 3.5),
    vx: (i % 2 === 0 ? 1 : -1) * (3 + (i % 3) * 2),
    phase: i * 1.1,
  }));

  function spawnVisitor() {
    const kind = VISITOR_KINDS[visitorIdx % VISITOR_KINDS.length];
    visitorIdx++;
    const dir = visitorIdx % 2 === 1 ? 1 : -1;
    if (kind === 'plane') {
      visitor = { kind, dir, x: dir > 0 ? -56 : W + 56, y: 76 + (visitorIdx % 3) * 16, vx: dir * 46, vy: 0, t: 0, puffAcc: 0 };
    } else if (kind === 'rocket') {
      visitor = { kind, dir, x: dir > 0 ? -48 : W + 48, y: 144, vx: dir * 64, vy: -20, t: 0, puffAcc: 0 };
    } else {
      visitor = { kind: 'ufo', dir, x: dir > 0 ? -56 : W + 56, y: 78 + (visitorIdx % 2) * 22, vx: dir * 38, vy: 0, t: 0, puffAcc: 0 };
    }
  }

  function drawSkyVisitor(ctx, v) {
    const im = v.kind === 'plane' ? imgPlane : (v.kind === 'rocket' ? imgRocket : imgUfo);
    if (!im.complete || !im.naturalWidth) return;
    ctx.save();
    const bob = v.kind === 'ufo' ? Math.sin(v.t * 4.2) * 4.5 : Math.sin(v.t * 3.1) * 2.5;
    ctx.translate(v.x, v.y + bob);
    if (v.kind === 'rocket') {
      const ang = Math.atan2(v.vy, v.vx);
      ctx.rotate(ang);
      if (v.dir < 0) ctx.scale(1, -1);
      const w = 68;
      const h = (w * im.naturalHeight) / im.naturalWidth;
      ctx.drawImage(im, -w / 2, -h / 2, w, h);
    } else if (v.kind === 'plane') {
      if (v.dir < 0) ctx.scale(-1, 1);
      ctx.rotate(Math.sin(v.t * 3.1) * 0.04);
      const w = 78;
      const h = (w * im.naturalHeight) / im.naturalWidth;
      ctx.drawImage(im, -w / 2, -h / 2, w, h);
    } else {
      ctx.rotate(Math.sin(v.t * 2.4) * 0.07 * v.dir);
      const w = 66;
      const h = (w * im.naturalHeight) / im.naturalWidth;
      ctx.drawImage(im, -w / 2, -h / 2, w, h);
    }
    ctx.restore();
  }

  const cloudSprites = [null, null];
  function getCloudSprite(variant) {
    const idx = variant ? 1 : 0;
    if (cloudSprites[idx]) return cloudSprites[idx];
    const src = idx === 0 ? imgCloud : imgCloudLeft;
    if (!src.complete || !src.naturalWidth) return null;
    const c = document.createElement('canvas');
    c.width = 480;
    c.height = 248;
    c.getContext('2d').drawImage(src, 260, 0, 830, src.naturalHeight, 0, 0, 480, 248);
    cloudSprites[idx] = c;
    return c;
  }

  function drawCloudLayer(ctx, clouds) {
    for (const cl of clouds) {
      let ang = (cloudAngle + cl.offset) % (Math.PI * 2);
      if (ang > Math.PI) ang -= Math.PI * 2;
      if (ang < -Math.PI) ang += Math.PI * 2;
      // Only draw clouds currently traversing the visible top arc of the giant invisible circle.
      if (Math.abs(ang) > 0.56) continue;
      const sp = getCloudSprite(cl.variant) || getCloudSprite(0);
      if (!sp) continue;
      const x = W / 2 + cloudRadius * Math.sin(ang);
      const y = cl.height + cloudRadius * (1 - Math.cos(ang));
      const h = (cl.w * sp.height) / sp.width;
      ctx.save();
      ctx.globalAlpha = cl.alpha;
      ctx.translate(x, y);
      ctx.rotate(ang * 0.55);
      if (cl.flip) ctx.scale(-1, 1);
      ctx.drawImage(sp, -cl.w / 2, -h * 0.52, cl.w, h);
      ctx.restore();
    }
  }

  const CAMEO_KINDS = ['tony', 'tucker', 'ray', 'tucker'];
  const cameoImages = { tony: imgTony, ray: imgRay, tucker: imgTucker };
  let nextForestIn = 18 + Math.random() * 12, forestCameo = null, cameoIndex = 0;
  const smooth = t => { t = Math.max(0, Math.min(1, t)); return t * t * (3 - 2 * t); };
  const cameoBusy = () => !!(fc.cloudBusy?.() || fc.isCeleb?.() || fc.state?.menu || fc.state?.pays ||
    fc._tonyPlaying || fc._tuckerPlaying || fc._rayPlaying || window.KingRicoCloud?.dailyRewardActive);
  let nextTuckerRight = true;
  function beginCameo(kind) {
    const right = kind === 'tucker' && nextTuckerRight;
    if (kind === 'tucker') nextTuckerRight = !right;
    forestCameo = { kind, right, age: 0, reveal: 0 };
    cameos.dataset.cameo = kind;
  }
  // The preview picker calls this directly; no outcome, wager or wallet request.
  fc._parkShowSceneryCameo = kind => {
    if (!CAMEO_KINDS.includes(kind) || cameoBusy() || REDUCED() || !cameoImages[kind].naturalWidth) return false;
    visitor = null;
    puffs.length = 0;
    nextVisitorIn = 6;
    beginCameo(kind); return true;
  };
  function polygon(ctx, points, w = 1, h = 1) {
    points.forEach(([x,y],i) => i ? ctx.lineTo(x*w,y*h) : ctx.moveTo(x*w,y*h)); ctx.closePath();
  }
  const leftWing = [[0,.49],[.27,.49],[.41,.55],[.43,.65],[.36,.71],[.08,.83],[0,.83]];
  // Include the outer feather tips: no sliver may remain beside the beak after folding.
  const rightWing = [[.63,.53],[.70,.46],[.76,.43],[.80,.40],[.805,.40],[.81,.35],[1,.30],[1,.80],[.63,.76]];
  function drawPerchedTucker(ctx, w, h, age, flying, adjust = 0) {
    const flap = Math.sin(age*Math.PI*7) * (.012 + flying*.30);
    for (const [points,x,y,angle] of [[leftWing,.43,.58,-.65*(1-flying)-flap],[rightWing,.63,.55,(1.35-.6*adjust)*(1-flying)+flap]]) {
      ctx.save(); ctx.translate(x*w,y*h); ctx.rotate(angle); ctx.translate(-x*w,-y*h);
      ctx.beginPath(); polygon(ctx,points,w,h); ctx.clip(); ctx.drawImage(imgTucker,0,0,w,h); ctx.restore();
    }
    ctx.save(); ctx.beginPath(); ctx.rect(0,0,w,h); polygon(ctx,leftWing,w,h); polygon(ctx,rightWing,w,h);
    ctx.clip('evenodd'); ctx.drawImage(imgTucker,0,0,w,h); ctx.restore();
  }
  function foregroundPlants(ctx) {
    if (!imgShrub.naturalWidth) return;
    const h = 82*imgShrub.naturalHeight/imgShrub.naturalWidth;
    ctx.drawImage(imgShrub,-15,206-h*.72,62,h*.72);
    ctx.drawImage(imgShrub,35,206-h,82,h);
    ctx.save(); ctx.translate(411,0); ctx.scale(-1,1); ctx.drawImage(imgShrub,0,206-h,82,h); ctx.restore();
  }
  function drawWalker(ctx, im, w, h, kind, phase, walking) {
    // Leg joints move separately; the body keeps its planted ground level.
    const legs = kind === 'tony' ? [[.24,.65,.46],[.62,1,.80]] : [[.10,.51,.37],[.48,.79,.63]];
    legs.forEach(([left,right,pivot],i) => {
      ctx.save(); ctx.translate(pivot*w,.77*h); ctx.rotate(Math.sin(phase+i*Math.PI)*.34*walking); ctx.translate(-pivot*w,-.77*h);
      ctx.beginPath();ctx.rect(left*w,.74*h,(right-left)*w,.26*h);ctx.clip();ctx.drawImage(im,0,0,w,h);ctx.restore();
    });
    ctx.save();ctx.beginPath();ctx.rect(0,0,w,.78*h);
    if(kind==='ray')ctx.rect(.78*w,.6*h,.22*w,.4*h); // tail remains attached to the torso
    ctx.clip();ctx.drawImage(im,0,0,w,h);ctx.restore();
  }
  function drawForestCameo(dt) {
    cctx.clearRect(0,0,W,SKY_H); foregroundPlants(cctx);
    const busy = cameoBusy();
    if (!forestCameo) {
      if (busy) { nextForestIn = Math.max(nextForestIn,18); return; }
      nextForestIn -= dt;
      if (dt <= 0 || visitor || nextForestIn > 0) return;
      beginCameo(CAMEO_KINDS[cameoIndex++ % CAMEO_KINDS.length]);
    }
    const c = forestCameo, bird=c.kind==='tucker', entry=bird?1.1:1.3, leave=bird?3.7:3.1, duration=leave+entry;
    if (busy) c.reveal = Math.max(0,c.reveal-dt/.18);
    else { c.age += dt; c.reveal = c.age<entry?smooth(c.age/entry):1-smooth((c.age-leave)/entry); }
    if ((busy && c.reveal===0) || c.age>=duration) {
      forestCameo=null; delete cameos.dataset.cameo; nextForestIn=60+Math.random()*40; return;
    }
    const im=cameoImages[c.kind]; if(!im.naturalWidth)return;
    cctx.save();cctx.beginPath();cctx.rect(0,0,W,206);cctx.clip();
    const scale = bird && c.right ? 0.8 : 1;
    const w = (c.kind === 'tony' ? 64 : bird ? 45 : 58) * scale, h = w * im.naturalHeight / im.naturalWidth;
    if (bird) {
      // Land on the inner branches, clear of the Park and reward buttons.
      const perchX = c.right ? 331 : 98;
      const perchY = c.right ? 141 : 137;
      const perched = c.age-entry, departing = busy || c.age>=leave;
      const pulse = (start,duration) => Math.sin(Math.PI*Math.max(0,Math.min(1,(c.age-start)/duration)));
      const hop = 3.5*pulse(2.05,.38);
      const travel = (1-c.reveal)*((c.right ? W-perchX : perchX)+30)-2*smooth((c.age-2.05)/.38)*c.reveal;
      const x = perchX + (c.right ? travel : -travel);
      const approach = smooth((c.age-.69)/.41);
      const press = 1.5*pulse(entry,.26);
      const feet = departing ? perchY-9*Math.sin(Math.PI*c.reveal) :
        perchY-3+3*approach-6*pulse(.24,.86)+press-hop;
      // Brake above the leaves, keep the wings spread through contact, then fold.
      const flying = Math.max(1-smooth((perched-.04)/.34),
        smooth((c.age-leave+.14)/.22),busy ? 1-c.reveal : 0);
      const adjust = pulse(2.78,.58);
      const lean = -.11*pulse(.76,.34)+.085*pulse(entry,.32)+.045*pulse(1.6,.32)-.055*adjust;
      const contact = smooth((feet-perchY+6)/6)*smooth((c.reveal-.93)/.07);
      cctx.save();
      cctx.globalAlpha=.38*contact;
      cctx.fillStyle='#183d0e';
      cctx.beginPath();cctx.ellipse(x,perchY,11*scale,2.4*scale,0,0,Math.PI*2);cctx.fill();
      cctx.restore();
      cctx.save();cctx.translate(x,feet);if(c.right)cctx.scale(-1,1);cctx.rotate(lean);
      cctx.translate(-w/2,-h*.985);
      drawPerchedTucker(cctx,w,h,c.age,Math.max(flying,hop*.055),adjust);
      cctx.restore();
      if (contact && imgFoliage.naturalWidth) {
        const fh=520*imgFoliage.naturalHeight/imgFoliage.naturalWidth;
        cctx.save();cctx.globalAlpha=contact;
        cctx.beginPath();
        cctx.ellipse(perchX,perchY+4,14,5,0,0,Math.PI*2);
        cctx.clip();
        cctx.drawImage(imgFoliage,-33.5,-160+(366-fh)*.96,520,fh);cctx.restore();
      }
    } else {
      const tony=c.kind==='tony',x=tony?-40+(75+40)*c.reveal:W+40-(W+40-365)*c.reveal;
      const walking=c.age<entry?1-smooth((c.age-entry+.24)/.24):smooth((c.age-leave)/.2),phase=c.age*Math.PI*6.6;
      // Tony's wide stance stays below the grass line, even before reaching the shrub.
      const floor=tony?221:202,foot=tony?1:.985;
      cctx.save();cctx.globalAlpha=.15;cctx.fillStyle='#203913';cctx.beginPath();cctx.ellipse(x,floor,w*.28,1.6,0,0,Math.PI*2);cctx.fill();cctx.restore();
      cctx.save();cctx.translate(x,floor-Math.abs(Math.sin(phase))*.7*walking);cctx.rotate((tony?.018:-.02)*Math.sin(c.age*2)*(1-walking));
      cctx.translate(-w/2,-h*foot);drawWalker(cctx,im,w,h,c.kind,phase,walking);cctx.restore();
    }
    foregroundPlants(cctx);cctx.restore();
  }

  function drawSkyFrame(dt) {
    sctx.clearRect(0, 0, W, SKY_H);

    // 1. Back giant rotating cloud circle (soft distant clouds)
    cloudAngle = (cloudAngle + 27 * dt / cloudRadius) % (Math.PI * 2);
    drawCloudLayer(sctx, backClouds);

    // 2. Soft contrail / rocket puffs + 3D sky visitors (plane, UFO, rocket)
    for (let i = puffs.length - 1; i >= 0; i--) {
      const pf = puffs[i];
      pf.life += dt;
      if (pf.life >= pf.dur) {
        puffs.splice(i, 1);
        continue;
      }
      const p = Math.max(0, Math.min(1, pf.life / pf.dur));
      const rad = Math.max(0.5, pf.r + p * pf.grow);
      sctx.save();
      sctx.globalAlpha = (1 - p) * pf.alpha;
      sctx.fillStyle = pf.color;
      sctx.beginPath();
      sctx.arc(pf.x, pf.y, rad, 0, Math.PI * 2);
      sctx.fill();
      sctx.restore();
    }

    if (dt > 0) {
      if (!visitor && !forestCameo) {
        nextVisitorIn -= dt;
        if (nextVisitorIn <= 0) spawnVisitor();
      } else if (visitor) {
        visitor.t += dt;
        visitor.x += visitor.vx * dt;
        visitor.y += visitor.vy * dt;
        visitor.puffAcc += dt;
        if (visitor.kind === 'plane' && visitor.puffAcc >= 0.14) {
          visitor.puffAcc = 0;
          puffs.push({ x: visitor.x - visitor.dir * 26, y: visitor.y + 4, r: 2.5, grow: 5.5, life: 0, dur: 1.25, color: '#ffffff', alpha: 0.42 });
        } else if (visitor.kind === 'rocket' && visitor.puffAcc >= 0.065) {
          visitor.puffAcc = 0;
          puffs.push({ x: visitor.x - visitor.dir * 24, y: visitor.y + 6, r: 3.0, grow: 7.0, life: 0, dur: 0.85, color: '#fff3c4', alpha: 0.52 });
        }

        drawSkyVisitor(sctx, visitor);

        if (visitor.x < -85 || visitor.x > W + 85 || visitor.y < -60) {
          visitor = null;
          nextVisitorIn = 7.5 + Math.random() * 5.5;
        }
      }
    }

    // 3. Front giant rotating cloud circle (big foreground clouds passing continuously)
    drawCloudLayer(sctx, frontClouds);

    // Behind the fixed foreground; retreats promptly when play resumes.
    drawForestCameo(dt);

    // 5. Subtle sunlit floating golden dust motes
    for (const m of skyMotes) {
      m.phase += dt * 1.8;
      m.y += m.vy * dt;
      m.x += (m.vx + Math.sin(m.phase) * 4) * dt;
      if (m.y < 18) { m.y = 185; m.x = 35 + Math.random() * 380; }
      if (m.x < 10) m.x = W - 10;
      if (m.x > W - 10) m.x = 10;
      const a = 0.28 + 0.34 * Math.sin(m.phase * 1.3);
      if (a <= 0.04) continue;
      sctx.save();
      sctx.globalAlpha = a;
      sctx.fillStyle = '#fffbe0';
      sctx.beginPath();
      sctx.arc(m.x, m.y, m.r, 0, Math.PI * 2);
      sctx.fill();
      sctx.restore();
    }
  }

  let skyLast = 0, skyFrame;
  function renderSky(now) {
    if (!stage.isConnected || REDUCED()) return;
    if (document.hidden || fc._paused) {
      skyLast = now;
      skyFrame = requestAnimationFrame(renderSky);
      return;
    }
    if (now - skyLast < 48) {
      skyFrame = requestAnimationFrame(renderSky);
      return;
    }
    const dt = Math.max(0, Math.min(0.08, (now - (skyLast || now)) / 1000));
    skyLast = now;
    drawSkyFrame(dt);
    skyFrame = requestAnimationFrame(renderSky);
  }
  function updateMotion() {
    cancelAnimationFrame(skyFrame);
    if (!stage.isConnected) return;
    if (!REDUCED()) {
      skyLast = 0;
      skyFrame = requestAnimationFrame(renderSky);
      return;
    }
    forestCameo = visitor = null;
    delete cameos.dataset.cameo;
    puffs.length = 0;
    drawSkyFrame(0);
  }
  for (const image of [imgCloud,imgCloudLeft,imgShrub]) {
    image.addEventListener('load', () => { if (REDUCED() && stage.isConnected) drawSkyFrame(0); }, {once:true});
  }
  motion?.addEventListener?.('change', updateMotion);
  updateMotion();
  requestAnimationFrame(() => setTimeout(() => {
    if (stage.isConnected) optionalArt.forEach(load => load());
  }, 0));

  // Foreground burst particles + expanding shockwave rings.
  const particles = [];
  const rings = [];
  let vfxRunning = false;
  let vfxLast = 0;
  let isVillainAntic = false;

  function ensureVfxLoop() {
    if (vfxRunning || REDUCED()) return;
    vfxRunning = true;
    vfxLast = performance.now();
    requestAnimationFrame(tickVfx);
  }

  function clearForeground() {
    particles.length = 0;
    rings.length = 0;
    vctx.clearRect(0, 0, W, H);
    clearWinBalloon();
  }

  function spawnWinSpray(x, y, count, big = false) {
    if (REDUCED()) return;
    rings.push({ x, y, r: 16, maxR: big ? 175 : 108, life: 0, dur: big ? 0.65 : 0.46, color: big ? '#ffe878' : '#ffd85e' });
    for (let i = 0; i < count; i++) {
      const a = (Math.PI * 2 * i) / count + (Math.random() - 0.5) * 0.35;
      const sp = (big ? 145 : 105) + Math.random() * (big ? 215 : 145);
      const isCoin = i % 2 === 0;
      particles.push({
        x,
        y,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp - (big ? 95 : 65),
        g: isCoin ? 420 : 280,
        size: isCoin ? ((big ? 26 : 20) + Math.random() * 8) : ((big ? 9.5 : 7) + Math.random() * 5.5),
        rot: Math.random() * Math.PI * 2,
        vrot: (Math.random() - 0.5) * (isCoin ? 7 : 2),
        spinRate: 9 + Math.random() * 6,
        life: 0,
        dur: isCoin ? (0.72 + Math.random() * 0.38) : (0.52 + Math.random() * 0.34),
        kind: isCoin ? 'coin3d' : 'gemini',
        color: i % 3 === 0 ? '#fff9d6' : (i % 3 === 1 ? '#ffd44c' : '#ffae2b'),
      });
    }
    ensureVfxLoop();
  }

  function spawnSpinPulseBurst() {
    if (REDUCED()) return;
    // Measure exact live SPIN cap center so rings & sparkles always align dead-center with spinFx's wave.
    let cx = 226.5, cy = 744;
    const btn = stage.querySelector('[data-spin-btn]');
    if (btn) {
      const br = btn.getBoundingClientRect();
      const sr = stage.getBoundingClientRect();
      if (sr.width && sr.height) {
        cx = ((br.left + br.width / 2) - sr.left) * (W / sr.width);
        cy = ((br.top - sr.top) * (H / sr.height)) + 52;
      }
    }
    rings.push({ x: cx, y: cy, r: 42, maxR: 260, life: 0, dur: 0.52, color: '#fff6b8', width: 11 });
    rings.push({ x: cx, y: cy, r: 24, maxR: 210, life: 0, dur: 0.42, color: '#ffca38', width: 7.5 });
    for (let i = 0; i < 16; i++) {
      const a = Math.PI + (i / 15) * Math.PI + (Math.random() - 0.5) * 0.16;
      const sp = 125 + Math.random() * 155;
      particles.push({
        x: cx + (Math.random() - 0.5) * 150,
        y: cy - 16 + (Math.random() - 0.5) * 20,
        vx: Math.cos(a) * sp,
        vy: Math.sin(a) * sp - 46,
        g: 185,
        size: 9.5 + Math.random() * 6.5,
        rot: 0,
        vrot: (Math.random() - 0.5) * 2.2,
        life: 0,
        dur: 0.52 + Math.random() * 0.26,
        kind: 'gemini',
        color: i % 2 === 0 ? '#fff9cc' : '#ffd24c',
      });
    }
    ensureVfxLoop();
  }

  function spawnAnticSpark() {
    if (REDUCED()) return;
    const rightColLeft = 304;
    const rightColRight = 438;
    const side = Math.random() < 0.5 ? rightColLeft : rightColRight;
    particles.push({
      x: side + (Math.random() - 0.5) * 16,
      y: 202 + Math.random() * 380,
      vx: (Math.random() - 0.5) * 24,
      vy: -(68 + Math.random() * 88),
      g: -18,
      size: 10 + Math.random() * 7,
      rot: isVillainAntic ? (Math.random() - 0.5) * 0.4 : 0,
      vrot: (Math.random() - 0.5) * 1.4,
      life: 0,
      dur: 0.48 + Math.random() * 0.3,
      kind: isVillainAntic ? 'redx' : 'gemini',
      color: isVillainAntic ? '#ff384c' : (Math.random() < 0.5 ? '#ffe066' : '#ffaa18'),
    });
    ensureVfxLoop();
  }

  let activeWin = null;

  function formatWin(amount) {
    return '+' + Number(amount).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function clearWinBalloon() {
    if (activeWin) {
      clearTimeout(activeWin.fadeTimer);
      clearTimeout(activeWin.removeTimer);
      activeWin.el?.remove();
      activeWin = null;
    }
    fxHost.querySelectorAll('.park-aaa-win-pop').forEach(n => n.remove());
  }

  function scheduleWinFade(win) {
    if (!win) return;
    clearTimeout(win.fadeTimer);
    clearTimeout(win.removeTimer);
    const holdMs = win.big ? 1800 : 1550;
    win.fadeTimer = setTimeout(() => {
      if (activeWin !== win || !win.el?.isConnected) return;
      win.el.classList.add('is-fading');
      win.removeTimer = setTimeout(() => {
        if (activeWin === win) clearWinBalloon();
      }, 360);
    }, holdMs);
  }

  function startWinBalloon(id, amount, x, y, big) {
    if (!amount || amount <= 0) return;
    clearWinBalloon();
    const pop = document.createElement('div');
    pop.className = 'park-aaa-win-pop' + (big ? ' is-big' : '');
    pop.textContent = formatWin(amount);
    pop.style.left = Math.max(92, Math.min(W - 92, x)) + 'px';
    pop.style.top = Math.max(225, Math.min(555, y)) + 'px';
    fxHost.append(pop);
    requestAnimationFrame(() => pop.classList.add('is-shown'));
    activeWin = { id, el: pop, big, fadeTimer: 0, removeTimer: 0 };
    scheduleWinFade(activeWin);
  }

  function updateWinBalloon(amount) {
    if (!activeWin || !activeWin.el?.isConnected) return;
    activeWin.el.textContent = formatWin(amount);
    scheduleWinFade(activeWin);
  }

  let anticAccum = 0;
  function tickVfx(now) {
    const dt = Math.max(0, Math.min(0.05, (now - vfxLast) / 1000));
    vfxLast = now;

    if (fc.state?.pays || fc.state?.homeOpen || fc._parkWheelVisible || fc._parkBigWinFlight || fc._tonyPlaying || fc._tuckerPlaying || fc._rayPlaying) {
      clearForeground();
      vfxRunning = false;
      return;
    }

    if (fc.state?.antic) {
      anticAccum += dt;
      while (anticAccum >= 0.048) {
        anticAccum -= 0.048;
        spawnAnticSpark();
      }
    } else {
      anticAccum = 0;
    }

    vctx.clearRect(0, 0, W, H);

    for (let i = rings.length - 1; i >= 0; i--) {
      const rg = rings[i];
      rg.life += dt;
      if (rg.life >= rg.dur) {
        rings.splice(i, 1);
        continue;
      }
      const p = Math.max(0, Math.min(1, rg.life / rg.dur));
      const ease = 1 - Math.pow(1 - p, 3);
      const rad = Math.max(0.5, rg.r + (rg.maxR - rg.r) * ease);
      vctx.save();
      vctx.globalAlpha = (1 - p) * 0.82;
      vctx.strokeStyle = rg.color;
      vctx.lineWidth = Math.max(1.5, (rg.width || 6.5) * (1 - p));
      vctx.beginPath();
      vctx.arc(rg.x, rg.y, rad, 0, Math.PI * 2);
      vctx.stroke();
      vctx.restore();
    }

    for (let i = particles.length - 1; i >= 0; i--) {
      const pt = particles[i];
      pt.life += dt;
      if (pt.life >= pt.dur) {
        particles.splice(i, 1);
        continue;
      }
      pt.vy += pt.g * dt;
      pt.x += pt.vx * dt;
      pt.y += pt.vy * dt;
      pt.rot += pt.vrot * dt;
      const p = Math.max(0, Math.min(1, pt.life / pt.dur));
      const alpha = p < 0.14 ? p / 0.14 : 1 - (p - 0.14) / 0.86;
      if (pt.kind === 'coin3d') {
        vctx.save();
        vctx.globalAlpha = alpha;
        vctx.translate(pt.x, pt.y);
        vctx.rotate(pt.rot * 0.35);
        const sx = Math.max(0.22, Math.abs(Math.cos(pt.life * (pt.spinRate || 10))));
        vctx.scale(sx, 1);
        const s = Math.max(8, pt.size);
        if (imgCoin.complete && imgCoin.naturalWidth) {
          vctx.drawImage(imgCoin, -s / 2, -s / 2, s, s);
        } else {
          const rad = s * 0.45;
          vctx.fillStyle = '#ffd24c';
          vctx.beginPath();
          vctx.arc(0, 0, rad, 0, Math.PI * 2);
          vctx.fill();
        }
        vctx.restore();
      } else if (pt.kind === 'redx') {
        drawRedX(vctx, pt.x, pt.y, pt.size * (1 - p * 0.22), alpha, pt.rot);
      } else {
        drawGeminiSparkle(vctx, pt.x, pt.y, pt.size * (1 - p * 0.26), pt.color, alpha, pt.rot);
      }
    }

    if (particles.length > 0 || rings.length > 0 || fc.state?.antic) {
      requestAnimationFrame(tickVfx);
    } else {
      vfxRunning = false;
    }
  }

  function cellCenter(cellIndex) {
    const col = cellIndex % 3;
    const row = Math.floor(cellIndex / 3);
    return { x: 78 + col * 148, y: 260 + row * 134 };
  }

  function detectVillainAnticipation(grid) {
    if (!Array.isArray(grid) || grid.length < 9) return false;
    let hasVillain = false;
    let hasPrize = false;
    for (const line of ANTIC_LINES) {
      const a = grid[line[0]];
      const b = grid[line[1]];
      if (a === b && a >= 12 && a <= 14) hasVillain = true;
      else if (a === b || a === 11 || b === 11) hasPrize = true;
    }
    // Red villain warning whenever a villain pair is armed (prioritizing danger suspense if no cash pair overrides).
    return hasVillain && !hasPrize ? true : hasVillain;
  }

  let prevWinKey = '';
  let prevAntic = false;
  const origRenderVals = fc.renderVals.bind(fc);
  fc.renderVals = (...args) => {
    const vals = origRenderVals(...args);
    const s = fc.state || {};
    const anticNow = !!s.antic;
    if (anticNow) {
      const vAntic = detectVillainAnticipation(s.grid);
      if (vAntic !== isVillainAntic) {
        isVillainAntic = vAntic;
        stage.classList.toggle('is-villain-antic', isVillainAntic);
      }
      if (!prevAntic) ensureVfxLoop();
    } else if (prevAntic || isVillainAntic) {
      isVillainAntic = false;
      stage.classList.remove('is-villain-antic');
    }
    prevAntic = anticNow;

    if (s.spinning) {
      if (prevWinKey || activeWin) clearWinBalloon();
      prevWinKey = '';
    } else if (s.displayWin > 0 && !s.showWin && !fc._parkBigWinFlight && !fc._parkWheelVisible && (s.winCells?.length > 0)) {
      const total = Number(s.winAmount || s.displayWin);
      const winId = `${total}:${(s.winCells || []).join(',')}`;
      if (winId !== prevWinKey) {
        prevWinKey = winId;
        const cells = s.winCells || [4];
        let sx = 0;
        let sy = 0;
        for (const c of cells) {
          const pt = cellCenter(c);
          sx += pt.x;
          sy += pt.y;
        }
        const cx = sx / cells.length;
        const cy = sy / cells.length;
        const bet = Number(fc.bet?.() || 10);
        const big = total >= bet * 3;
        startWinBalloon(winId, s.displayWin, cx, cy - 16, big);
        spawnWinSpray(cx, cy, big ? 32 : 18, big);
        if (big) {
          for (const c of cells.slice(0, 3)) {
            const pt = cellCenter(c);
            spawnWinSpray(pt.x, pt.y, 8, false);
          }
        }
      } else if (activeWin && activeWin.id === winId) {
        updateWinBalloon(s.displayWin);
      }
    }
    return vals;
  };

  stage.addEventListener('pointerdown', e => {
    if (!e.target.closest?.('[data-spin-btn]')) return;
    if (fc.state?.spinning || fc.state?.pays || fc.state?.homeOpen) return;
    spawnSpinPulseBurst();
  }, { passive: true });
}
